"""Capa de inteligencia sobre los resultados en bruto de un escaneo --
igual que recommendations.py en ExploitRadar, pero para rutas web en vez
de servicios de nmap: destaca qué hallazgos merece la pena mirar primero
en vez de dejar al usuario buscarlos a ojo entre decenas de resultados.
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
