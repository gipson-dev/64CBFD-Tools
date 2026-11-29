"""Test-only masked IEEE/SSE primitives; not R4300 exception emulation.

Structural proof separately parameterizes each FP operation and its environment.
These primitives provide concrete binary32 results under all four rounding modes
for algorithm/alias tests; no hardware NaN/denormal/trap acceptance is claimed.
"""
from pathlib import Path
from tools.experiments import game_actor_texture_rotation_15062e24_packet as target_packet
from functools import lru_cache
import ctypes,hashlib,json,struct,subprocess
O=target_packet.OUT
bits=lambda x:struct.unpack('>I',struct.pack('>f',x))[0]
floating=lambda x:struct.unpack('>f',struct.pack('>I',x))[0]
_library=None
def prepare():
    global _library
    if _library is not None:return
    target_packet.prepare()
    fixture=target_packet.TOOLROOT/'tests/fixtures'/'game_actor_texture_rotation_15062e24_fp32_sse.c'
    assert fixture.read_bytes()==(O/'f32_sse.c').read_bytes()
    where=O/'native64';where.mkdir(exist_ok=True);library=where/'fp32.so'
    args=['gcc','-shared','-fPIC','-O2','-msse2','-mfpmath=sse','-frounding-math','-fno-fast-math','-ffp-contract=off',str(O/'f32_sse.c'),'-o',str(library)]
    q=subprocess.run(args,capture_output=True,text=True);(where/'compile.txt').write_text(q.stdout+q.stderr)
    assert q.returncode==0,q.stderr
    _library=ctypes.CDLL(str(library));_library.f32_operation.argtypes=[ctypes.c_uint32]*4;_library.f32_operation.restype=ctypes.c_uint64
    (where/'backend.json').write_text(json.dumps(dict(source_sha256=hashlib.sha256((O/'f32_sse.c').read_bytes()).hexdigest(),library_sha256=hashlib.sha256(library.read_bytes()).hexdigest(),command=args,masked_SSE_reference_only=True,R4300_hardware_emulation=False),indent=2)+'\n')
@lru_cache(maxsize=65536)
def operation(a,b,fn,rm=0):
    prepare();result=_library.f32_operation(a,b,fn,rm)
    return result&0xffffffff,result>>32
def update_fcsr(fcsr,sse_flags,condition=None):
    # IEEE sticky status mapped into MIPS-layout fields for correspondence
    # tests only. Denormal-operand status has no corresponding IEEE exception.
    flags=(0x40 if sse_flags&1 else 0)|(0x20 if sse_flags&4 else 0)|(0x10 if sse_flags&8 else 0)|(8 if sse_flags&16 else 0)|(4 if sse_flags&32 else 0)
    value=(fcsr&~0x3f000)|flags|(flags<<10)
    if condition is not None:value=(value&~0x800000)|(0x800000 if condition else 0)
    return value
def main():
    target_packet.prepare()
    rows=[]
    checks=[
        (bits(1.),0x33800000,0,[0x3f800000,0x3f800000,0x3f800001,0x3f800000]),
        (bits(-1.),0x33800000,1,[0xbf800000,0xbf800000,0xbf800000,0xbf800001]),
        (bits(4.),0,4,[bits(2.)]*4),
        (bits(2.),0,4,[0x3fb504f3,0x3fb504f3,0x3fb504f4,0x3fb504f3]),
        (0x80000000,bits(1.),2,[0x80000000]*4),
        (0x80000000,bits(-1.),2,[0]*4),
        (bits(1.),bits(1.),1,[0,0,0,0x80000000]),
        (1,bits(.5),2,[0,0,1,0]),
        (0x80000001,bits(.5),2,[0x80000000,0x80000000,0x80000000,0x80000001]),
        (0x7f7fffff,bits(2.),2,[0x7f800000,0x7f7fffff,0x7f800000,0x7f7fffff]),
    ]
    checks += [
        (16777217,0,32,[0x4b800000,0x4b800000,0x4b800001,0x4b800000]),
        (0xfeffffff,0,32,[0xcb800000,0xcb800000,0xcb800000,0xcb800001]),
        (0x7fffffff,0,32,[0x4f000000,0x4effffff,0x4f000000,0x4effffff]),
        (0x80000000,0,32,[0xcf000000]*4),
        (0,0,32,[0]*4),(1,0,32,[0x3f800000]*4),
        (0xffffffff,0,32,[0xbf800000]*4),
        (bits(1.5),0,13,[1]*4),(bits(-1.5),0,13,[0xffffffff]*4),
    ]
    for a,b,fn,wanted in checks:
        observed=[operation(a,b,fn,rm)[0]for rm in range(4)]
        assert observed==wanted,(hex(a),hex(b),fn,list(map(hex,observed)),list(map(hex,wanted)))
        rows.append(dict(a=hex(a),b=hex(b),operation=fn,results=list(map(hex,observed))))
    q=dict(known_bit_checks=len(rows)*4,rounding_modes=4,mips_to_SSE_rounding_codes=[0,3,2,1],signed_zero_tie_sqrt_subnormal_overflow_checks=True,concrete_backend='native SSE binary32',hardware_R4300_validation_claimed=False,details=rows,matching_credit=0)
    (O/'fp32-selfcheck.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='details'}),flush=True)
if __name__=='__main__':main()
