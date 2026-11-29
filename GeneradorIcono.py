"""Genera icon.png con Pillow -- corre en Windows, sin depender de
herramientas exclusivas de Linux (rsvg-convert), igual que se hizo con
el icono de ExploitRadar."""
from PIL import Image, ImageDraw, ImageFont

SIZE = 256
BG = (11, 13, 18, 255)       # #0b0d12
ACCENT = (225, 29, 72, 255)  # #e11d48

img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

radius = 56
draw.rounded_rectangle([0, 0, SIZE - 1, SIZE - 1], radius=radius, fill=BG)
draw.rounded_rectangle([5, 5, SIZE - 6, SIZE - 6], radius=radius - 5, outline=ACCENT, width=10)

font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 170)
text = "R"
bbox = draw.textbbox((0, 0), text, font=font)
tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
draw.text(((SIZE - tw) / 2 - bbox[0], (SIZE - th) / 2 - bbox[1]), text, font=font, fill=ACCENT)

img.save("icon.png")
print("Guardado icon.png")
