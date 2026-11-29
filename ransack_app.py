"""Orquestador de Ransack: junta el motor de escaneo con la interfaz.

No es un widget flotante: es una app normal,
con su ventana de siempre, pensada para abrir, lanzar un escaneo y mirar
resultados en una tabla grande.
"""
import webbrowser
from dataclasses import asdict
from pathlib import Path

import webview

import scan_engine
from config import RansackConfig

ICON_PATH = Path(__file__).parent / "icon.png"


class Api:
    """Todo lo que la interfaz (JavaScript) puede pedirle a Python."""

    def __init__(self, config: RansackConfig) -> None:
        self.config = config
        self._window = None
        self._maximized = False
        # tamaño/posición "normal" a los que volver al restaurar — se
        # mantienen al día mientras la ventana no está maximizada
        self._geom = {"width": 1000, "height": 650, "x": None, "y": None}

    def run_scan(self, target_url: str):
        engine_fn = scan_engine.ENGINES.get(self.config.engine, scan_engine.run_ffuf)
        try:
            results = engine_fn(target_url, self.config)
        except scan_engine.ScanError as e:
            return {"error": str(e)}
        return {"results": results}

    def get_settings(self):
        return asdict(self.config)

    def update_settings(self, engine=None, wordlist=None, threads=None, timeout=None):
        if engine is not None:
            self.config.engine = engine
        if wordlist is not None:
            self.config.wordlist = wordlist
        if threads is not None:
            self.config.threads = int(threads)
        if timeout is not None:
            self.config.timeout = int(timeout)
        self.config.save()
        return asdict(self.config)

    # --- controles de ventana (al quitar la barra nativa, los hacemos nosotros) ---

    def minimize_window(self):
        self._window.minimize()

    def toggle_maximize(self):
        screen = webview.screens[0]
        if self._maximized:
            self._window.resize(self._geom["width"], self._geom["height"])
            if self._geom["x"] is not None:
                self._window.move(self._geom["x"], self._geom["y"])
            self._maximized = False
        else:
            self._window.resize(screen.width, screen.height)
            self._window.move(0, 0)
            self._maximized = True

    def quit_window(self):
        self._window.destroy()

    def resize_window(self, width, height):
        """Al quitar la barra nativa también se pierden los bordes para
        redimensionar a mano — esto lo llama la esquina de agarre que
        dibujamos en la propia interfaz."""
        width = max(int(width), 700)
        height = max(int(height), 450)
        self._window.resize(width, height)
        if not self._maximized:
            self._geom["width"], self._geom["height"] = width, height

    def move_window_by(self, dx, dy):
        """Mueve la ventana a mano desde la barra de título propia —
        easy_drag de pywebview interceptaba también el resize y los dos
        se peleaban, así que ahora el arrastre lo gestionamos nosotros
        del todo, igual que el resize."""
        if self._maximized:
            return
        x = (self._geom["x"] or 0) + int(dx)
        y = (self._geom["y"] or 0) + int(dy)
        self._window.move(x, y)
        self._geom["x"], self._geom["y"] = x, y

    def open_url(self, url):
        """window.open() no sirve de nada dentro del navegador embebido
        de la app (no hay pestañas) — abrimos el navegador real del
        sistema desde Python."""
        webbrowser.open(url)

    # --- seguimiento de tamaño/posición para poder restaurar bien ---

    def _on_resized(self, width, height):
        if not self._maximized:
            self._geom["width"], self._geom["height"] = width, height

    def _on_moved(self, x, y):
        if not self._maximized:
            self._geom["x"], self._geom["y"] = x, y


def main() -> None:
    config = RansackConfig.load()
    api = Api(config)
    window = webview.create_window(
        "Ransack",
        "ui/index.html",
        js_api=api,
        width=1000,
        height=650,
        min_size=(700, 450),
        frameless=True,
        easy_drag=False,
    )
    api._window = window
    try:
        window.events.resized += api._on_resized
        window.events.moved += api._on_moved
    except Exception:
        pass  # versiones viejas de pywebview sin estos eventos: solo se pierde el restaurar exacto

    webview.start(icon=str(ICON_PATH) if ICON_PATH.exists() else None)


if __name__ == "__main__":
    main()
