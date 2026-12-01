from tools.experiments import game_owner_segment_query_151c87e0_packet as target_packet
"""Exact finite single arithmetic for this packet's normal-result probe domain.

Not R4300 denormal/exception emulation: reject nonfinite operands, nonzero
subnormal results and overflow instead of silently supplying an IEEE oracle.
"""
from fractions import Fraction
from functools import lru_cache
import math, struct

def bits(x): return struct.unpack('>I', struct.pack('>f', x))[0]
def floating(x): return struct.unpack('>f', struct.pack('>I', x))[0]

@lru_cache(maxsize=65536)
def arithmetic(a, b, fn, rm=0):
    x, y = floating(a), floating(b)
    assert math.isfinite(x) and math.isfinite(y) and 0 <= rm < 4
    assert fn in (0, 1, 2, 3)
    if fn == 3: assert y != 0.0
    fx, fy = Fraction(x), Fraction(y)
    exact = fx + fy if fn == 0 else fx - fy if fn == 1 else fx * fy if fn == 2 else fx / fy
    if not exact:
        if fn in (2, 3): sign = (a ^ b) & 0x80000000
        else:
            effective = b ^ (0x80000000 if fn == 1 else 0)
            same_zero_sign = a & 0x7FFFFFFF == effective & 0x7FFFFFFF == 0 and not (a ^ effective) & 0x80000000
            sign = a & 0x80000000 if same_zero_sign else 0x80000000 if rm == 3 else 0
        return sign, 0
    sign = 0x80000000 if exact < 0 else 0
    value = abs(exact)
    n, d = value.numerator, value.denominator
    exponent = n.bit_length() - d.bit_length()
    if exponent >= 0:
        if n < d << exponent: exponent -= 1
    elif n << -exponent < d: exponent -= 1
    assert -126 <= exponent <= 127, ('outside normal-result domain', a, b, fn, exponent)
    shift = 23 - exponent
    numerator, denominator = (n << shift, d) if shift >= 0 else (n, d << -shift)
    quotient, remainder = divmod(numerator, denominator)
    upward = (2 * remainder > denominator or 2 * remainder == denominator and quotient & 1) if rm == 0 else bool(remainder) and ((rm == 2 and not sign) or (rm == 3 and sign))
    quotient += bool(upward)
    if quotient == 1 << 24:
        quotient >>= 1
        exponent += 1
    assert exponent <= 127
    result = sign | ((exponent + 127) << 23) | (quotient - (1 << 23))
    return result, 0x1004 if remainder else 0

def self_check():
    one, half_ulp = bits(1.0), bits(2.0 ** -24)
    assert [arithmetic(one, half_ulp, 0, rm)[0] for rm in range(4)] == [one, one, one + 1, one]
    assert [arithmetic(one, bits(3.0), 3, rm)[0] for rm in range(4)] == [0x3EAAAAAB, 0x3EAAAAAA, 0x3EAAAAAB, 0x3EAAAAAA]
    assert arithmetic(bits(-0.0), one, 2)[0] == 0x80000000
    assert arithmetic(one, one, 1, 3)[0] == 0x80000000
    for args in ((0x7F800000, one, 0), (one, 0, 3), (1, one, 2), (0x7F7FFFFF, bits(2), 2)):
        try: arithmetic(*args)
        except AssertionError: pass
        else: raise AssertionError(('unsupported arithmetic accepted', args))

if __name__ == '__main__': self_check(); print('finite normal-result FP32 checks passed')
