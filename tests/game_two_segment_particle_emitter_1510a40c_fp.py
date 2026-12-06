"""Task-local masked binary32 backend, including ordered equality."""
from pathlib import Path
from functools import lru_cache
import ctypes,hashlib,json,shutil,struct,subprocess,tempfile,sys
from tools.experiments import game_two_segment_particle_emitter_1510a40c_match as p
from tools.tests.game_actor_corner_quad_1506e2cc_fp32 import update_fcsr
bits=lambda x:struct.unpack('>I',struct.pack('>f',x))[0]
floating=lambda x:struct.unpack('>f',struct.pack('>I',x))[0]
_library=None
def prepare():
    global _library
    if _library is not None:return
    where=p.O/'fp-backend';src=p.TOOLROOT/'tests/fixtures/game_actor_corner_quad_1506e2cc_f32_sse.c';text=src.read_text();text=text.replace('case 4:', 'case 5: result = _mm_castsi128_ps(_mm_cvtsi32_si128((int)(a & 0x7fffffffu))); break;\n    case 6: result = x; break;\n    case 4:');text=text.replace('case 4:', 'case 3: result = _mm_div_ss(x, y); break;\n    case 4:');text=text.replace('case 60: result = _mm_cmplt_ss(x, y); break;','case 60: result = _mm_cmplt_ss(x, y); break;\n    case 50: result = _mm_cmpeq_ss(x, y); break;').replace('if (operation == 60)','if (operation == 60 || operation == 50)');assert text!=src.read_text();source=where/'f32_sse.c';library=where/'fp32.so';cmd=['gcc','-shared','-fPIC','-O2','-msse2','-mfpmath=sse','-frounding-math','-fno-fast-math','-ffp-contract=off',str(source),'-o',str(library)]
    existed=where.exists()
    if existed:
        prior=json.loads((where/'backend.json').read_bytes());assert source.read_text()==text and p.sha(library)==prior['library_sha256']and p.sha(src)==prior['inherited_fixture_sha256']and prior['command']==cmd
    else:
        where.mkdir();source.write_text(text);q=subprocess.run(cmd,capture_output=True,text=True);(where/'build.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    root=Path(tempfile.mkdtemp(prefix='cbfd-n261-fp-'));dst=root/'fp32.so';shutil.copyfile(library,dst);assert p.sha(dst)==p.sha(library);_library=ctypes.CDLL(str(dst));_library.f32_operation.argtypes=[ctypes.c_uint32]*4;_library.f32_operation.restype=ctypes.c_uint64
    if not existed:(where/'backend.json').write_text(json.dumps(dict(command=cmd,source_sha256=p.sha(source),inherited_fixture_sha256=p.sha(src),library_sha256=p.sha(library),owned_temp_root=str(root),masked_SSE_reference_only=True,R4300_hardware_exception_or_NaN_payload_emulation=False),indent=2)+'\n')
@lru_cache(maxsize=65536)
def operation(a,b,fn,rm=0):
    prepare();v=_library.f32_operation(a,b,fn,rm);return v&0xffffffff,v>>32
def calc(fn,a,b,csr):
    value,flags=operation(a,b,fn,csr&3)
    if fn in(5,6,7):return value,csr
    return value,update_fcsr(csr,flags,bool(value)if fn in(50,60)else None)
def main():
    checks=[(bits(.5),bits(.5),50,[1]*4),(bits(.5),bits(.499999),50,[0]*4),(bits(.5),0x7fc12345,50,[0]*4),(bits(1.5),0,13,[1]*4),(bits(-1.5),0,13,[0xffffffff]*4),(bits(-4194304.),0,13,[0xffc00000]*4),(bits(1.),0x33800000,1,[0x3f7fffff,0x3f7fffff,0x3f7fffff,0x3f7fffff]),(1,bits(.5),2,[0,0,1,0])]
    checks += [(bits(1.),bits(3.),3,[0x3eaaaaab,0x3eaaaaaa,0x3eaaaaab,0x3eaaaaaa]),(bits(-1.),bits(3.),3,[0xbeaaaaab,0xbeaaaaaa,0xbeaaaaaa,0xbeaaaaab]),(bits(1.),0,3,[0x7f800000]*4),(0,0,7,[0x80000000]*4)]
    checks += [(bits(4.),0,4,[bits(2.)]*4),(bits(2.),0,4,[0x3fb504f3,0x3fb504f3,0x3fb504f4,0x3fb504f3]),(bits(-3.),0,5,[bits(3.)]*4),(0x80000000,0,5,[0]*4),(0xffffffff,0,32,[bits(-1.)]*4),(32767,0,32,[bits(32767.)]*4),(0xffff8000,0,32,[bits(-32768.)]*4),(bits(1.),bits(1.),0,[bits(2.)]*4)]
    for a,b,fn,want in checks:
        got=[operation(a,b,fn,rm)[0]for rm in range(4)];assert got==want,(hex(a),fn,got,want)
    row=dict(known_bit_checks=len(checks)*4,rounding_modes=4,equality_and_unordered_and_truncation_checks=True,masked_SSE_only=True,hardware_R4300_acceptance_claimed=False);(p.O/'fp-selfcheck.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
