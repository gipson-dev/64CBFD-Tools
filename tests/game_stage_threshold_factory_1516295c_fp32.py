"""Private masked SSE operations; no R4300 hardware exception claim."""
import ctypes,json,struct,subprocess
from functools import lru_cache
bits=lambda value:struct.unpack('>I',struct.pack('>f',value))[0]
floating=lambda value:struct.unpack('>f',struct.pack('>I',value))[0]
_library=None
def prepare(context=None):
    global _library
    if _library is not None:return
    if context is None:
        from tools.experiments import game_stage_threshold_factory_1516295c_match as p
    else:
        p=context
    source=p.R/'tools/tests/fixtures/game_actor_texture_rotation_15062e24_fp32_sse.c'
    text=source.read_text();needle='    case 2: result = _mm_mul_ss(x, y); break;';assert text.count(needle)==1
    text=text.replace(needle,needle+'\n    case 3: result = _mm_div_ss(x, y); break;')
    f=p.O/'fp32-sse.c';f.write_bytes(text.encode());library=p.O/'fp32-backend.so'
    args=['gcc','-shared','-fPIC','-O2','-msse2','-mfpmath=sse','-frounding-math','-fno-fast-math','-ffp-contract=off',str(f),'-o',str(library)]
    q=subprocess.run(args,capture_output=True,text=True);assert q.returncode==0,q.stderr
    _library=ctypes.CDLL(str(library));_library.f32_operation.argtypes=[ctypes.c_uint32]*4;_library.f32_operation.restype=ctypes.c_uint64
    (p.O/'fp32-backend.json').write_bytes((json.dumps(dict(parent_fixture=source.relative_to(p.R).as_posix(),parent_sha256=p.sha(source),source_sha256=p.sha(f),library_sha256=p.sha(library),command=args,private_added_operation='masked SSE div.ss',R4300_hardware_exception_emulation=False),indent=2)+'\n').encode())
@lru_cache(maxsize=65536)
def operation(a,b,fn,rm=0):
    prepare();result=_library.f32_operation(a&0xffffffff,b&0xffffffff,fn,rm);return result&0xffffffff,result>>32
def main():
    from tools.experiments import game_stage_threshold_factory_1516295c_match as p
    checks=0
    for a,b,fn,want in [(bits(3.),bits(2.),0,bits(5.)),(bits(3.),bits(2.),1,bits(1.)),(bits(1.),bits(2.),3,bits(.5)),(bits(-1.),bits(2.),3,bits(-.5)),(bits(1.),bits(2.),60,1),(bits(2.),bits(2.),60,0)]:
        for rm in range(4):assert operation(a,b,fn,rm)==(want,0);checks+=1
    assert operation(bits(1.),0,3)==(0x7f800000,4);checks+=1
    r=dict(known_checks=checks,rounding_modes=4,masked_SSE_only=True,R4300_hardware_exception_emulation=False,matching_credit=0)
    (p.O/'fp32-selfcheck.json').write_bytes((json.dumps(r,indent=2)+'\n').encode());print(json.dumps(r),flush=True)
if __name__=='__main__':main()
