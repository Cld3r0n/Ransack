"""Motor de escaneo: lanza ffuf o gobuster contra un objetivo y normaliza
sus resultados al mismo formato, para que a la GUI le dé igual cuál se usó.

ffuf saca resultados en JSON nativo (-of json). gobuster no tiene un
formato JSON estable entre versiones, así que se parsea su salida de
texto línea a línea con una regex.

dirsearch queda pendiente como tercer motor -- su salida JSON ha cambiado
de forma entre versiones y prefiero no arriesgarme a adivinar el formato
sin poder probarlo en vivo.
"""
import json
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List

from config import RansackConfig

# Una URL real no empieza por "-" (eso sería inyección de argumentos) y
# tiene que llevar http:// o https://.
_VALID_URL = re.compile(r"^https?://[a-zA-Z0-9][a-zA-Z0-9.\-]*(:\d+)?(/.*)?$")


class ScanError(Exception):
    pass


def _validate_url(url: str) -> None:
    if not _VALID_URL.match(url):
        raise ScanError(f"'{url}' no parece una URL válida (debe empezar por http:// o https://).")


def run_ffuf(target_url: str, config: RansackConfig) -> List[Dict]:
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

    try:
        subprocess.run(args, capture_output=True, text=True, timeout=config.timeout)
    except subprocess.TimeoutExpired:
        raise ScanError(f"El escaneo superó el límite de {config.timeout}s y se ha cancelado.")
    except FileNotFoundError:
        raise ScanError("ffuf no está instalado. Instálalo con: sudo apt install ffuf")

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


def run_gobuster(target_url: str, config: RansackConfig) -> List[Dict]:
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

    try:
        proc = subprocess.run(args, capture_output=True, text=True, timeout=config.timeout)
    except subprocess.TimeoutExpired:
        raise ScanError(f"El escaneo superó el límite de {config.timeout}s y se ha cancelado.")
    except FileNotFoundError:
        raise ScanError("gobuster no está instalado. Instálalo con: sudo apt install gobuster")

    results = []
    for line in proc.stdout.splitlines():
        match = _GOBUSTER_LINE.match(line.strip())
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
    return results


ENGINES = {
    "ffuf": run_ffuf,
    "gobuster": run_gobuster,
}
