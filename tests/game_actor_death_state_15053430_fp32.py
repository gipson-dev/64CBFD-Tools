"""Masked SSE primitive for private tests, not R4300 exception emulation."""
from tools.experiments import game_actor_death_state_15053430_match as p
import ctypes,json,struct,subprocess
from functools import lru_cache
bits=lambda value:struct.unpack('>I',struct.pack('>f',value))[0]
floating=lambda value:struct.unpack('>f',struct.pack('>I',value))[0]
_library=None
def prepare():
 global _library
 if _library is not None:return
 source=p.R/'tools/tests/fixtures/game_actor_texture_rotation_15062e24_fp32_sse.c';f=p.O/'fp32-sse.c';f.write_bytes(source.read_bytes());library=p.O/'fp32-backend.so';args=['gcc','-shared','-fPIC','-O2','-msse2','-mfpmath=sse','-frounding-math','-fno-fast-math','-ffp-contract=off',str(f),'-o',str(library)];q=subprocess.run(args,capture_output=True,text=True);assert q.returncode==0,q.stderr;_library=ctypes.CDLL(str(library));_library.f32_operation.argtypes=[ctypes.c_uint32]*4;_library.f32_operation.restype=ctypes.c_uint64
 (p.O/'fp32-backend.json').write_text(json.dumps(dict(parent_fixture=source.relative_to(p.R).as_posix(),parent_sha256=p.sha(source),source_sha256=p.sha(f),library_sha256=p.sha(library),command=args,masked_SSE_only=True,R4300_hardware_exception_emulation=False),indent=2)+'\n')
@lru_cache(maxsize=65536)
def operation(a,b,fn,rm=0):
 prepare();result=_library.f32_operation(a&0xffffffff,b&0xffffffff,fn,rm);return result&0xffffffff,result>>32
def main():
 checks=0
 for a,want in ((bits(7.9),7),(bits(-7.9),0xfffffff9),(0,0),(0x80000000,0),(0x4effffff,0x7fffff80),(0xcf000000,0x80000000)):
  for rm in range(4):assert operation(a,0,13,rm)[0]==want;checks+=1
 for a in (0x4f000000,0x7f800000,0x7fc12345):assert operation(a,0,13)[0]==0x80000000 and operation(a,0,13)[1]&1;checks+=1
 report=dict(known_truncation_checks=checks,rounding_modes=4,masked_SSE_only=True,R4300_hardware_exception_emulation=False,matching_credit=0);(p.O/'fp32-selfcheck.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
