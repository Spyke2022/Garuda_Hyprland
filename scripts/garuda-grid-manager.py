#!/usr/bin/env python3
"""
Garuda Hyprland Tools - Grid Manager 2x2
=========================================
Adapatado do garuda-grid-manager.py (Sway) para Hyprland.
Usa hyprctl em vez de swaymsg para reorganizar janelas em grid 2x2.
"""

import json
import os
import signal
import subprocess
import sys
import time

LOCK_FILE = "/tmp/garuda-grid-manager-hyprland.lock"


def hyprctl(cmd, *args):
    """Executa um comando hyprctl."""
    try:
        result = subprocess.run(
            ["hyprctl", cmd] + list(args),
            capture_output=True, text=True
        )
        return result.stdout.strip()
    except FileNotFoundError:
        return ""


def hyprctl_json(cmd, *args):
    """Executa hyprctl e retorna JSON."""
    try:
        result = subprocess.run(
            ["hyprctl", "-j", cmd] + list(args),
            capture_output=True, text=True
        )
        return json.loads(result.stdout)
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def get_active_workspace():
    """Retorna o workspace ativo."""
    data = hyprctl_json("activeworkspace")
    if data:
        return data.get("id"), data.get("name")
    return None, None


def get_tiled_windows(workspace_id):
    """Retorna janelas em tiling no workspace especificado."""
    clients = hyprctl_json("clients")
    if not clients:
        return []
    return [
        c for c in clients
        if c.get("workspace", {}).get("id") == workspace_id
        and not c.get("floating", False)
        and not c.get("fullscreen", False)
    ]


def arrange_grid(workspace_id):
    """Reorganiza as janelas do workspace em grid 2x2."""
    windows = get_tiled_windows(workspace_id)
    n = len(windows)
    if n <= 1:
        return

    # Foca cada janela e aplica o split correto
    if n == 2:
        # Duas janelas lado a lado
        addr = windows[0].get("address")
        hyprctl("dispatch", f"focuswindow address:{addr}")
        hyprctl("dispatch", "layoutmsg", "splitratio 1.0")
    elif n == 3:
        # Primeira a esquerda, duas empilhadas a direita
        addr0 = windows[0].get("address")
        addr1 = windows[1].get("address")
        hyprctl("dispatch", f"focuswindow address:{addr0}")
        hyprctl("dispatch", "layoutmsg", "splitratio 0.5")
        hyprctl("dispatch", f"focuswindow address:{addr1}")
        hyprctl("dispatch", "layoutmsg", "splitratio 0.5")
    elif n >= 4:
        # Grid 2x2
        for i, w in enumerate(windows[:4]):
            addr = w.get("address")
            hyprctl("dispatch", f"focuswindow address:{addr}")
            if i % 2 == 0:
                hyprctl("dispatch", "layoutmsg", "splitratio 0.5")


def acquire_lock():
    """Garante que apenas uma instancia esta rodando."""
    if os.path.exists(LOCK_FILE):
        try:
            with open(LOCK_FILE) as f:
                pid = int(f.read().strip())
            os.kill(pid, 0)
            print(f"Garuda Grid Manager ja esta rodando (PID {pid}). Saindo.")
            sys.exit(0)
        except (OSError, ValueError):
            pass
    with open(LOCK_FILE, "w") as f:
        f.write(str(os.getpid()))


def release_lock(*_args):
    """Remove o arquivo de lock."""
    try:
        os.unlink(LOCK_FILE)
    except OSError:
        pass
    sys.exit(0)


def main_loop_poll():
    """Loop principal usando polling."""
    print("Garuda Grid Manager (Hyprland) iniciado")
    last_count = 0
    while True:
        ws_id, ws_name = get_active_workspace()
        if ws_id is not None:
            windows = get_tiled_windows(ws_id)
            count = len(windows)
            if count != last_count:
                arrange_grid(ws_id)
                last_count = count
        time.sleep(0.5)


def main():
    acquire_lock()
    signal.signal(signal.SIGTERM, release_lock)
    signal.signal(signal.SIGINT, release_lock)
    try:
        main_loop_poll()
    except KeyboardInterrupt:
        pass
    finally:
        release_lock()


if __name__ == "__main__":
    main()
