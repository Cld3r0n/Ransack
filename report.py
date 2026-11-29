"""Genera el informe en Markdown de un escaneo de Ransack -- mismo patrón
que report.py en ExploitRadar: una lista de líneas que se unen al final.
"""
from datetime import datetime


def generate_report(target: str, results: list) -> str:
    lines = []
    lines.append(f"# Informe Ransack — {target}")
    lines.append("")
    lines.append(f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"Rutas encontradas: {len(results)}")
    lines.append("")

    flagged = [r for r in results if r.get("flag")]
    if flagged:
        lines.append("## Hallazgos destacados")
        lines.append("")
        for r in flagged:
            lines.append(f"### {r['flag']['label']} ({r['flag']['risk']})")
            lines.append(f"- **URL:** {r['url']}")
            lines.append(f"- **Por qué:** {r['flag']['reason']}")
            lines.append("")

    lines.append("## Todos los resultados")
    lines.append("")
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
