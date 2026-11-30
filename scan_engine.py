"""Motor de escaneo: lanza ffuf o gobuster contra un objetivo (o detecta
tecnologías por su cuenta) y normaliza los resultados, para que a la GUI le
dé igual cuál se usó.

Tres modos:
- Rutas: ffuf o gobuster dir (a elegir en Ajustes).
- Vhosts: gobuster vhost (otras webs servidas por el mismo servidor).
- Tecnologías: detección propia con una sola petición HTTP.

ffuf saca JSON nativo. gobuster no tiene un formato JSON estable entre
versiones, así que se parsea su salida de texto con regex.
"""
import html
import json
import re
import ssl
import subprocess
import tempfile
import urllib.error
import urllib.request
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


# --- Detección de tecnologías propia (estilo Wappalyzer) ---
# Se usaba whatweb, pero la 0.6.4 de Kali se quedaba al 100% de CPU sin
# llegar a conectar ("execution expired") y dejaba la máquina colgada.
# Esto hace UNA sola petición y lee lo que la web ya cuenta de sí misma.

_PRODUCT_TOKEN = re.compile(r"([A-Za-z][\w.\-]*)/(\d[\w.\-]*)")
_PARENS = re.compile(r"\(([^)]*)\)")
_COOKIE_TECH = [
    ("phpsessid", "PHP"),
    ("jsessionid", "Java (servlets)"),
    ("asp.net_sessionid", "ASP.NET"),
    ("laravel_session", "Laravel"),
    ("ci_session", "CodeIgniter"),
    ("connect.sid", "Express (Node.js)"),
    ("wordpress_", "WordPress"),
    ("wp-settings", "WordPress"),
]
_BODY_TECH = [
    (re.compile(r"/wp-content/|/wp-includes/", re.I), "WordPress"),
    (re.compile(r"Joomla!|/media/jui/", re.I), "Joomla"),
    (re.compile(r"Drupal\.settings|/sites/default/files/", re.I), "Drupal"),
    (re.compile(r"phpMyAdmin", re.I), "phpMyAdmin"),
    (re.compile(r"bootstrap(?:\.min)?\.(?:css|js)", re.I), "Bootstrap"),
]
_JQUERY = re.compile(r"jquery[.\-]?(\d+\.\d+(?:\.\d+)?)(?:\.min)?\.js", re.I)
_META_TAG = re.compile(r"<meta\b[^>]*>", re.I)
_TITLE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)
_MAX_BODY = 512 * 1024


def _fetch(url: str, timeout: int):
    """GET con redirecciones, sin verificar el certificado (es un objetivo
    de pentest: lo normal es que sea autofirmado). Devuelve estado,
    cabeceras, cuerpo y URL final; un 403/404 también vale, trae cabeceras."""
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Ransack"})
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    try:
        try:
            response = urllib.request.urlopen(request, timeout=timeout, context=context)
        except urllib.error.HTTPError as e:
            response = e
        body = response.read(_MAX_BODY).decode("utf-8", errors="replace")
        return response.getcode(), response.headers, body, response.geturl()
    except (urllib.error.URLError, OSError) as e:
        reason = getattr(e, "reason", e)
        raise ScanError(f"No se pudo conectar con {url}: {reason}")


def _split_name_version(text: str):
    """'WordPress 6.4.2' -> ('WordPress', '6.4.2'); 'Joomla! - Open Source' -> (texto, '')."""
    match = re.match(r"(.+?)\s+v?(\d[\w.\-]*)$", text.strip())
    return (match.group(1), match.group(2)) if match else (text.strip(), "")


def run_tech(target_url: str, config: RansackConfig, handle: ScanHandle = None) -> List[Dict]:
    """Identifica servidor, lenguaje, CMS y librerías leyendo cabeceras,
    cookies, la etiqueta generator y los scripts de la página principal."""
    base_url = target_url.replace("/FUZZ", "").replace("FUZZ", "").rstrip("/") or target_url
    _validate_url(base_url)

    status, headers, body, final_url = _fetch(base_url, min(config.timeout, 15))
    if handle is not None and handle.cancelled:
        raise ScanCancelled("Escaneo detenido por el usuario.")

    found: Dict[str, Dict] = {}

    def add(name, version="", detail=""):
        name = name.strip()
        if not name:
            return
        current = found.get(name.lower())
        if current and (current["version"] or not version):
            return  # ya estaba, y la que había tenía igual o más información
        found[name.lower()] = {
            "name": name, "version": version, "detail": detail[:200],
            "url": final_url, "status": status,
        }

    for header in ("Server", "X-Powered-By", "X-AspNet-Version", "X-Generator"):
        value = headers.get(header)
        if not value:
            continue
        detail = f"{header}: {value}"
        tokens = _PRODUCT_TOKEN.findall(value)
        if header == "X-AspNet-Version":
            add("ASP.NET", value.strip(), detail)
        elif tokens:
            for name, version in tokens:
                add(name, version, detail)
        else:
            add(_PARENS.sub("", value).strip() or value, "", detail)
        if header == "Server":
            for os_name in _PARENS.findall(value):
                add(os_name, "", "Sistema operativo según la cabecera Server")

    for cookie in headers.get_all("Set-Cookie") or []:
        cookie_name = cookie.split("=", 1)[0].strip().lower()
        for prefix, tech in _COOKIE_TECH:
            if cookie_name.startswith(prefix):
                add(tech, "", f"Cookie {cookie_name}")

    for tag in _META_TAG.findall(body):
        if re.search(r"""name\s*=\s*["']generator["']""", tag, re.I):
            content = re.search(r"""content\s*=\s*["']([^"']+)""", tag, re.I)
            if content:
                name, version = _split_name_version(html.unescape(content.group(1)))
                add(name, version, "Etiqueta <meta name=\"generator\">")

    for pattern, tech in _BODY_TECH:
        if pattern.search(body):
            add(tech, "", "Aparece en el código de la página")

    jquery = _JQUERY.search(body)
    if jquery:
        add("jQuery", jquery.group(1), "Script cargado por la página")

    title = _TITLE.search(body)
    if title:
        add("Título de la página", "", html.unescape(" ".join(title.group(1).split())))

    if not found:
        raise ScanError("No se identificó ninguna tecnología: la web no revela nada en cabeceras ni código.")
    return list(found.values())
