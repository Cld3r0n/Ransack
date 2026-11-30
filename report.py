"""Genera el informe en Markdown de un escaneo de Ransack -- mismo patrón
que report.py en ExploitRadar: una lista de líneas que se unen al final.
"""
from datetime import datetime

MODE_TITLES = {
    "paths": ("rutas ocultas", "Rutas encontradas"),
    "vhosts": ("virtual hosts", "Vhosts encontrados"),
    "tech": ("tecnologías", "Tecnologías identificadas"),
}


def generate_report(target: str, results: list, mode: str = "paths") -> str:
    what, count_label = MODE_TITLES.get(mode, MODE_TITLES["paths"])
    lines = []
    lines.append(f"# Informe Ransack — {what} en {target}")
    lines.append("")
    lines.append(f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"{count_label}: {len(results)}")
    lines.append("")

    flagged = [r for r in results if r.get("flag")]
    if flagged:
        lines.append("## Hallazgos destacados")
        lines.append("")
        for r in flagged:
            subject = f"{r['name']} {r['version']}".strip() if mode == "tech" else r["url"]
            lines.append(f"### {r['flag']['label']} ({r['flag']['risk']})")
            lines.append(f"- **{'Tecnología' if mode == 'tech' else 'URL'}:** {subject}")
            lines.append(f"- **Por qué:** {r['flag']['reason']}")
            if r.get("searchsploit"):
                lines.append(f"- **Siguiente paso:** `{r['searchsploit']}`")
            lines.append("")

    lines.append("## Todos los resultados")
    lines.append("")
    if mode == "tech":
        lines.append("| Tecnología | Versión | Detalle |")
        lines.append("|---|---|---|")
        for r in results:
            detail = (r.get("detail") or "—").replace("|", "\\|")
            lines.append(f"| {r['name']} | {r['version'] or '—'} | {detail} |")
    else:
        lines.append("| Estado | URL | Tamaño | Redirección |")
        lines.append("|---|---|---|---|")
        for r in results:
            redirect = r.get("redirectlocation") or "—"
            lines.append(f"| {r['status']} | {r['url']} | {r['length']} | {redirect} |")
    lines.append("")

    lines.append("---")
    lines.append("_Notas manuales:_")
    lines.append("")
    return "\n".join(lines)


def save_report(markdown_text: str, path) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(markdown_text)
