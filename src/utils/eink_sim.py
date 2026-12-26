"""Approximates how the Spectra 6 e-ink panel shows an image, for the web preview.

The panel can only show six colours. The Inky driver maps every pixel to the nearest of them and spreads the
error to the neighbouring pixels (Floyd-Steinberg), so anti-aliased edges, grey fills and gradients turn into
speckled dots. The real dithering happens in the driver, so this can only approximate it. Three preview modes
(device setting ``preview_mode``) cover the range:

* ``off``      the image as sent, no simulation
* ``smooth``   dithered to muted panel colours; a middle-of-the-road look
* ``contrast`` dithered like the driver decides it (against pure colours, so mid-greys become black and white
               dots rather than coloured speckles), shown in deeper colours. Closer to a harsh panel, and
               meant to approximate what the panel tries to draw in the best case.

The palettes are also used by weather_icons/preview.html; keep the two in step.
"""
from PIL import Image

MODES = ("off", "smooth", "contrast")
LABELS = {"off": "Off (exact image)", "smooth": "Dithered (smooth)", "contrast": "Dithered (high contrast)"}

# order: black, white, green, blue, red, yellow
# colour used to decide which of the six a pixel becomes, and colour the panel shows for it
_MUTED = [(26, 27, 38), (235, 235, 230), (45, 110, 70), (40, 80, 170), (170, 45, 40), (220, 200, 60)]
_PURE = [(0, 0, 0), (255, 255, 255), (0, 255, 0), (0, 0, 255), (255, 0, 0), (255, 255, 0)]
_DEEP = [(10, 10, 16), (240, 240, 235), (20, 110, 55), (30, 65, 190), (190, 30, 30), (235, 210, 40)]
PALETTES = {
    "smooth": (_MUTED, _MUTED),
    "contrast": (_PURE, _DEEP),
}


def default_mode(display):
    """The preview mode when none is set: simulate on the development display, show the plain image otherwise."""
    return "smooth" if getattr(display, "simulates_eink", False) else "off"


def simulate_eink(image, mode="smooth"):
    """Returns an RGB image as the panel would show it in the given mode (see module docstring)."""
    if mode not in PALETTES:
        return image
    decide, show = PALETTES[mode]
    flat = [channel for colour in decide for channel in colour]
    flat += flat[-3:] * (256 - len(decide))
    palette_image = Image.new("P", (1, 1))
    palette_image.putpalette(flat)
    indexed = image.convert("RGB").quantize(palette=palette_image, dither=Image.Dither.FLOYDSTEINBERG)
    indexed.putpalette([channel for colour in show for channel in colour]
                       + list(show[-1]) * (256 - len(show)))
    return indexed.convert("RGB")
