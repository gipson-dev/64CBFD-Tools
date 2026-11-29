"""Exact semantic body in a separate SDK32 TU with strict aliasing/LTO/UBSan."""
from pathlib import Path
from tools.experiments import game_vertex_color_collector_15012c84_packet as target_packet
import hashlib,json,shutil,subprocess,sys,tempfile
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_remaining_donor_candidates import function_span
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    target_packet.prepare()
    native=O/'native';native.mkdir(exist_ok=True);prior=target_packet.TOOLROOT/'tests/fixtures'
    for n in ['native_runtime.c','native_runtime.h']:shutil.copyfile(prior/("game_vertex_color_collector_15012c84_"+n),native/n)
    s=(O/'selected.c').read_text();a,z=function_span(s,'func_15012C84');body=s[a:z];types='#include <ultra64.h>\ntypedef struct {u8 red,green,blue;} EnvironmentColorBytes;\n'
    (native/'types.h').write_text(types);target=native/'target.c';prefix='#include "types.h"\nextern EnvironmentColorBytes *D_800BE510[];\nextern u16 D_800BE528;\n';target.write_text(prefix+body+'\n')
    caller=native/'caller.c';caller.write_text('#include "types.h"\nextern void func_15012C84(const Vtx *,u32);\nvoid call_target(const Vtx *v,u32 n){func_15012C84(v,n);}\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n109-native-'))
    def run(label,p,opt='-O2',expected=0):
        exe=native/(label+'.exe');cmd=flags+[opt,str(p),str(caller),str(target_packet.TOOLROOT/'tests/fixtures'/('game_vertex_color_collector_15012c84_native_harness.c')),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(native/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert sha(dst)==sha(exe)
        q=subprocess.run([str(dst)],capture_output=True,text=True,timeout=30);(native/(label+'-run.txt')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        if expected==0:assert '387 SDK32'in q.stdout
        print(json.dumps(dict(label=label,exit=q.returncode)),flush=True);return dict(label=label,command=cmd,exit=q.returncode,sha256=sha(exe))
    profiles=[run(n,target,'-'+n)for n in ['O0','O2','O3']];controls=[]
    for label,old,new in [('red-field','v.cn[0]','v.cn[1]'),('vertex-index','vertices[index]','vertices[index + 1]'),('cursor-step','D_800BE528++','D_800BE528 += 2')]:
        assert old in body;p=native/(label+'.c');p.write_text(prefix+body.replace(old,new)+'\n');controls.append(run(label,p,expected=42))
    q=dict(cases_per_profile=387,executions=1161,SDK32=True,vertex_size=16,RGB_offsets=[12,13,14],color_size=3,counter_width=16,large_counts=[65535,65536,65539],separate_caller_TU=True,strict_aliasing_LTO_trapping_UBSan=True,guest_pointer_and_counter_aliases_not_claimed_portable_native=True,profiles=profiles,effective_controls=controls,source_SHA256=sha(O/'selected.c'),matching_credit=0)
    (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in ['profiles','effective_controls']}),flush=True);return q
if __name__=='__main__':main()
