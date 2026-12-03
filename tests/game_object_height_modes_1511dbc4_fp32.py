"""Masked SSE test adapter; literal instruction identity is proved separately."""
import ctypes, json, struct
from functools import lru_cache
from tools.experiments import game_object_height_modes_1511dbc4_match as p
_lib=None
bits=lambda x:struct.unpack('>I',struct.pack('>f',x))[0]
floating=lambda x:struct.unpack('>f',struct.pack('>I',x&0xffffffff))[0]

def prepare():
 global _lib
 if _lib is not None:return
 source=p.R/'tools/tests/fixtures/game_actor_texture_rotation_15062e24_fp32_sse.c'
 text='#define f32_operation prior_f32_operation\n'+source.read_text()+r'''
#undef f32_operation
uint64_t f32_operation(uint32_t a,uint32_t b,uint32_t fn,uint32_t rm){
 if(fn!=50&&fn!=62)return prior_f32_operation(a,b,fn,rm);
 static const unsigned map[]={0,3,2,1};unsigned saved=_mm_getcsr();
 __m128 x=_mm_castsi128_ps(_mm_cvtsi32_si128((int)a));
 __m128 y=_mm_castsi128_ps(_mm_cvtsi32_si128((int)b));
 _mm_setcsr(0x1f80u|(map[rm&3]<<13));
 __m128 z=fn==50?_mm_cmpeq_ss(x,y):_mm_cmple_ss(x,y);
 uint32_t v=_mm_cvtsi128_si32(_mm_castps_si128(z))!=0;
 unsigned flags=_mm_getcsr()&63;_mm_setcsr(saved);
 return (uint64_t)v|((uint64_t)flags<<32);
}
'''
 f=p.O/'fp32-backend.c';so=p.O/'fp32-backend.so';f.write_bytes(text.encode())
 args=['gcc','-shared','-fPIC','-O2','-msse2','-mfpmath=sse','-frounding-math','-fno-fast-math','-ffp-contract=off',str(f),'-o',str(so)]
 q=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);assert q.returncode==0,q.stderr[-2000:]
 _lib=ctypes.CDLL(str(so));_lib.f32_operation.argtypes=[ctypes.c_uint32]*4;_lib.f32_operation.restype=ctypes.c_uint64
 row=dict(parent_fixture=source.relative_to(p.R).as_posix(),parent_sha256=p.sha(source),adapter_sha256=p.sha(f),command=args,library_sha256=p.sha(so),masked_SSE_only=True,R4300_hardware_trap_cause_denormal_acceptance=False)
 (p.O/'fp32-backend.json').write_bytes((json.dumps(row,indent=2)+'\n').encode())

@lru_cache(maxsize=65536)
def operation(a,b,fn,rm=0):
 prepare();v=_lib.f32_operation(a&0xffffffff,b&0xffffffff,fn,rm);return v&0xffffffff,v>>32

class Env:
 def __init__(self,rm=0):self.rm=rm;self.flags=0;self.log=[]
 def op(self,a,b,fn):
  result,flags=operation(a,b,fn,self.rm);self.flags|=flags;self.log.append((fn,a,b,result,self.rm,flags));return result
 def after(self,c):
  if c.mutation:self.rm=(c.rm+1)%4;self.flags=(1,0,32,33)[c.mode]

def main():
 checks=[(bits(1.),0x33800000,0,[0x3f800000,0x3f800000,0x3f800001,0x3f800000]),
         (0x7fffffff,0,32,[0x4f000000,0x4effffff,0x4f000000,0x4effffff]),
         (0x80000000,0,32,[0xcf000000]*4),(0x80000000,0,50,[1]*4),
         (bits(90),bits(90),62,[1]*4),(0x7fc12345,0,62,[0]*4),
         (1,bits(.5),2,[0,0,1,0])]
 for a,b,fn,wanted in checks:assert [operation(a,b,fn,rm)[0] for rm in range(4)]==wanted,(a,b,fn)
 assert operation(0x7fc12345,0,50)[1]==0 and operation(0x7f812345,0,50)[1]&1
 assert operation(0x7fc12345,0,62)[1]&1
 q=dict(known_bit_checks=28,NaN_status_checks=3,rounding_modes=4,masked_SSE_only=True,R4300_hardware_acceptance=False,matching_credit=0)
 (p.O/'fp32-selfcheck.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)

if __name__=='__main__':main()
