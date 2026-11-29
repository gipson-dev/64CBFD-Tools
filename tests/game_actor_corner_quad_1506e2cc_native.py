"""SDK32 flat-array C with separate caller, LTO and trapping UBSan."""
from pathlib import Path
from tools.experiments import game_actor_corner_quad_1506e2cc_packet as target_packet
import hashlib,json,shutil,struct,subprocess,sys,tempfile
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_actor_corner_quad_1506e2cc_reference import *
from tools.experiments.game_remaining_donor_candidates import function_span
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
REGIONS=tuple((a,812)for a in ACTORS)+tuple((p,64)for p in MATRICES)+((MARK,16),(SLOT,4),(PAGE,1))
def canonical(m):return bytes(m[p+i]for p,n in REGIONS for i in range(n))
def main():
    target_packet.prepare()
    assert json.loads((O/'guest.json').read_bytes())['executions']==3840
    native=O/'native';native.mkdir(exist_ok=True)
    if fp32._library is None:
        fp32.O=native/'fp-reference';fp32.O.mkdir(exist_ok=True);shutil.copyfile(target_packet.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_f32_sse.c'),fp32.O/'f32_sse.c')
    for suffix,name in [('runtime.c','native_runtime.c'),('runtime.h','native_runtime.h'),('harness.c','native_harness.c')]:
        src=target_packet.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)
        assert sha(src)==target_packet.MANIFEST['task_files'][src.relative_to(target_packet.TOOLROOT).as_posix()]
        shutil.copyfile(src,native/name if suffix.startswith('runtime')else O/name)
    rows=[c for c in cases()if not c.connected and c.pattern<8]
    vectors=native/'vectors.bin';rm=lambda n:(0,3,2,1)[n&3]
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',len(rows)))
        for c in rows:
            m=fixture(c);q=reference(m,c)
            f.write(struct.pack('<6I',c.gate,c.effects,c.pattern,c.fcsr,c.phase,c.seed));f.write(canonical(m));f.write(canonical({**m,**q['public']}));f.write(struct.pack('<I',len(q['calls'])))
            for(t,a),obs in zip(q['calls'],q['observations']):
                if t==MATRIX:page,actor,csr=obs;vals=(t,*a[:4],page,actor,rm(csr))
                else:quad,page,actor,csr=obs;vals=(t,*a[1:],*quad,page,actor,rm(csr))
                f.write(struct.pack('<27I',*(vals+(0,)*(27-len(vals)))))
            f.write(struct.pack('<I',rm(q['fcsr'])))
    src=(O/'selected-source.c').read_text();a,z=function_span(src,'func_1506E2CC');body=src[a:z]
    prefix='''#include <ultra64.h>
#include "structs.h"
extern struct127 *D_800D154C;
void func_150A7960(f32 *,f32,f32,f32,f32 *,f32 *,f32 *);
void func_151700D8(f32 *,f32,f32,s32,f32,s32,s32,s32,s32,s32);
''';proto='void func_1506E2CC(void);\n'
    bridge=(O/'game_A28B0-source.c').read_text();lo,hi=function_span(bridge,'func_1507B884')
    bridge_prefix='extern u8 D_800D1890,D_800C3E78;\nextern void (*D_80086150[])(s32);\nvoid func_1507B884(s32);\n'
    target=native/'target.c';target.write_text(prefix+proto+body+'\n'+bridge_prefix+bridge[lo:hi]+'\n')
    caller=native/'caller.c';caller.write_text('#include <ultra64.h>\n'+proto+'void call_target(void){func_1506E2CC();}\nvoid func_1507B884(s32);\nvoid call_bridge(s32 opcode){void (*callback)(s32)=func_1507B884;callback(opcode);}\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n105-native-'));shutil.copyfile(vectors,runroot/'vectors.bin');assert sha(vectors)==sha(runroot/'vectors.bin')
    def build(label,p,opt):
        exe=native/(label+'.exe');cmd=[*flags,opt,str(p),str(caller),str(O/'native_harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(native/(label+'-build.txt')).write_text(q.stdout+q.stderr);return q,exe,cmd
    def run(label,p,opt='-O2',expected=0):
        q,exe,cmd=build(label,p,opt);assert q.returncode==0,(label,q.stderr)
        copy=runroot/exe.name;shutil.copyfile(exe,copy);copy.chmod(0o700);assert sha(exe)==sha(copy)
        q=subprocess.run([str(copy),str(runroot/'vectors.bin')],capture_output=True,text=True);(native/(label+'-run.txt')).write_text(q.stdout+q.stderr)
        assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        print(json.dumps(dict(label=label,exit=q.returncode)),flush=True);return dict(label=label,exit=q.returncode,command=cmd,SHA256=sha(exe))
    profiles=[run(label,target,opt)for label,opt in(('O0','-O0'),('O2','-O2'),('O3','-O3'))]
    controls=[]
    for label,old,new in [('extent','extentX = 100.0f','extentX = 99.0f'),('cached-height','point[1] = values.transform.height','point[1] = D_800D154C->unk180'),('quad-order','point[0] = x','point[0] = z'),('scale','xz_scale * 0.5f','xz_scale * 0.25f'),('loop-bound','end = &quad[12]','end = &quad[9]')]:
        assert old in body;path=native/(label+'.c');path.write_text(prefix+proto+body.replace(old,new)+'\n'+bridge_prefix+bridge[lo:hi]+'\n');controls.append(run(label,path,expected=43 if label=='loop-bound'else 42))
    bad=native/'wrong-result.c';bad.write_text(prefix+proto+'s32 func_1506E2CC(void){return 0;}\n')
    q=subprocess.run([*flags,'-fsyntax-only',str(bad)],cwd=R,capture_output=True,text=True);(native/'wrong-result-build.txt').write_text(q.stdout+q.stderr);assert q.returncode!=0 and 'conflicting types'in q.stderr
    q=dict(cases_per_profile=len(rows),executions=len(rows)*3,profiles=profiles,public_bytes_compared_per_case=sum(n for _,n in REGIONS),
      SDK32=True,separate_caller_translation_unit=True,strict_aliasing_LTO_trapping_UBSan=True,actual_struct127_and_aligned_float_matrix_backing=True,
      true_flat12_float_quad=True,rounding_modes=4,private_pointers_valid_distinct_and_unexposed=True,canonical_public_pointer_and_endian_conversion=True,
      effective_controls=controls,typed_void_s32_bridge_cases_per_profile=256,specific_ABI_controls=['void_result_frontend_rejected'],original_particle_implementation_or_hardware_FP_acceptance_claimed=False,
      vectors_SHA256=sha(vectors),source_SHA256=sha(O/'selected-source.c'),owned_temp_root=str(runroot),matching_credit=0)
    (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','effective_controls')}),flush=True)
if __name__=='__main__':main()
