"""Spec check for src/ucns/mpfr_interval.py.

Declared function: Erin's docs/UCNS_P7_GENERIC_INTERVAL_CERTIFICATE.md
(f70347e, Erin Spencer <erin.eps.hovel@gmail.com>, lines 5, 15-21, 115-116),
docs/UCNS_P7_EXACT_MILNOR_ALEXANDER.md:13 (e316366, same author), and the
module's MSDMD header. The backend is "direct system MPFR with explicit
directed rounding" and gives outward-rounded enclosures, including atan2.
"A missing library or ambiguous interval is a failed certificate, not
permission to fall back to point arithmetic."

The module was created in e316366 (erin.eps.hovel). Codex (0c8e9fc) later
added NaN and exact-input guards; those contracts are suspect and are not used
as the spec. Their behavior is checked only as the "ambiguous interval fails"
rule from Erin's doc.

Each enclosure is compared with the exact true value, using endpoints read
out with outward-directed decimal conversion. Expected bounds are hand-written
literals.
"""
from fractions import Fraction as F

MODULE = "mpfr_interval"
SPEC = "UCNS_P7_GENERIC_INTERVAL_CERTIFICATE.md:5,15-21,115-116 (f70347e, erin.eps.hovel@gmail.com)"

# pi to 60 digits, typed by hand: PI_LO < pi < PI_HI
PI_LO = F("3.14159265358979323846264338327950288419716939937510"
          "58209749445923078164062862089986280348253421170679")
PI_HI = PI_LO + F(1, 10 ** 100)


def _bounds(iv):
    lo, hi = F(iv.lower_decimal()), F(iv.upper_decimal())
    assert lo <= hi
    return lo, hi


def _binary_strict(iv):
    assert iv.lo.compare(iv.hi) < 0, "irrational/inexact value returned as a point, not an enclosure"


def _strict_enclosure(iv, value, max_width=F(1, 2 ** 240)):
    _binary_strict(iv)
    lo, hi = _bounds(iv)
    assert lo < value < hi, f"[{lo}, {hi}] does not strictly enclose {value}"
    assert hi - lo < max_width, "enclosure is not at working precision"


def check(m):
    assert "mpfr" in (m._LIB_NAME or ""), "not bound to system libmpfr"
    assert m.mpfr_version()[0].isdigit()
    third = m.MPInterval.rational(F(1, 3))
    _strict_enclosure(third, F(1, 3))          # 1/3 is not a binary number
    lo, hi = _bounds(m.MPInterval.rational(F(3, 8)))
    assert lo == hi == F(3, 8)                 # exactly representable -> exact
    tenth = m.MPInterval.decimal("0.1")
    _strict_enclosure(tenth, F(1, 10))
    # arithmetic keeps outward rounding
    _strict_enclosure(third + tenth, F(13, 30))
    _strict_enclosure(third - tenth, F(7, 30))
    _strict_enclosure(third * tenth, F(1, 30))
    _strict_enclosure(tenth / third, F(3, 10))
    two = m.MPInterval.rational(2)
    r2_lo, r2_hi = _bounds(two.sqrt())
    assert r2_lo * r2_lo < 2 < r2_hi * r2_hi and r2_hi - r2_lo < F(1, 2 ** 240)
    # pi and turns
    _binary_strict(m.MPInterval.pi())
    p_lo, p_hi = _bounds(m.MPInterval.pi())
    assert p_lo <= PI_HI and PI_LO <= p_hi and p_lo < p_hi and p_hi - p_lo < F(1, 2 ** 240)
    s_lo, s_hi = _bounds(m.sin_turn(F(1, 12)))   # sin(pi/6) = 1/2 exactly
    assert s_lo < F(1, 2) < s_hi
    c_lo, c_hi = _bounds(m.cos_turn(F(1, 6)))    # cos(pi/3) = 1/2
    assert c_lo < F(1, 2) < c_hi
    assert _bounds(m.sin_turn(F(1, 4))) == (F(1), F(1))
    # outward atan2: atan2(1,1) = pi/4, atan2(1,-1) = 3pi/4
    one = m.MPInterval.rational(1)
    quarter = m.atan2_interval(one, one)
    _binary_strict(quarter)
    a_lo, a_hi = _bounds(quarter)
    assert a_lo < PI_HI / 4 and PI_LO / 4 < a_hi and a_lo < a_hi and a_hi - a_lo < F(1, 2 ** 240)
    three_q = m.atan2_interval(one, -one)
    _binary_strict(three_q)
    b_lo, b_hi = _bounds(three_q)
    assert b_lo < 3 * PI_HI / 4 and 3 * PI_LO / 4 < b_hi
    # a box: atan2 over [1,2] x [1,2] must cover [atan(1/2), atan(2)] incl. pi/4
    box = m.MPInterval(m.MPInterval.rational(1).lo, m.MPInterval.rational(2).hi)
    w_lo, w_hi = _bounds(m.atan2_interval(box, box))
    assert w_lo < F("0.4636476090008061163") and F("1.1071487177940905029") < w_hi  # atan(1/2), atan(2)
    # ambiguous intervals fail closed, not point fallback
    origin = m.MPInterval(m.MPInterval.rational(-1).lo, m.MPInterval.rational(1).hi)
    for bad in (lambda: m.atan2_interval(origin, origin),
                lambda: m.atan2_interval(origin, -two),   # crosses branch cut
                lambda: m.MPInterval.decimal("nan"),
                lambda: m.flat_step_interval(origin)):
        try:
            bad()
        except m.MPFRError:
            pass
        else:
            raise AssertionError("ambiguous interval accepted")
    # flat step: f(1/2) = 1/2 exactly by symmetry
    f_lo, f_hi = _bounds(m.flat_step_point(F(1, 2)))
    assert f_lo <= F(1, 2) <= f_hi and f_hi - f_lo < F(1, 2 ** 230)
    # exp(1) brackets e (hand digits)
    e_lo, e_hi = _bounds(one.exp())
    assert e_lo < F("2.71828182845904523536028747135266249776") and F("2.71828182845904523536028747135266249775") < e_hi


