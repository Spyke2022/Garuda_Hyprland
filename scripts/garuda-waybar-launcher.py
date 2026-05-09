#!/usr/bin/env python3
"""
Garuda Hyprland Tools - Waybar GTK Menu Launcher
=================================================
Adaptado do garuda-waybar-launcher.py (Sway) para Hyprland.
Usa kitty em vez de foot como terminal padrao.

Uso:
  garuda-waybar-launcher.py forensics    -> abre menu forense
  garuda-waybar-launcher.py productivity -> abre menu produtividade
"""

import os
import subprocess
import sys

try:
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import Gtk, Gdk
    HAS_GTK = True
except (ImportError, ValueError):
    HAS_GTK = False


FORENSICS_MENU = [
    ("Analise de Disco", [
        ("Autopsy",    "autopsy"),
        ("Sleuth Kit", "tsk_recover"),
        ("TestDisk",   "testdisk"),
        ("PhotoRec",   "photorec"),
    ]),
    ("Memoria", [
        ("Volatility 3", "vol3"),
    ]),
    ("Rede", [
        ("Wireshark", "wireshark"),
    ]),
    ("Malware e Binarios", [
        ("YARA",    "yara --help"),
        ("Binwalk", "binwalk --help"),
        ("GHex",    "ghex"),
        ("Bless",   "bless"),
    ]),
    ("Recuperacao", [
        ("Foremost", "foremost"),
        ("Scalpel",  "scalpel"),
    ]),
    ("Aquisicao de Evidencias", [
        ("dc3dd",    "dc3dd"),
        ("dcfldd",   "dcfldd"),
        ("Guymager", "guymager"),
    ]),
    ("Metadados e Hashes", [
        ("ExifTool", "exiftool"),
        ("Hashdeep", "hashdeep"),
    ]),
    ("Linha do Tempo", [
        ("Plaso / log2timeline", "log2timeline"),
    ]),
    ("Extracao em Massa", [
        ("Bulk Extractor", "bulk_extractor"),
    ]),
    ("Formato AFF", [
        ("AFFLIB", "affinfo"),
    ]),
    ("IPED", [
        ("IPED 4.3.0", "java -jar /opt/iped/iped-4.3.0/lib/iped-search-app.jar"),
    ]),
]

PRODUCTIVITY_MENU = [
    ("Escritorio", [
        ("OnlyOffice",  "onlyoffice-desktopeditors"),
        ("LibreOffice", "libreoffice"),
    ]),
    ("Notas e Organizacao", [
        ("Obsidian",  "obsidian"),
        ("Joplin",    "joplin-desktop"),
        ("QOwnNotes", "QOwnNotes"),
    ]),
    ("E-mail e Agenda", [
        ("Thunderbird", "thunderbird"),
        ("KOrganizer",  "korganizer"),
    ]),
    ("PDF e Leitura", [
        ("Okular",       "okular"),
        ("Zathura",      "zathura"),
        ("Calibre",      "calibre"),
        ("PDF Arranger", "pdfarranger"),
        ("Xournal++",    "xournalpp"),
    ]),
    ("Sincronizacao e Backup", [
        ("Nextcloud Client", "nextcloud"),
        ("Timeshift",        "timeshift-launcher"),
        ("Pika Backup",      "pika-backup"),
    ]),
    ("Captura e Clipboard", [
        ("Flameshot", "flameshot gui"),
        ("CopyQ",     "copyq show"),
        ("grim",      "grim"),
        ("slurp",     "slurp"),
    ]),
    ("Seguranca Pessoal", [
        ("KeePassXC", "keepassxc"),
    ]),
    ("Graficos", [
        ("GIMP",     "gimp"),
        ("Inkscape", "inkscape"),
        ("Krita",    "krita"),
    ]),
    ("Acesso Remoto", [
        ("Remmina",   "remmina"),
        ("FileZilla", "filezilla"),
    ]),
    ("Editor de Texto", [
        ("Kate",    "kate"),
        ("Neovim",  "kitty -- nvim"),
    ]),
]


