/* Test-only binary32 primitive. It restores the calling thread's MXCSR. */
#include <stdint.h>
#include <xmmintrin.h>
#include <emmintrin.h>

uint64_t f32_operation(uint32_t a, uint32_t b, uint32_t operation, uint32_t rm) {
    static const unsigned rounding[4] = {0, 3, 2, 1};
    unsigned saved = _mm_getcsr();
    unsigned flags;
    uint32_t value;
    __m128 x = _mm_castsi128_ps(_mm_cvtsi32_si128((int)a));
    __m128 y = _mm_castsi128_ps(_mm_cvtsi32_si128((int)b));
    __m128 result;
    _mm_setcsr(0x1f80u | (rounding[rm & 3] << 13));
    switch (operation) {
    case 0: result = _mm_add_ss(x, y); break;
    case 1: result = _mm_sub_ss(x, y); break;
    case 2: result = _mm_mul_ss(x, y); break;
    case 4: result = _mm_sqrt_ss(x); break;
    case 32: result = _mm_cvtsi32_ss(_mm_setzero_ps(), (int32_t)a); break;
    case 13: result = _mm_castsi128_ps(_mm_cvtsi32_si128(_mm_cvttss_si32(x))); break;
    case 7: result = _mm_castsi128_ps(_mm_cvtsi32_si128((int)(a ^ 0x80000000u))); break;
    case 60: result = _mm_cmplt_ss(x, y); break;
    default: result = _mm_setzero_ps(); break;
    }
    value = (uint32_t)_mm_cvtsi128_si32(_mm_castps_si128(result));
    if (operation == 60) value = value != 0;
    flags = _mm_getcsr() & 63;
    _mm_setcsr(saved);
    return (uint64_t)value | ((uint64_t)flags << 32);
}
