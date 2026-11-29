"""SDK32 separate caller TU, strict aliasing, LTO and trapping UBSan."""
from pathlib import Path
from tools.experiments import game_template_instance_150121c0_packet as target_packet
import hashlib,json,shutil,struct,subprocess,sys,tempfile
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_template_instance_150121c0_reference import *
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    target_packet.prepare()
    native=O/'native';native.mkdir(exist_ok=True);prior=target_packet.TOOLROOT/'tests/fixtures'
    for n in ['native_runtime.c','native_runtime.h']:shutil.copyfile(prior/("game_template_instance_150121c0_"+n),native/n)
    s=(O/'selected.c').read_text();a=s.index('void func_1510F800');z=s.index('/* Create the template')
    (native/'types.h').write_text(s[:a].replace('#include <string.h>','#include "native_runtime.h"'));target=native/'target.c';prefix='#include "types.h"\nvoid *template_copy(void *,const void *,unsigned);\n'
    body=s[a:].replace('memcpy(', 'template_copy(');target.write_text(prefix+body)
    caller=native/'caller.c';caller.write_text('#include <ultra64.h>\nextern void func_150121C0(s32);\nvoid call_target(s32 word){func_150121C0(word);}\n')
    vectors=native/'vectors.bin';rows=list(cases())
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',len(rows)))
        for c in rows:
            initial=fixture(c);expected,_,_=reference(initial,c)
            f.write(struct.pack('<9I',c.word,c.x,c.z,c.outcome,c.mutate,c.seed,c.rm,c.leaf,int(c.connected)))
            f.write(initialized(c));f.write(data(expected,OUTPUT,512));f.write(data(expected,MATRIX,64))
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n108-native-'));shutil.copyfile(vectors,runroot/'vectors.bin');assert sha(vectors)==sha(runroot/'vectors.bin')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    def run(label,p,opt='-O2',expected=0):
        exe=native/(label+'.exe');cmd=flags+[opt,str(p),str(caller),str(target_packet.TOOLROOT/'tests/fixtures'/('game_template_instance_150121c0_native_harness.c')),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(native/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert sha(exe)==sha(dst)
        q=subprocess.run([str(dst),str(runroot/'vectors.bin')],capture_output=True,text=True,timeout=30);(native/(label+'-run.txt')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        print(json.dumps(dict(label=label,exit=q.returncode)),flush=True);return dict(label=label,exit=q.returncode,command=cmd,sha256=sha(exe))
    profiles=[run(n,target,'-'+n)for n in ['O0','O2','O3']];controls=[]
    for label,old,new in [('resource','descriptor.resource = 33','descriptor.resource = 34'),('payload','payload = sourceWord','payload = sourceWord ^ 1'),('one-matrix','(u8)index) < 2','(u8)index) < 1')]:
        assert old in body;p=native/(label+'.c');p.write_text(prefix+body.replace(old,new));controls.append(run(label,p,expected=42))
    q=dict(cases_per_profile=len(rows),executions=len(rows)*3,SDK32=True,descriptor_extent=124,initialized_descriptor_bytes_compared=112,unwritten_bytes_not_asserted_portable=True,separate_caller_TU=True,strict_aliasing_LTO_trapping_UBSan=True,profiles=profiles,effective_controls=controls,source_SHA256=sha(O/'selected.c'),vectors_SHA256=sha(vectors),matching_credit=0)
    (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','effective_controls')}),flush=True);return q
if __name__=='__main__':main()