def launch_app(cmd):
    """Lanca o aplicativo em background."""
    parts = cmd.split()
    try:
        subprocess.Popen(parts, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        subprocess.Popen(
            ["notify-send", "Garuda Hyprland Tools",
             f"'{parts[0]}' nao encontrado. Instale via pacman/yay."],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )


def fallback_wofi(menu_data, title):
    """Fallback usando wofi se GTK nao estiver disponivel."""
    entries = []
    for cat_name, items in menu_data:
        for app_name, cmd in items:
            entries.append(f"{app_name} [{cat_name}]\t{cmd}")

    wofi_input = "\n".join(e.split("\t")[0] for e in entries)
    cmd_map = {e.split("\t")[0]: e.split("\t")[1] for e in entries}

    try:
        result = subprocess.run(
            ["wofi", "--show=dmenu", f"--prompt={title}", "--insensitive",
             "--width=400", "--height=600"],
            input=wofi_input, capture_output=True, text=True
        )
        chosen = result.stdout.strip()
        if chosen in cmd_map:
            launch_app(cmd_map[chosen])
    except FileNotFoundError:
        print("Erro: wofi nao encontrado.")
        sys.exit(1)


class MenuWindow(Gtk.Window):
    """Janela popup GTK para o menu de ferramentas."""

    CSS = b"""
    window {
        background-color: #1e1e2e;
        border-radius: 12px;
    }
    .menu-title {
        color: #cdd6f4;
        font-size: 18px;
        font-weight: bold;
        padding: 12px 16px 8px 16px;
    }
    .category-label {
        color: #89b4fa;
        font-size: 13px;
        font-weight: bold;
        padding: 8px 16px 4px 16px;
    }
    .app-button {
        background: transparent;
        border: none;
        color: #cdd6f4;
        padding: 6px 24px;
        font-size: 13px;
        min-height: 28px;
    }
    .app-button:hover {
        background-color: #313244;
        border-radius: 6px;
    }
    .separator {
        background-color: #313244;
        min-height: 1px;
        margin: 4px 16px;
    }
    """

    def __init__(self, menu_data, title):
        super().__init__(
            title=title,
            type=Gtk.WindowType.TOPLEVEL,
            decorated=False,
            skip_taskbar_hint=True,
        )
        self.set_default_size(360, 500)
        self.set_position(Gtk.WindowPosition.MOUSE)
        self.set_keep_above(True)
        self.connect("focus-out-event", lambda *_: self.destroy())
        self.connect("key-press-event", self._on_key)

        provider = Gtk.CssProvider()
        provider.load_from_data(self.CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.add(scroll)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        scroll.add(box)

        lbl = Gtk.Label(label=title)
        lbl.get_style_context().add_class("menu-title")
        lbl.set_halign(Gtk.Align.START)
        box.pack_start(lbl, False, False, 0)

        for i, (cat_name, items) in enumerate(menu_data):
            if i > 0:
                sep = Gtk.Separator()
                sep.get_style_context().add_class("separator")
                box.pack_start(sep, False, False, 0)

            cat_lbl = Gtk.Label(label=cat_name)
            cat_lbl.get_style_context().add_class("category-label")
            cat_lbl.set_halign(Gtk.Align.START)
            box.pack_start(cat_lbl, False, False, 0)

            for app_name, cmd in items:
                btn = Gtk.Button(label=f"  {app_name}")
                btn.get_style_context().add_class("app-button")
                btn.set_relief(Gtk.ReliefStyle.NONE)
                btn.connect("clicked", self._on_click, cmd)
                box.pack_start(btn, False, False, 0)

        self.show_all()

    def _on_click(self, _btn, cmd):
        launch_app(cmd)
        self.destroy()

    def _on_key(self, _widget, event):
        if event.keyval == Gdk.KEY_Escape:
            self.destroy()


def main():
    if len(sys.argv) < 2:
        print("Uso: garuda-waybar-launcher.py [forensics|productivity]")
        sys.exit(1)

    mode = sys.argv[1].lower()

    if mode in ("forensics", "forense", "f"):
        data = FORENSICS_MENU
        title = "Forense Digital"
    elif mode in ("productivity", "produtividade", "p"):
        data = PRODUCTIVITY_MENU
        title = "Produtividade"
    else:
        print(f"Modo desconhecido: {mode}")
        sys.exit(1)

    if not HAS_GTK:
        fallback_wofi(data, title)
        return

    win = MenuWindow(data, title)
    win.connect("destroy", Gtk.main_quit)
    Gtk.main()


if __name__ == "__main__":
    main()
