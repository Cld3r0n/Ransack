"""Capa de inteligencia sobre los resultados en bruto de un escaneo --
igual que recommendations.py en ExploitRadar, pero para la web: destaca qué
rutas, vhosts o tecnologías merece la pena mirar primero en vez de dejar al
usuario buscarlos a ojo entre decenas de resultados.
"""
import re
from urllib.parse import urlparse

# (patrón sobre la ruta, etiqueta, por qué importa, nivel de riesgo)
_RULES = [
    (r"\.git(/|$)", "Repositorio Git expuesto",
     "puede contener el código fuente completo y credenciales en el historial de commits", "alta"),
    (r"\.env(\.|$)", "Fichero .env expuesto",
     "suele llevar contraseñas, claves de API o tokens en texto plano", "alta"),
    (r"(^|/)(wp-admin|wp-login\.php)", "Panel de administración WordPress",
     "objetivo típico de fuerza bruta o explotación de plugins vulnerables", "alta"),
    (r"(^|/)(phpmyadmin|adminer\.php)", "Panel de administración de base de datos",
     "prueba credenciales por defecto o busca su versión en searchsploit", "alta"),
    (r"\.sql(\.|$)|\.bak(\.|$)|\.old(\.|$)|~$", "Posible backup / fichero de desarrollo",
     "los backups olvidados a veces llevan datos o credenciales que no deberían estar expuestos", "alta"),
    (r"(^|/)(config|configuration)\.(php|json|ya?ml|xml)(\.|$)", "Fichero de configuración",
     "puede filtrar credenciales de base de datos u otras claves internas", "alta"),
    (r"(^|/)(admin|administrator|manage|management|cpanel)(/|$)", "Panel de administración genérico",
     "punto de entrada típico para probar credenciales por defecto o débiles", "media"),
    (r"(^|/)(api|swagger|graphql)(/|$)", "Endpoint de API / documentación",
     "puede exponer funcionalidad interna no pensada para el público", "media"),
    (r"(^|/)(server-status|server-info)$", "Estado interno del servidor (Apache)",
     "si es accesible, filtra peticiones en tiempo real y configuración interna", "media"),
    (r"(^|/)(\.htpasswd|\.htaccess)$", "Fichero de control de acceso Apache",
     "si se pudiera leer, filtraría contraseñas en hash o reglas internas", "media"),
    (r"(^|/)(test|debug|dev|staging)(/|$)", "Ruta de pruebas/desarrollo",
     "suele quedarse por error en producción, con menos protecciones y más bugs expuestos", "media"),
    (r"(^|/)(backup|dump|db|database)(/|$)", "Carpeta relacionada con backups/base de datos",
     "revisa si deja listar o descargar ficheros directamente", "media"),
]

_COMPILED = [
    (re.compile(pattern, re.IGNORECASE), label, reason, risk)
    for pattern, label, reason, risk in _RULES
]


def annotate(results):
    """Añade 'flag' (etiqueta + motivo + riesgo) a los resultados que
    coincidan con un patrón conocido de interés. Los que no coincidan se
    quedan con 'flag': None -- no es un error, simplemente no hay nada
    especial que destacar ahí."""
    for r in results:
        path = urlparse(r["url"]).path
        r["flag"] = None
        for pattern, label, reason, risk in _COMPILED:
            if pattern.search(path):
                r["flag"] = {"label": label, "reason": reason, "risk": risk}
                break
    return results


# (patrón sobre el primer trozo del vhost, etiqueta, por qué importa, riesgo)
_VHOST_RULES = [
    (r"^(dev|develop|staging|stage|test|beta|preprod|uat)\d*$", "Entorno de pruebas/desarrollo",
     "suele tener menos protecciones, código a medias y modo debug activado", "alta"),
    (r"^(admin|administrator|panel|manage|cpanel|intranet|internal)\d*$", "Panel interno",
     "pensado solo para uso interno: prueba credenciales por defecto o débiles", "alta"),
    (r"^(git|gitlab|gitea|jenkins|ci|jira|grafana|kibana)\d*$", "Herramienta interna de desarrollo",
     "suelen filtrar código, credenciales o tener versiones con exploits públicos", "alta"),
    (r"^(backup|old|legacy|db|sql)\d*$", "Servicio antiguo o de datos",
     "las versiones olvidadas suelen estar sin parchear", "media"),
    (r"^(api|graphql|portal|vpn|mail|webmail)\d*$", "Servicio expuesto",
     "amplía la superficie de ataque: revisa qué expone y su versión", "media"),
]
_VHOST_COMPILED = [(re.compile(p, re.IGNORECASE), l, why, risk) for p, l, why, risk in _VHOST_RULES]


def annotate_vhosts(results):
    """Igual que annotate(), pero mirando el subdominio del vhost encontrado."""
    for r in results:
        first_label = (urlparse(r["url"]).hostname or "").split(".")[0]
        r["flag"] = None
        for pattern, label, reason, risk in _VHOST_COMPILED:
            if pattern.match(first_label):
                r["flag"] = {"label": label, "reason": reason, "risk": risk}
                break
    return results


# Tecnologías con una herramienta específica que conviene lanzar después.
_TECH_TIPS = {
    "wordpress": ("WordPress", "lanza wpscan para sacar usuarios, plugins y temas vulnerables", "alta"),
    "phpmyadmin": ("phpMyAdmin", "prueba credenciales por defecto y busca su versión en searchsploit", "alta"),
    "joomla": ("Joomla", "lanza joomscan para buscar extensiones vulnerables", "media"),
    "drupal": ("Drupal", "lanza droopescan; varias versiones tienen exploits conocidos (Drupalgeddon)", "media"),
}


def annotate_tech(results):
    """Marca las tecnologías que dan una pista clara de por dónde seguir: un
    CMS con escáner propio, o cualquier cosa que enseñe su versión exacta
    (con la versión ya se puede buscar en searchsploit)."""
    for r in results:
        r["flag"] = None
        r["searchsploit"] = ""
        tip = _TECH_TIPS.get(r["name"].lower())
        if tip:
            label, reason, risk = tip
            r["flag"] = {"label": label, "reason": reason, "risk": risk}
        # "5.2.4-2ubuntu5.10" -> "5.2.4": searchsploit busca por versión de
        # upstream, el sufijo de la distro solo estorba.
        numeric = re.match(r"\d+(?:\.\d+)*", r["version"])
        if numeric:
            r["searchsploit"] = f"searchsploit {r['name']} {numeric.group(0)}"
            if not r["flag"]:
                r["flag"] = {
                    "label": "Versión expuesta",
                    "reason": "con la versión exacta se pueden buscar exploits públicos",
                    "risk": "media",
                }
    return results
