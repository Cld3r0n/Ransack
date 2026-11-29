#!/bin/bash
# AVISO: el binario que genera esto falla al arrancar (bug de compatibilidad
# PyGObject/GTK + PyInstaller: AssertionError en unix_signal_add_full).
# No se encontró fix documentado para esta combinación de versiones.
# La instalación real de Ransack usa install.sh (lanza con python3 del
# sistema), no este binario. Se deja el script por si en el futuro una
# versión más nueva de PyInstaller/PyGObject arregla el bug y merece la
# pena retomarlo.
set -e

pip install --user --break-system-packages pyinstaller

pyinstaller --onefile --windowed --name Ransack --add-data "ui:ui" ransack_app.py

echo ""
echo "Listo. Binario en: dist/Ransack"
echo "Se puede lanzar directo con ./dist/Ransack, sin terminal ni python3 de por medio."
