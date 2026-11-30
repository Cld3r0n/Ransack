"""Genera banner.png (inglés) y banner-es.png (español) para los dos
README -- mismo estilo que el banner de ExploitRadar, con la paleta y el
monograma de Ransack."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 360
BG = (11, 13, 18, 255)       # #0b0d12
FG = (225, 29, 72, 255)      # #e11d48
DIM = (138, 143, 160, 255)   # #8a8fa0


def make_banner(tag: str, out_path: str) -> None:
    img = Image.new("RGBA", (W, H), BG)

    # resplandor suave detrás del icono
    icon_cx, icon_cy, icon_r = 210, 190, 85
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    glow_draw.ellipse(
        [icon_cx - icon_r * 1.6, icon_cy - icon_r * 1.6, icon_cx + icon_r * 1.6, icon_cy + icon_r * 1.6],
        fill=(225, 29, 72, 80),
    )
    glow = glow.filter(ImageFilter.GaussianBlur(55))
    img = Image.alpha_composite(img, glow)

    draw = ImageDraw.Draw(img)

    # líneas finas arriba/abajo, estilo terminal
    for y in (34, H - 34):
        draw.line([(50, y), (W - 50, y)], fill=(225, 29, 72, 45), width=1)

    # puntitos de ventana de terminal (decorativos)
    for x in (50, 74, 98):
        draw.ellipse([x - 6, 50 - 6, x + 6, 50 + 6], fill=(38, 43, 56, 255))

    # icono: mismo aro + "R" que el icon.png de la app
    draw.ellipse(
        [icon_cx - icon_r, icon_cy - icon_r, icon_cx + icon_r, icon_cy + icon_r],
        outline=FG, width=8,
    )
    r_font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 110)
    r_bbox = draw.textbbox((0, 0), "R", font=r_font)
    rw, rh = r_bbox[2] - r_bbox[0], r_bbox[3] - r_bbox[1]
    draw.text((icon_cx - rw / 2 - r_bbox[0], icon_cy - rh / 2 - r_bbox[1]), "R", font=r_font, fill=FG)

    # título + eslogan
    title_font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 72)
    tag_font = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 20)

    title = "RANSACK"

    text_x = icon_cx + icon_r + 60
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    title_h = title_bbox[3] - title_bbox[1]
    title_y = icon_cy - title_h - 6

    draw.text((text_x, title_y), title, font=title_font, fill=FG)
    draw.text((text_x + 2, title_y + title_h + 22), tag, font=tag_font, fill=DIM)

    img.convert("RGB").save(out_path)
    print(f"{out_path} generado")


make_banner("Web recon for redteam: hidden paths, vhosts and technologies", "banner.png")
make_banner("Recon web para redteam: rutas ocultas, vhosts y tecnologías", "banner-es.png")