def _nearest(m):
    b, u = m._binary, m._unary
    m._binary = lambda name, l, r, rounding: b(name, l, r, m.MPFR_RNDN)
    m._unary = lambda name, v, rounding: u(name, v, m.MPFR_RNDN)
    orig = m.MPNumber.rational.__func__
    m.MPNumber.rational = classmethod(lambda cls, value, *, precision=m.DEFAULT_PRECISION_BITS, rounding:
                                      orig(cls, value, precision=precision, rounding=m.MPFR_RNDN))


def _binary64(m):
    """Exact inputs rounded through Python float (binary64) before entering MPFR."""
    def rational(value, *, precision=m.DEFAULT_PRECISION_BITS):
        text = repr(float(F(value)))
        point = m.MPNumber.decimal_value(text, precision=precision, rounding=m.MPFR_RNDN)
        return m.MPInterval(point, point.copy())
    m.MPInterval.rational = staticmethod(rational)


def _atan2_nearest(m):
    real = m._mpfr_atan2
    m._mpfr_atan2 = lambda out, y, x, rounding: real(out, y, x, m.MPFR_RNDN)


def _atan2_center_only(m):
    real = m.atan2_interval

    def atan2(y, x):
        mid = lambda iv: m.MPInterval(iv.lo, iv.lo)  # noqa: E731
        return real(mid(y), mid(x))
    m.atan2_interval = atan2


def _no_nan_guard(m):
    m.MPNumber._require_ordered = lambda self: None


def _fallback_on_ambiguity(m):
    real = m.atan2_interval

    def atan2(y, x):
        try:
            return real(y, x)
        except m.MPFRError:
            z = m.MPInterval.rational(0)
            return z
    m.atan2_interval = atan2


SUBSTITUTIONS = {
    "round-to-nearest point arithmetic in the interval API": _nearest,
    "binary64-precision endpoints": _binary64,
    "atan2 with nearest rounding": _atan2_nearest,
    "atan2 from one corner only (no box enclosure)": _atan2_center_only,
    "NaN accepted as ordered evidence": _no_nan_guard,
    "point fallback when the interval is ambiguous": _fallback_on_ambiguity,
}
