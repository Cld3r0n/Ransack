#!/bin/bash
# Instala Ransack de un tiron: dependencias + icono + entrada de menu.
# Pensado para Kali Linux, que ya trae Python3/GTK3 de serie.
# A partir de aqui, para siempre, es solo pinchar el icono en el menu.
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "==> Comprobando dependencias del sistema (puede pedir tu contraseña)..."
sudo apt install -y ffuf gobuster whatweb librsvg2-bin python3-gi gir1.2-gtk-3.0 python3-pip

echo "==> Instalando dependencias de Python..."
pip install --user --break-system-packages -r requirements.txt

if [ ! -f icon.png ]; then
    echo "==> Generando icono..."
    rsvg-convert -w 256 -h 256 icon.svg -o icon.png
fi

echo "==> Registrando la app en el sistema..."
mkdir -p ~/.local/bin ~/.local/share/applications ~/.local/share/icons

cat > ~/.local/bin/Ransack << EOF
#!/bin/bash
cd "$SCRIPT_DIR"
exec python3 ransack_app.py "\$@"
EOF
chmod +x ~/.local/bin/Ransack

cp icon.png ~/.local/share/icons/ransack.png

cat > ~/.local/share/applications/ransack.desktop << EOF
[Desktop Entry]
Type=Application
Name=Ransack
Comment=Recon web (rutas, vhosts y tecnologias) para redteam
Exec=$HOME/.local/bin/Ransack
Icon=$HOME/.local/share/icons/ransack.png
Terminal=false
Categories=kali-reconnaissance;kali-vulnerability-scanning;
EOF

chmod +x ~/.local/share/applications/ransack.desktop
update-desktop-database ~/.local/share/applications 2>/dev/null || true

echo ""
echo "Listo. Busca \"Ransack\" en el menu de aplicaciones."
echo "Si el icono tarda en aparecer, espera unos segundos o reinicia la sesion."
echo ""
echo "Nota: si pywebview da un error de 'WebKit2' al faltar el typelib,"
echo "instala el paquete gir1.2-webkit2-4.1 (o gir1.2-webkit2-4.0 en Kali mas antiguas)."
