"""Colour arithmetic (LH §4.2, §15 R19).

A white lamp takes Kelvin directly. A pure colour lamp approximates the same white
on the Planckian locus, using the cubic spline of Kim et al. (2002). Colour
distances follow CIEDE2000.
"""

import math

MINIMUM_KELVIN = 1667
MAXIMUM_KELVIN = 25000


def kelvin_to_xy(kelvin: int) -> tuple[float, float]:
    """CIE 1931 chromaticity of a colour temperature, rounded to four places."""
    t = float(min(MAXIMUM_KELVIN, max(MINIMUM_KELVIN, kelvin)))
    if t <= 4000:
        x = -266123900 / t**3 - 234358.9 / t**2 + 877.6956 / t + 0.179910
    else:
        x = -3025846900 / t**3 + 2107037.9 / t**2 + 222.6347 / t + 0.240390
    if t <= 2222:
        y = -1.1063814 * x**3 - 1.34811020 * x**2 + 2.18555832 * x - 0.20219683
    elif t <= 4000:
        y = -0.9549476 * x**3 - 1.37418593 * x**2 + 2.09137015 * x - 0.16748867
    else:
        y = 3.0817580 * x**3 - 5.87338670 * x**2 + 3.75112997 * x - 0.37001483
    return round(x, 4), round(y, 4)


type RGB = tuple[int, int, int]


def _linear(channel: int) -> float:
    value = channel / 255
    if value > 0.04045:
        return float(((value + 0.055) / 1.055) ** 2.4)
    return value / 12.92


def _xyz(colour: RGB) -> tuple[float, float, float]:
    """sRGB to CIE XYZ with the white point D65."""
    r, g, b = (_linear(channel) for channel in colour)
    return (
        0.4124564 * r + 0.3575761 * g + 0.1804375 * b,
        0.2126729 * r + 0.7151522 * g + 0.0721750 * b,
        0.0193339 * r + 0.1191920 * g + 0.9503041 * b,
    )


def rgb_to_xy(colour: RGB) -> tuple[float, float]:
    """Chromaticity of a colour; black has none and takes the white point D65."""
    x, y, z = _xyz(colour)
    total = x + y + z
    if total <= 0:
        return 0.3127, 0.329
    return round(x / total, 4), round(y / total, 4)


def rgb_to_lab(colour: RGB) -> tuple[float, float, float]:
    def scaled(value: float) -> float:
        if value > 216 / 24389:
            return float(value ** (1 / 3))
        return (24389 / 27 * value + 16) / 116

    x, y, z = _xyz(colour)
    fx, fy, fz = scaled(x / 0.95047), scaled(y), scaled(z / 1.08883)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e(first: RGB, second: RGB) -> float:
    """Colour difference CIEDE2000 (LH §15 R19).

    At the white point both chroma values are zero and no hue exists; every term
    that would divide by them is zero there.
    """
    l1, a1, b1 = rgb_to_lab(first)
    l2, a2, b2 = rgb_to_lab(second)
    chroma = (math.hypot(a1, b1) + math.hypot(a2, b2)) / 2
    g = (1 - math.sqrt(chroma**7 / (chroma**7 + 25**7))) / 2
    a1, a2 = a1 * (1 + g), a2 * (1 + g)
    c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    h1 = math.degrees(math.atan2(b1, a1)) % 360
    h2 = math.degrees(math.atan2(b2, a2)) % 360
    turn = 0.0
    if c1 and c2:
        turn = (h2 - h1 + 180) % 360 - 180
    hue = h1 + h2
    if c1 and c2:
        if abs(h1 - h2) > 180:
            hue += 360 if hue < 360 else -360
        hue /= 2
    delta_l, delta_c = l2 - l1, c2 - c1
    delta_h = 2 * math.sqrt(c1 * c2) * math.sin(math.radians(turn) / 2)
    lightness, mean = (l1 + l2) / 2, (c1 + c2) / 2
    t = (
        1
        - 0.17 * math.cos(math.radians(hue - 30))
        + 0.24 * math.cos(math.radians(2 * hue))
        + 0.32 * math.cos(math.radians(3 * hue + 6))
        - 0.20 * math.cos(math.radians(4 * hue - 63))
    )
    s_l = 1 + 0.015 * (lightness - 50) ** 2 / math.sqrt(20 + (lightness - 50) ** 2)
    s_c = 1 + 0.045 * mean
    s_h = 1 + 0.015 * mean * t
    rotation = (
        -2
        * math.sqrt(mean**7 / (mean**7 + 25**7))
        * math.sin(math.radians(60 * math.exp(-(((hue - 275) / 25) ** 2))))
    )
    return math.sqrt(
        (delta_l / s_l) ** 2
        + (delta_c / s_c) ** 2
        + (delta_h / s_h) ** 2
        + rotation * (delta_c / s_c) * (delta_h / s_h)
    )
