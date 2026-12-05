from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "media"
MEDIA.mkdir(parents=True, exist_ok=True)

WIDTH, HEIGHT = 1920, 1080

# Original dark cinematic background.
background = Image.new("RGB", (WIDTH, HEIGHT))
pixels = background.load()
for y in range(HEIGHT):
    for x in range(WIDTH):
        glow = max(
            0.0,
            1.0 - math.sqrt(((x - 1500) / 1000) ** 2 + ((y - 230) / 760) ** 2),
        )
        pixels[x, y] = (
            int(7 + 17 * glow),
            int(8 + 4 * glow),
            int(12 + 6 * glow),
        )
background.save(MEDIA / "background.png", optimize=True)

# Horizontal fade lets featured fanart remain visible on the right while the
# title, logo, release information and plot stay legible on the left.
fade = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
fade_draw = ImageDraw.Draw(fade)
for x in range(WIDTH):
    alpha = int(232 * max(0, 1 - x / (WIDTH * 0.86)))
    fade_draw.line((x, 0, x, HEIGHT), fill=(0, 0, 0, alpha))
fade.save(MEDIA / "hero_fade.png", optimize=True)

# Simple stretched textures for Kodi controls.
Image.new("RGBA", (8, 8), (16, 17, 21, 242)).save(MEDIA / "button.png")
Image.new("RGBA", (8, 8), (229, 9, 20, 255)).save(MEDIA / "button_focus.png")
Image.new("RGBA", (8, 8), (229, 9, 20, 255)).save(MEDIA / "focus_border.png")
Image.new("RGBA", (8, 8), (10, 10, 12, 238)).save(MEDIA / "osd_panel.png")

# Rounded navigation/category pills.
chip = Image.new("RGBA", (356, 100), (0, 0, 0, 0))
chip_draw = ImageDraw.Draw(chip)
chip_draw.rounded_rectangle(
    (2, 2, 353, 97), radius=24,
    fill=(25, 27, 32, 235),
    outline=(95, 99, 108, 105), width=2,
)
chip.save(MEDIA / "chip.png", optimize=True)

chip_focus = Image.new("RGBA", (356, 100), (0, 0, 0, 0))
focus_draw = ImageDraw.Draw(chip_focus)
focus_draw.rounded_rectangle(
    (2, 2, 353, 97), radius=24,
    fill=(229, 9, 20, 255),
    outline=(255, 255, 255, 225), width=2,
)
chip_focus.save(MEDIA / "chip_focus.png", optimize=True)

# Default profile image used only when Kodi has no profile thumbnail.
avatar = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
avatar_draw = ImageDraw.Draw(avatar)
avatar_draw.ellipse((5, 5, 251, 251), fill=(34, 37, 44, 255), outline=(120, 125, 135, 255), width=5)
avatar_draw.ellipse((91, 52, 165, 126), fill=(202, 205, 212, 255))
avatar_draw.rounded_rectangle((51, 142, 205, 252), radius=70, fill=(202, 205, 212, 255))
avatar.save(MEDIA / "profile.png", optimize=True)

# NOVA wordmark.
logo = Image.new("RGBA", (500, 140), (0, 0, 0, 0))
logo_draw = ImageDraw.Draw(logo)
try:
    logo_font = ImageFont.truetype("DejaVuSans-Bold.ttf", 104)
except OSError:
    logo_font = ImageFont.load_default()
logo_draw.text((5, 5), "NOVA", font=logo_font, fill=(229, 9, 20, 255))
logo.save(MEDIA / "logo.png", optimize=True)

background.resize((1280, 720), Image.Resampling.LANCZOS).save(
    ROOT / "fanart.jpg", quality=86
)

# Kodi's add-on checker requires an icon size of 256x256 or 512x512.
icon_path = ROOT / "icon.png"
with Image.open(icon_path) as original:
    icon = original.convert("RGBA")
    if icon.size not in ((256, 256), (512, 512)):
        icon = icon.resize((512, 512), Image.Resampling.LANCZOS)
    icon.save(icon_path, format="PNG", optimize=True)

print("NOVA background, navigation textures, profile fallback, logo and artwork generated.")
