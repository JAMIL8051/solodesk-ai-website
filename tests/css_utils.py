"""Small helpers for reading CSS custom properties and checking colour contrast."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS_DIR = ROOT / "css"

_COMMENT = re.compile(r"/\*.*?\*/", re.S)
# The look-behind stops BEM class names such as .btn--primary:hover matching.
_DECLARATION = re.compile(r"(?<![\w-])(--[\w-]+)\s*:\s*([^;{}]+);")
_VAR_USE = re.compile(r"var\(\s*(--[\w-]+)\s*(?:,[^)]*)?\)")
_PURE_VAR = re.compile(r"var\(\s*(--[\w-]+)\s*\)")
_RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")


def strip_comments(css):
    """Remove /* ... */ comments so they never affect a check."""
    return _COMMENT.sub("", css)


def read_css(name):
    """Return a stylesheet from css/ with comments removed."""
    return strip_comments((CSS_DIR / name).read_text(encoding="utf-8"))


def custom_properties(css):
    """Map every custom property declared in the text to its raw value."""
    return {name: value.strip() for name, value in _DECLARATION.findall(css)}


def used_vars(css):
    """Return the set of custom property names read through var()."""
    return set(_VAR_USE.findall(css))


def resolve(name, props, depth=0):
    """Follow plain var(--x) aliases until a concrete value is reached."""
    if depth > 10:
        raise ValueError(f"var() alias cycle at {name}")
    value = props[name]
    alias = _PURE_VAR.fullmatch(value)
    return resolve(alias.group(1), props, depth + 1) if alias else value


def rules(css):
    """Yield (selectors, declarations) for each rule, including rules nested in @media."""
    for selector_text, body in _RULE.findall(css):
        selectors = [s.strip() for s in selector_text.split(",")]
        yield selectors, body


def declarations_for(css, selector):
    """Join the declaration blocks of every rule that lists this exact selector."""
    return " ".join(body for selectors, body in rules(css) if selector in selectors)


def hex_to_rgb(value):
    """Convert #RGB or #RRGGBB to an (r, g, b) tuple of 0-255 integers."""
    digits = value.strip().lstrip("#")
    if len(digits) == 3:
        digits = "".join(ch * 2 for ch in digits)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", digits):
        raise ValueError(f"not a hex colour: {value!r}")
    return tuple(int(digits[i:i + 2], 16) for i in (0, 2, 4))


def relative_luminance(hex_value):
    """WCAG 2.x relative luminance of an sRGB colour."""
    def linear(channel):
        c = channel / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (linear(c) for c in hex_to_rgb(hex_value))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(foreground, background):
    """WCAG contrast ratio between two hex colours (1.0 to 21.0)."""
    lighter, darker = sorted(
        (relative_luminance(foreground), relative_luminance(background)), reverse=True
    )
    return (lighter + 0.05) / (darker + 0.05)
