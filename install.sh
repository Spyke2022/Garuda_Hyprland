#!/usr/bin/env bash
# ============================================================
# Garuda Hyprland Tools - Instalador
# ============================================================
# Execute apos instalar o Garuda Hyprland:
#   chmod +x install.sh && ./install.sh

set -e

TOOLS_DIR="$HOME/.local/share/garuda-hyprland-tools"
HYPR_CONF="$HOME/.config/hypr"

echo "============================================================"
echo "  Garuda Hyprland Tools - Instalador"
echo "============================================================"
echo ""

# Cria diretorio de ferramentas
mkdir -p "$TOOLS_DIR"

# Copia scripts Python
echo "[1/4] Copiando scripts..."
cp scripts/garuda-forensics-menu.py    "$TOOLS_DIR/"
cp scripts/garuda-productivity-menu.py "$TOOLS_DIR/"
cp scripts/garuda-grid-manager.py      "$TOOLS_DIR/"
cp scripts/garuda-waybar-launcher.py   "$TOOLS_DIR/"
chmod +x "$TOOLS_DIR"/*.py
echo "      OK - scripts em $TOOLS_DIR"

# Copia configs do Hyprland
echo "[2/4] Copiando configuracoes do Hyprland..."
mkdir -p "$HYPR_CONF/conf.d"
cp hyprland/90-garuda-shortcuts.conf "$HYPR_CONF/conf.d/"
cp hyprland/91-garuda-tiling.conf    "$HYPR_CONF/conf.d/"
cp hyprland/92-garuda-autostart.conf "$HYPR_CONF/conf.d/"
echo "      OK - configs em $HYPR_CONF/conf.d/"

# Adiciona source no hyprland.conf se ainda nao existir
echo "[3/4] Adicionando source no hyprland.conf..."
HYPR_MAIN="$HYPR_CONF/hyprland.conf"
for conf in 90-garuda-shortcuts 91-garuda-tiling 92-garuda-autostart; do
    line="source = $HYPR_CONF/conf.d/$conf.conf"
    if ! grep -qF "$line" "$HYPR_MAIN" 2>/dev/null; then
        echo "$line" >> "$HYPR_MAIN"
        echo "      Adicionado: $conf.conf"
    else
        echo "      Ja existe: $conf.conf"
    fi
done

# Waybar
echo "[4/4] Configurando Waybar..."
WAYBAR_CONF="$HOME/.config/waybar"
mkdir -p "$WAYBAR_CONF"
echo "      Copie manualmente os modulos de waybar/config.jsonc"
echo "      para $WAYBAR_CONF/config.jsonc"
echo "      (adicione 'custom/forensics' e 'custom/productivity' ao modules-left)"

echo ""
echo "============================================================"
echo "  INSTALACAO CONCLUIDA!"
echo "  Reinicie o Hyprland com: hyprctl reload"
echo ""
echo "  Atalhos principais:"
echo "    Super+F -> Menu Forense Digital"
echo "    Super+P -> Menu Produtividade"
echo "    Super+T -> Terminal (kitty)"
echo "    Super+E -> Thunar"
echo "    Super+C -> Chrome"
echo "    Super+R -> Modo resize"
echo "============================================================"
