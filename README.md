# Garuda Hyprland Tools

Configuracoes personalizadas para o **Garuda Linux - Hyprland Edition**.
Adaptado do repositorio `Garuda_Sway` para Hyprland/Wayland.

## Notebook alvo

- **Modelo:** Lenovo Yoga Slim 7 (i7-13700H)
- **GPU:** NVIDIA RTX 4050 + Intel Iris Xe (Optimus)
- **RAM:** 32 GB
- **WM:** Hyprland (Wayland)

## Estrutura

```
garuda-hyprland-tools/
├── hyprland/
│   ├── 90-garuda-shortcuts.conf   # Atalhos de teclado
│   ├── 91-garuda-tiling.conf      # Layout, gaps, bordas, animacoes
│   └── 92-garuda-autostart.conf   # Autostart + variaveis NVIDIA
├── scripts/
│   ├── garuda-grid-manager.py     # Grid 2x2 automatico (usa hyprctl)
│   ├── garuda-forensics-menu.py   # Menu interativo de forense digital
│   ├── garuda-productivity-menu.py # Menu interativo de produtividade
│   └── garuda-waybar-launcher.py  # Launcher GTK para Waybar
├── waybar/
│   └── config.jsonc               # Modulos custom/forensics e custom/productivity
├── install.sh                     # Instalador automatico
└── README.md
```

## Instalacao

```bash
git clone https://github.com/Spyke2022/Garuda_Hyprland.git
cd Garuda_Hyprland
chmod +x install.sh
./install.sh
```

## Atalhos principais

| Atalho | Acao |
|--------|------|
| Super+T | Terminal (kitty) |
| Super+C | Google Chrome |
| Super+E | Thunar |
| Super+F | Menu Forense Digital |
| Super+P | Menu Produtividade |
| Super+R | Modo resize |
| Super+Q | Fechar janela |
| Super+Shift+Space | Alternar tiling/floating |
| Super+1..5 | Trocar workspace |
| Super+H/J/K/L | Navegar entre janelas |

## Diferencas em relacao ao Garuda_Sway

| Sway | Hyprland |
|------|----------|
| `bindsym` | `bind` |
| `exec_always` | `exec-once` |
| `app_id` | `class` |
| `foot` | `kitty` |
| `swaymsg` | `hyprctl` |
| `output` | `monitor` |
| Sem animacoes | Animacoes fluidas nativas |

## Variaveis NVIDIA (92-garuda-autostart.conf)

Necessarias para RTX 4050 no Wayland:

```
env = LIBVA_DRIVER_NAME,nvidia
env = XDG_SESSION_TYPE,wayland
env = GBM_BACKEND,nvidia-drm
env = __GLX_VENDOR_LIBRARY_NAME,nvidia
env = WLR_NO_HARDWARE_CURSORS,1
```
