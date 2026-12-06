"""Concrete masked SSE binary32/binary64 primitives for correspondence tests."""
from pathlib import Path
from functools import lru_cache
import ctypes,json,shutil,struct,subprocess,sys,tempfile
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd())]
from tools.experiments import game_staged_coordinate_transition_1511f4d0_match as p
from tools.tests.game_actor_corner_quad_1506e2cc_fp32 import update_fcsr
bits=lambda x:struct.unpack('>I',struct.pack('>f',x))[0]
floating=lambda x:struct.unpack('>f',struct.pack('>I',x))[0]
double_bits=lambda x:struct.unpack('>Q',struct.pack('>d',x))[0]
_library=None
SOURCE=r'''/* Test-only: restore the calling thread's masked FP environment. */
#include <stdint.h>
#include <xmmintrin.h>
#include <emmintrin.h>
void scalar_operation(uint64_t a, uint64_t b, uint32_t operation, uint32_t rm,
                      uint64_t *value, uint32_t *flags) {
    static const unsigned rounding[4] = {0, 3, 2, 1};
    unsigned saved = _mm_getcsr();
    __m128 x = _mm_castsi128_ps(_mm_cvtsi32_si128((int)(uint32_t)a));
    __m128 y = _mm_castsi128_ps(_mm_cvtsi32_si128((int)(uint32_t)b));
    __m128d dx = _mm_castsi128_pd(_mm_cvtsi64_si128((long long)a));
    __m128d dy = _mm_castsi128_pd(_mm_cvtsi64_si128((long long)b));
    int32_t integer = 0;
    __m128 f = _mm_setzero_ps();
    __m128d d = _mm_setzero_pd();
    _mm_setcsr(0x1f80u | (rounding[rm & 3] << 13));
    switch (operation) {
    case 0: f = _mm_add_ss(x, y); break;
    case 1: f = _mm_sub_ss(x, y); break;
    case 2: f = _mm_mul_ss(x, y); break;
    case 36: integer = _mm_cvttss_si32(x); break;
    case 32: f = _mm_cvtsi32_ss(_mm_setzero_ps(), (int32_t)a); break;
    case 64: d = _mm_cvtss_sd(_mm_setzero_pd(), x); break;
    case 65: d = _mm_mul_sd(dx, dy); break;
    case 66: f = _mm_cvtsd_ss(_mm_setzero_ps(), dx); break;
    default: __builtin_trap();
    }
    if (operation == 36) *value = (uint32_t)integer;
    else if (operation == 64 || operation == 65)
        *value = (uint64_t)_mm_cvtsi128_si64(_mm_castpd_si128(d));
    else *value = (uint32_t)_mm_cvtsi128_si32(_mm_castps_si128(f));
    *flags = _mm_getcsr() & 63;
    _mm_setcsr(saved);
}
'''
def prepare():
    global _library
    if _library is not None:return
    where=p.O/'fp-backend-v26';source=where/'scalar_sse.c';library=where/'scalar_sse.so'
    cmd=['gcc','-shared','-fPIC','-O2','-msse2','-mfpmath=sse','-frounding-math','-fno-fast-math','-ffp-contract=off',str(source),'-o',str(library)]
    if where.exists():
        old=json.loads((where/'backend.json').read_bytes());assert source.read_text()==SOURCE and p.sha(library)==old['library_sha256']and cmd==old['command']
    else:
        where.mkdir();source.write_text(SOURCE);q=subprocess.run(cmd,capture_output=True,text=True);(where/'build.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        (where/'backend.json').write_text(json.dumps(dict(command=cmd,source_sha256=p.sha(source),library_sha256=p.sha(library),masked_SSE_reference_only=True,R4300_hardware_NaN_payload_denormal_or_trap_acceptance=False),indent=2)+'\n')
    tmp=Path(tempfile.mkdtemp(prefix='cbfd-n262-fp-'));dst=tmp/'scalar_sse.so';shutil.copyfile(library,dst);assert p.sha(dst)==p.sha(library)
    _library=ctypes.CDLL(str(dst));_library.scalar_operation.argtypes=[ctypes.c_uint64,ctypes.c_uint64,ctypes.c_uint32,ctypes.c_uint32,ctypes.POINTER(ctypes.c_uint64),ctypes.POINTER(ctypes.c_uint32)];_library.scalar_operation.restype=None
@lru_cache(maxsize=65536)
def operation(fn,a,b=0,rm=0):
    prepare();v,f=ctypes.c_uint64(),ctypes.c_uint32();_library.scalar_operation(a,b,fn,rm,ctypes.byref(v),ctypes.byref(f));return v.value,f.value
def calc(fn,a,b,csr):
    v,flags=operation(fn,a,b,csr&3);return v,update_fcsr(csr,flags)
def main():
    checks=[
        (36,bits(1.75),0,[1]*4),
        (36,bits(-1.75),0,[0xffffffff]*4),
        (36,0,0,[0]*4),
        (36,0x7f7fffff,0,[0x80000000]*4),
        (0,bits(1.),0x33800000,[0x3f800000,0x3f800000,0x3f800001,0x3f800000]),
        (2,1,bits(.5),[0,0,1,0]),
        (32,0x7fffffff,0,[0x4f000000,0x4effffff,0x4f000000,0x4effffff]),
        (32,0x80000000,0,[0xcf000000]*4),
        (64,bits(1.5),0,[0x3ff8000000000000]*4),
        (64,0x80000000,0,[0x8000000000000000]*4),
        (65,0x3ff0000000000001,0x3ff0000000000001,[0x3ff0000000000002,0x3ff0000000000002,0x3ff0000000000003,0x3ff0000000000002]),
        (66,0x3ff0000010000000,0,[0x3f800000,0x3f800000,0x3f800001,0x3f800000]),
        (66,0xbff0000010000000,0,[0xbf800000,0xbf800000,0xbf800000,0xbf800001]),
        (66,0x47ffffffe0000000,0,[0x7f800000,0x7f7fffff,0x7f800000,0x7f7fffff]),
        (65,1,0x3fe0000000000000,[0,0,1,0]),
        (66,0x3ff0000000000000,0,[0x3f800000]*4),
    ];rows=[]
    for fn,a,b,want in checks:
        got=[operation(fn,a,b,rm)for rm in range(4)];assert[x for x,_ in got]==want,(fn,hex(a),list(map(hex,want)),got)
        rows.append(dict(operation=fn,a=hex(a),b=hex(b),results=[[hex(v),flags]for v,flags in got]))
    assert all(operation(64,bits(1.5),0,rm)[1]==0 for rm in range(4))
    assert all(operation(66,0x3ff0000010000000,0,rm)[1]&32 for rm in range(4))
    assert all(operation(65,1,0x3fe0000000000000,rm)[1]&48==48 for rm in range(4))
    row=dict(known_bit_checks=len(checks)*4,rounding_modes=4,f32_to_f64_exact_and_double_multiply_and_f64_to_f32_ties=True,double_inexact_underflow_and_single_overflow_flags_checked=True,reference='masked SSE binary32/binary64; no hardware exception or NaN-payload claim',details=rows)
    dst=p.O/'FP-selfcheck-v26.json';assert not dst.exists();dst.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='details'}),flush=True)
if __name__=='__main__':main()
