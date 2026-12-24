"""Colour temperature for lamps that only know colour (LH §4.2, R19).

A white lamp takes Kelvin directly. A pure colour lamp approximates the same white
on the Planckian locus, using the cubic spline of Kim et al. (2002).
"""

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
