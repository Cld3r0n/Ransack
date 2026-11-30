"""Motor de escaneo: lanza ffuf, gobuster o whatweb contra un objetivo y
normaliza sus resultados, para que a la GUI le dé igual cuál se usó.

Tres modos:
- Rutas: ffuf o gobuster dir (a elegir en Ajustes).
- Vhosts: gobuster vhost (otras webs servidas por el mismo servidor).
- Tecnologías: whatweb (qué software y versiones hay detrás de la web).

ffuf y whatweb sacan JSON nativo. gobuster no tiene un formato JSON
estable entre versiones, así que se parsea su salida de texto con regex.
"""
import json
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List
from urllib.parse import urlparse

from config import RansackConfig

# Una URL real no empieza por "-" (eso sería inyección de argumentos) y
# tiene que llevar http:// o https://.
_VALID_URL = re.compile(r"^https?://[a-zA-Z0-9][a-zA-Z0-9.\-]*(:\d+)?(/.*)?$")


class ScanError(Exception):
    pass


class ScanCancelled(Exception):
    """Se lanza cuando el usuario detiene el escaneo a mitad -- no es un
    error, es una parada voluntaria, así que la GUI la trata distinto."""
    pass


class ScanHandle:
    """Permite cancelar un escaneo en marcha desde otro hilo: la Api
    guarda uno de estos por escaneo activo y lo usa para matar el
    proceso real si el usuario pulsa 'Detener'."""

    def __init__(self):
        self.process = None
        self.cancelled = False

    def cancel(self):
        self.cancelled = True
        if self.process is not None:
            self.process.terminate()


class ScanPartial(Exception):
    """Se agotó el tiempo, pero la herramienta ya había encontrado cosas:
    se devuelven en vez de tirarlas."""

    def __init__(self, results, timeout):
        super().__init__(
            f"Se agotó el tiempo ({timeout}s): esto es lo encontrado hasta ese momento. "
            "Sube el timeout en Ajustes o usa una wordlist más pequeña."
        )
        self.results = results


def _validate_url(url: str) -> None:
    if not _VALID_URL.match(url):
        raise ScanError(f"'{url}' no parece una URL válida (debe empezar por http:// o https://).")


# Códigos de terminal (colores, "borrar línea" de la barra de progreso...).
_ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\r")


def _run_process(args, config: RansackConfig, handle, tool: str, partial_ok: bool = False):
    """Lanza la herramienta con cancelación y timeout. Devuelve (stdout,
    se_agotó_el_tiempo); con partial_ok, un timeout no es error, porque
    gobuster va escribiendo cada hallazgo según lo encuentra."""
    handle = handle or ScanHandle()
    try:
        proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        handle.process = proc
        stdout, _ = proc.communicate(timeout=config.timeout)
        timed_out = False
    except subprocess.TimeoutExpired:
        proc.kill()
        stdout, _ = proc.communicate()
        if not partial_ok:
            raise ScanError(f"El escaneo superó el límite de {config.timeout}s y se ha cancelado.")
        timed_out = True
    except FileNotFoundError:
        raise ScanError(f"{tool} no está instalado. Instálalo con: sudo apt install {tool}")

    if handle.cancelled:
        raise ScanCancelled("Escaneo detenido por el usuario.")
    return stdout, timed_out


