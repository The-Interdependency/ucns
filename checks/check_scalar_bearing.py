"""Spec check for src/ucns/scalar_bearing.py (Recovery ledger U-2).

Declared function (CANON.md:66-87; MSDMD CONTRACT
``unicode_scalar_has_one_space_relative_bearing`` in the module header; both
authored by Erin Spencer <erin.eps.hovel@gmail.com>, commits b9685af/1edfa59):
one valid Unicode scalar has exactly one exact SPACE-relative turn
((scalar - 0x20) mod 0x110000) / 0x110000; SPACE is turn zero; the full scalar
range is the modulus; surrogates are refused holes, not compressed out; no
normalization.

Scope: this is a numbering contract. It does NOT show that geometry carries
glyph identity (ledger U-1 stays FALSIFIED for unicode_gonol).
"""
from fractions import Fraction
import unicodedata

MODULE = "scalar_bearing"
SPEC = "CANON.md:66-87 + module CONTRACTS (erin.eps.hovel@gmail.com)"

# Hand-derived literals: (glyph, numerator over 0x110000 == 1114112).
EXPECTED = {
    " ": 0,                 # SPACE is turn zero
    "A": 33,                # 0x41 - 0x20
    "\u00eb": 203,          # ë: 0xEB - 0x20
    "\x1f": 1114111,        # wraps: -1 mod 0x110000
    "\x00": 1114080,        # -32 mod 0x110000
    "\ue000": 57312,        # first scalar after the surrogate hole: 0xE000 - 0x20
    "\U0010ffff": 1114079,  # last scalar
    "\u212b": 8459,         # ANGSTROM SIGN, must not become U+00C5
    "\u00c5": 165,          # LATIN CAPITAL A WITH RING
    "\U0001f600": 128480,   # 0x1F600 - 0x20, one scalar regardless of encoding width
}


def check(m):
    assert m.SPACE_SCALAR == 0x20 and m.UNICODE_SCALAR_MODULUS == 0x110000
    for glyph, numerator in EXPECTED.items():
        turn = m.unicode_scalar_turn(glyph)
        assert type(turn) is Fraction, f"turn for U+{ord(glyph):04X} is not exact"
        assert turn == Fraction(numerator, 1114112), (
            f"U+{ord(glyph):04X}: got {turn}, spec gives {numerator}/1114112")
        assert 0 <= turn < 1
    # canonically equivalent scalars keep distinct bearings
    assert m.unicode_scalar_turn("\u212b") != m.unicode_scalar_turn("\u00c5")
    # surrogates are refused holes
    for value in (0xD800, 0xDBFF, 0xDC00, 0xDFFF):
        try:
            m.unicode_scalar_turn(chr(value))
        except ValueError:
            pass
        else:
            raise AssertionError(f"surrogate U+{value:04X} was admitted")
    # exactly one scalar per glyph: a decomposed sequence is not one glyph
    for bad in ("e\u0301", "", "ab"):
        try:
            m.unicode_scalar_turn(bad)
        except TypeError:
            pass
        else:
            raise AssertionError(f"{bad!r} admitted as one scalar")


def _float_turn(m):
    def turn(c):
        return Fraction(((m.scalar_value(c) - 0x20) % 0x110000) / 0x110000)
    m.unicode_scalar_turn = turn


def _no_space_origin(m):
    m.unicode_scalar_turn = lambda c: Fraction(m.scalar_value(c), 0x110000)


def _compressed_surrogates(m):
    def turn(c):
        v = m.scalar_value(c)
        v = v - 0x800 if v > 0xDFFF else v  # close the surrogate gap
        return Fraction((v - 0x20) % 0x110000, 0x110000)
    m.unicode_scalar_turn = turn


def _normalized(m):
    original = m.unicode_scalar_turn
    m.unicode_scalar_turn = lambda c: original(unicodedata.normalize("NFC", c)[:1] if len(c) == 1 else c)


def _utf8_width(m):
    def turn(c):
        m.scalar_value(c)
        return Fraction(int.from_bytes(c.encode("utf-8"), "big") % 0x110000, 0x110000)
    m.unicode_scalar_turn = turn


def _bmp_modulus(m):
    m.unicode_scalar_turn = lambda c: Fraction((m.scalar_value(c) - 0x20) % 0x10000, 0x10000)


SUBSTITUTIONS = {
    "float arithmetic instead of exact turn": _float_turn,
    "code point / modulus with no SPACE origin": _no_space_origin,
    "surrogate hole compressed out of the circle": _compressed_surrogates,
    "NFC normalization before bearing": _normalized,
    "UTF-8 byte value instead of scalar value": _utf8_width,
    "BMP (UTF-16 unit) modulus instead of full scalar range": _bmp_modulus,
}
