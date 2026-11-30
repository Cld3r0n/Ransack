"""Orquestador de Ransack: junta el motor de escaneo con la interfaz.

No es un widget flotante: es una app normal,
con su ventana de siempre, pensada para abrir, lanzar un escaneo y mirar
resultados en una tabla grande.
"""
import os
import sys
import webbrowser
from dataclasses import asdict
from pathlib import Path

import webview

import recommendations
import report
import scan_engine
from config import CONFIG_DIR, RansackConfig

ICON_PATH = Path(__file__).parent / "icon.png"
LOCK_FILE = CONFIG_DIR / "ransack.pid"


def _already_running() -> bool:
    """Evita abrir varias copias de Ransack a la vez -- cada instancia (con
    su propio WebKitWebProcess) se come cientos de MB, y en una VM justa de
    recursos, acumular varias sin querer la puede tumbar."""
    if not LOCK_FILE.exists():
        return False
    try:
        pid = int(LOCK_FILE.read_text().strip())
        os.kill(pid, 0)  # no mata, solo comprueba si ese proceso sigue vivo
    except (ValueError, OSError):
        return False  # el PID guardado ya no existe -- lock obsoleto de un cierre brusco
    return True


def _write_lock() -> None:
    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOCK_FILE.write_text(str(os.getpid()))


class Api:
    """Todo lo que la interfaz (JavaScript) puede pedirle a Python."""

    def __init__(self, config: RansackConfig) -> None:
        self.config = config
        self._window = None
        self._maximized = False
        # tamaño/posición "normal" a los que volver al restaurar — se
        # mantienen al día mientras la ventana no está maximizada
        self._geom = {"width": 1000, "height": 650, "x": None, "y": None}
        self._last_scan = None  # {"target": ..., "results": [...]} -- para poder exportarlo
        self._scan_handle = None  # el escaneo activo ahora mismo, si lo hay -- para poder detenerlo

    def run_scan(self, target_url: str, mode: str = "paths"):
        if mode == "vhosts":
            engine_fn, annotate = scan_engine.run_gobuster_vhost, recommendations.annotate_vhosts
        elif mode == "tech":
            engine_fn, annotate = scan_engine.run_whatweb, recommendations.annotate_tech
        else:
            mode = "paths"
            engine_fn = scan_engine.ENGINES.get(self.config.engine, scan_engine.run_ffuf)
            annotate = recommendations.annotate

        self._scan_handle = scan_engine.ScanHandle()
        warning = ""
        try:
            results = engine_fn(target_url, self.config, self._scan_handle)
        except scan_engine.ScanPartial as partial:
            results, warning = partial.results, str(partial)
        except scan_engine.ScanCancelled:
            return {"cancelled": True}
        except scan_engine.ScanError as e:
            return {"error": str(e)}
        finally:
            self._scan_handle = None
        results = annotate(results)
        self._last_scan = {"target": target_url, "results": results, "mode": mode}
        return {"results": results, "mode": mode, "warning": warning}

    def stop_scan(self):
        if self._scan_handle:
            self._scan_handle.cancel()

    def generate_report(self):
        if not self._last_scan:
            return {"error": "Todavía no se ha escaneado nada."}
        markdown = report.generate_report(
            self._last_scan["target"], self._last_scan["results"], self._last_scan["mode"]
        )
        safe_name = "".join(c if c.isalnum() else "_" for c in self._last_scan["target"])[:60]
        default_name = f"ransack-informe-{safe_name}.md"

        selection = self._window.create_file_dialog(
            webview.SAVE_DIALOG,
            directory=str(Path.home()),
            save_filename=default_name,
            file_types=("Markdown (*.md)", "Todos los ficheros (*.*)"),
        )
        if not selection:
            return {"error": "Exportación cancelada."}
        out_path = selection[0] if isinstance(selection, (list, tuple)) else selection

        report.save_report(markdown, out_path)
        return {"path": str(out_path)}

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
        """self._window.destroy() a veces solo cierra la ventana a la
        vista, sin matar el proceso de Python de verdad por detrás --
        forzamos la salida real para no dejar copias fantasma vivas
        consumiendo RAM de fondo."""
        self._window.destroy()
        os._exit(0)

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
        if str(url).startswith(("http://", "https://")):
            webbrowser.open(url)

    # --- seguimiento de tamaño/posición para poder restaurar bien ---

    def _on_resized(self, width, height):
        if not self._maximized:
            self._geom["width"], self._geom["height"] = width, height

    def _on_moved(self, x, y):
        if not self._maximized:
            self._geom["x"], self._geom["y"] = x, y


def main() -> None:
    if _already_running():
        print("Ransack ya está abierto -- cierra esa ventana antes de abrir otra.")
        sys.exit(0)
    _write_lock()

    try:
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
    finally:
        LOCK_FILE.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