def run_ffuf(target_url: str, config: RansackConfig, handle: ScanHandle = None) -> List[Dict]:
    """Lanza ffuf contra target_url (debe contener la palabra FUZZ) y
    devuelve la lista de resultados encontrados."""
    _validate_url(target_url.replace("FUZZ", "x"))  # valida la forma, ignorando el marcador

    if "FUZZ" not in target_url:
        target_url = target_url.rstrip("/") + "/FUZZ"

    wordlist = Path(config.wordlist)
    if not wordlist.is_file():
        raise ScanError(f"No encuentro la wordlist en '{wordlist}'.")

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        output_path = Path(tmp.name)

    args = [
        "ffuf",
        "-u", target_url,
        "-w", str(wordlist),
        "-t", str(config.threads),
        "-of", "json",
        "-o", str(output_path),
        "-s",  # modo silencioso: sin la barra de progreso en stdout
    ]

    handle = handle or ScanHandle()
    try:
        proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        handle.process = proc
        proc.communicate(timeout=config.timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()
        raise ScanError(f"El escaneo superó el límite de {config.timeout}s y se ha cancelado.")
    except FileNotFoundError:
        raise ScanError("ffuf no está instalado. Instálalo con: sudo apt install ffuf")

    if handle.cancelled:
        output_path.unlink(missing_ok=True)
        raise ScanCancelled("Escaneo detenido por el usuario.")

    if not output_path.exists():
        raise ScanError("ffuf no generó resultados. Revisa que la URL sea accesible.")

    try:
        data = json.loads(output_path.read_text())
    finally:
        output_path.unlink(missing_ok=True)

    results = data.get("results", [])
    return [
        {
            "url": r["url"],
            "status": r["status"],
            "length": r["length"],
            "words": r["words"],
            "redirectlocation": r.get("redirectlocation", ""),
        }
        for r in results
    ]


# "/admin" (Status: 301) [Size: 311] [--> http://target/admin/]
_GOBUSTER_LINE = re.compile(
    r"^(\S+)\s+\(Status:\s*(\d+)\)\s+\[Size:\s*(\d+)\](?:\s+\[-->\s*(\S+)\])?"
)


def run_gobuster(target_url: str, config: RansackConfig, handle: ScanHandle = None) -> List[Dict]:
    """Lanza gobuster (modo dir) contra target_url y devuelve la lista de
    resultados encontrados, en el mismo formato que run_ffuf."""
    base_url = target_url.replace("/FUZZ", "").replace("FUZZ", "").rstrip("/")
    _validate_url(base_url)

    wordlist = Path(config.wordlist)
    if not wordlist.is_file():
        raise ScanError(f"No encuentro la wordlist en '{wordlist}'.")

    args = [
        "gobuster", "dir",
        "-u", base_url,
        "-w", str(wordlist),
        "-t", str(config.threads),
        "-q",
        "--no-error",
    ]

    stdout, timed_out = _run_process(args, config, handle, "gobuster", partial_ok=True)

    results = []
    for line in stdout.splitlines():
        match = _GOBUSTER_LINE.match(_ANSI.sub("", line).strip())
        if not match:
            continue
        path, status, size, redirect = match.groups()
        results.append({
            "url": base_url + path,
            "status": int(status),
            "length": int(size),
            "words": None,  # gobuster no da conteo de palabras, a diferencia de ffuf
            "redirectlocation": redirect or "",
        })
    if timed_out:
        raise ScanPartial(results, config.timeout)
    return results


ENGINES = {
    "ffuf": run_ffuf,
    "gobuster": run_gobuster,
}


VHOST_WORDLIST = Path(__file__).parent / "wordlists" / "vhosts-comunes.txt"

# Cambia un poco entre versiones de gobuster, así que se aceptan las variantes:
#   Found: dev.objetivo.htb Status: 200 [Size: 1234]
#   Found: dev.objetivo.htb (Status: 200) [Size: 1234] [--> http://...]
_GOBUSTER_VHOST_LINE = re.compile(
    r"^(?:Found:\s*)?(\S+)\s+\(?Status:\s*(\d+)\)?\s*\[Size:\s*(\d+)\](?:\s*\[-->\s*(\S+)\])?"
)


def run_gobuster_vhost(target_url: str, config: RansackConfig, handle: ScanHandle = None) -> List[Dict]:
    """Busca virtual hosts (dev.objetivo.htb, admin.objetivo.htb...) que el
    mismo servidor sirve según la cabecera Host. Necesita un dominio, no una IP."""
    base_url = target_url.replace("/FUZZ", "").replace("FUZZ", "").rstrip("/")
    _validate_url(base_url)
    parsed = urlparse(base_url)
    if re.fullmatch(r"[\d.]+", parsed.hostname or ""):
        raise ScanError(
            "El modo Vhosts necesita un nombre de dominio, no una IP. Dale uno a la máquina con: "
            f'echo "{parsed.hostname} objetivo.htb" | sudo tee -a /etc/hosts '
            "y escanea http://objetivo.htb (paso a paso en el README)."
        )

    wordlist = Path(config.wordlist)
    # Las wordlists de dirb son de rutas, no de subdominios: con ellas cada
    # intento obliga al servidor a generar su página principal miles de
    # veces. Si no se eligió una propia, se usa la lista corta incluida.
    if wordlist.parent == Path("/usr/share/wordlists/dirb"):
        wordlist = VHOST_WORDLIST
    if not wordlist.is_file():
        raise ScanError(f"No encuentro la wordlist en '{wordlist}'.")

    args = [
        "gobuster", "vhost",
        "-u", base_url,
        "-w", str(wordlist),
        "-t", str(config.threads),
        "--append-domain",
        "-q",
        "--no-error",
    ]
    stdout, timed_out = _run_process(args, config, handle, "gobuster", partial_ok=True)

    port = f":{parsed.port}" if parsed.port else ""
    results = []
    for line in stdout.splitlines():
        match = _GOBUSTER_VHOST_LINE.match(_ANSI.sub("", line).strip())
        if not match:
            continue
        host, status, size, redirect = match.groups()
        results.append({
            "url": f"{parsed.scheme}://{host}{port}",
            "status": int(status),
            "length": int(size),
            "words": None,
            "redirectlocation": redirect or "",
        })
    if timed_out:
        raise ScanPartial(results, config.timeout)
    return results


# Plugins de whatweb que no dicen nada útil sobre el objetivo.
_WHATWEB_NOISE = {"IP", "Country"}


def _parse_whatweb_json(text: str) -> List[Dict]:
    """whatweb escribe un array JSON (con un {} vacío al final). Si una
    versión lo escribe distinto, se intenta objeto a objeto, línea a línea."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = []
        for line in text.splitlines():
            line = line.strip().rstrip(",")
            if line.startswith("{"):
                try:
                    data.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return data if isinstance(data, list) else [data]


def run_whatweb(target_url: str, config: RansackConfig, handle: ScanHandle = None) -> List[Dict]:
    """Identifica qué tecnologías (servidor, lenguaje, CMS, frameworks) y
    versiones hay detrás de la web. Modo de agresividad 1: una sola petición
    por URL, lo más discreto."""
    base_url = target_url.replace("/FUZZ", "").replace("FUZZ", "").rstrip("/")
    _validate_url(base_url)

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        output_path = Path(tmp.name)

    args = [
        "whatweb",
        "--color=never",
        "-q",
        "-a", "1",
        f"--log-json={output_path}",
        base_url,
    ]
    try:
        _run_process(args, config, handle, "whatweb")
        text = output_path.read_text() if output_path.exists() else ""
    finally:
        output_path.unlink(missing_ok=True)

    seen = set()
    results = []
    for entry in _parse_whatweb_json(text):
        for name, info in (entry.get("plugins") or {}).items():
            if name in _WHATWEB_NOISE:
                continue
            version = ", ".join(info.get("version", []))
            if (name, version) in seen:
                continue  # whatweb repite plugins si sigue una redirección
            seen.add((name, version))
            detail = info.get("string", []) + info.get("os", []) + info.get("module", [])
            results.append({
                "name": name,
                "version": version,
                "detail": "; ".join(str(d) for d in detail)[:200],
                "url": entry.get("target", base_url),
                "status": entry.get("http_status"),
            })
    if not results:
        raise ScanError("whatweb no identificó nada. Revisa que la URL sea accesible.")
    return results
