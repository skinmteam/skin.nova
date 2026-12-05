from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "media"
MEDIA.mkdir(exist_ok=True)
WIDTH, HEIGHT = 1920, 1080

# Generate the original dark cinematic background.
background = Image.new("RGB", (WIDTH, HEIGHT))
pixels = background.load()
for y in range(HEIGHT):
    for x in range(WIDTH):
        glow = max(
            0.0,
            1.0 - math.sqrt(((x - 1450) / 1000) ** 2 + ((y - 260) / 750) ** 2),
        )
        pixels[x, y] = (
            int(8 + 15 * glow),
            int(8 + 2 * glow),
            int(12 + 3 * glow),
        )
background.save(MEDIA / "background.png", optimize=True)

# Dark gradient for readable foreground content.
fade = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
draw = ImageDraw.Draw(fade)
for x in range(WIDTH):
    alpha = int(215 * (1 - x / WIDTH))
    draw.line((x, 0, x, HEIGHT), fill=(0, 0, 0, alpha))
fade.save(MEDIA / "hero_fade.png", optimize=True)

# Focus and OSD textures used by the skin.
texture_colors = [
    ("button.png", (30, 30, 32, 230)),
    ("button_focus.png", (229, 9, 20, 255)),
    ("focus_border.png", (229, 9, 20, 255)),
    ("osd_panel.png", (10, 10, 12, 235)),
]
for name, color in texture_colors:
    Image.new("RGBA", (8, 8), color).save(MEDIA / name)

# Create the NOVA wordmark used in the interface.
logo = Image.new("RGBA", (500, 140))
logo_draw = ImageDraw.Draw(logo)
try:
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 100)
except OSError:
    font = ImageFont.load_default()
logo_draw.text((5, 10), "NOVA", font=font, fill=(229, 9, 20, 255))
logo.save(MEDIA / "logo.png")
background.resize((1280, 720), Image.Resampling.LANCZOS).save(
    ROOT / "fanart.jpg", quality=86
)

# Kodi's official add-on checker requires a 256x256 or 512x512 icon.
# Preserve the existing NOVA artwork while exporting the accepted 512px size.
icon_path = ROOT / "icon.png"
with Image.open(icon_path) as original:
    icon = original.convert("RGBA")
    if icon.size != (512, 512):
        icon = icon.resize((512, 512), Image.Resampling.LANCZOS)
    icon.save(icon_path, format="PNG", optimize=True)
