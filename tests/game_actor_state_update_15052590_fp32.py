"""Masked SSE binary32 test backend; not R4300 hardware exception emulation."""
from tools.experiments import game_actor_state_update_15052590_match as p
import ctypes,hashlib,json,struct,subprocess
from functools import lru_cache
bits=lambda value:struct.unpack('>I',struct.pack('>f',value))[0]
floating=lambda value:struct.unpack('>f',struct.pack('>I',value))[0]
_library=None
def prepare():
 global _library
 if _library is not None:return
 source=p.R/'tools/tests/fixtures/game_actor_texture_rotation_15062e24_fp32_sse.c';text=source.read_text();needle='    case 60: result = _mm_cmplt_ss(x, y); break;';assert text.count(needle)==1
 text=text.replace(needle,'    case 50: result = _mm_cmpeq_ss(x, y); break;\n'+needle).replace('if (operation == 60)','if (operation == 50 || operation == 60)')
 f=p.O/'fp32-sse.c';f.write_text(text);library=p.O/'fp32-backend.so';args=['gcc','-shared','-fPIC','-O2','-msse2','-mfpmath=sse','-frounding-math','-fno-fast-math','-ffp-contract=off',str(f),'-o',str(library)]
 q=subprocess.run(args,capture_output=True,text=True);assert q.returncode==0,q.stderr;_library=ctypes.CDLL(str(library));_library.f32_operation.argtypes=[ctypes.c_uint32]*4;_library.f32_operation.restype=ctypes.c_uint64
 (p.O/'fp32-backend.json').write_text(json.dumps(dict(parent_fixture=source.relative_to(p.R).as_posix(),parent_sha256=p.sha(source),source_sha256=p.sha(f),library_sha256=p.sha(library),command=args,masked_SSE_only=True,R4300_hardware_exception_emulation=False),indent=2)+'\n')
@lru_cache(maxsize=65536)
def operation(a,b,fn,rm=0):
 prepare();result=_library.f32_operation(a,b,fn,rm);return result&0xffffffff,result>>32
def main():
 checks=0
 for a,b,fn,expected in ((bits(1.),0x33800000,0,(0x3f800000,0x3f800000,0x3f800001,0x3f800000)),(1,bits(.5),2,(0,0,1,0)),(0,0,1,(0,0,0,0x80000000)),(0x7fff,0,32,(bits(32767.),)*4),(0,0x80000000,50,(1,)*4),(0,0x7fc12345,50,(0,)*4)):
  assert tuple(operation(a,b,fn,rm)[0] for rm in range(4))==expected;checks+=4
 assert operation(0,0x7fc12345,50)[1]&1==0 and operation(0,0x7f812345,50)[1]&1
 q=dict(known_result_checks=checks,quiet_and_signaling_NaN_comparison_checks=2,rounding_modes=4,masked_SSE_only=True,R4300_hardware_exception_emulation=False,matching_credit=0);(p.O/'fp32-selfcheck.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
