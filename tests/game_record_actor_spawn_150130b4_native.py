from tools.experiments import game_record_actor_spawn_150130b4_packet as target_packet
"""Exact SDK32 source, separate TUs, strict aliasing, LTO and trapping UBSan."""
from pathlib import Path
import hashlib,json,shutil,subprocess,tempfile
from tools.tests import game_record_actor_spawn_150130b4_reference as g
from tools.experiments.game_remaining_donor_candidates import function_span
O=g.O;R=g.R;N=O/'replay-native'

def host_bytes(m,p,n,fields):
    b=bytearray(m[p+i]for i in range(n))
    for off,size in fields:b[off:off+size]=b[off:off+size][::-1]
    return list(b)

def main():
    installed = target_packet.prepare()
    source = R / target_packet.MANIFEST['source'] if installed else O / 'qualified-source.c'
    replay_source(source, O, installed)


def replay_source(source_path, output, installed):
    """Run the same ABI and mutation checks on a specified source revision."""
    previous = g.fixture
    try:
        with tempfile.TemporaryDirectory(prefix='cbfd-spawn-') as tmp:
            return _replay(source_path, output, installed, Path(tmp))
    finally:
        g.fixture = previous


def _replay(source_path, O, installed, runroot):
    N = O / 'replay-native'
    N.mkdir(exist_ok=True);prior=target_packet.TOOLROOT/'tests/fixtures'
    for n in('native_runtime.h','native_runtime.c','map.s'):shutil.copyfile(prior/('game_record_actor_spawn_150130b4_'+n),N/n)
    s=source_path.read_text();lo,hi=function_span(s,'func_150130B4');body=s[lo:hi];declarations=s.split('/* Generated placeholder declarations. */')[0]
    header='#ifndef N123_TYPES\n#define N123_TYPES\n'+declarations+'\n#include "libc/string.h"\ns32 func_150130B4(DispatchRecord40490 *);\nvoid *traced_memcpy(void *,const void *,size_t);\n#endif\n'
    (N/'types.h').write_text(header);prefix='#include "types.h"\n#define memcpy traced_memcpy\n';(N/'target.c').write_text(prefix+body+'\n')
    lo,hi=function_span(s,'func_15013000');(N/'caller.c').write_text('#include "types.h"\n'+s[lo:hi]+'\ns32 call_target(DispatchRecord40490 *p){return func_150130B4(p);}\n')
    aliases=''
    for name in('D_80096580','D_80082E98','D_8009658C','D_800965A0','D_800965B0','D_800965D4','D_800965D8','D_800965DC','D_800965E0','D_80096630','D_80096634','D_80096638','D_8009663C'):aliases+='.globl '+name+'\n.set '+name+',0x'+name[2:]+'\n'
    (N/'bindings.s').write_text(aliases+'.section .note.GNU-stack,"",@progbits\n')
    base_fixture=g.fixture
    def fixture(c):
        memory=base_fixture(c)
        if c.seed&1:g.put(memory,0x8009663c,g.get(memory,0x8009663c)|0x80000000)
        return memory
    g.fixture=fixture
    rf=[(i,2)for i in range(0,10,2)]+[(i,4)for i in(12,16,24,28,32)];tf=[(i,4)for i in range(0,1280,4)];ff=[(i,2)for i in(16,18,20)]
    of=[(0x110+i,4)for i in(*range(0,36,4),72)]+[(0x154,4)]+[(0x170+i,4)for i in range(0,24,4)];rows=[]
    for c in g.cases():
        if c.alias:continue
        initial=g.fixture(c);model=g.Contract(c);model.run();types=[];args=[];masks=[];descriptor=[0]*76;source=[0]*92;extra=[0]*24;size=0;extra_size=0
        for t,a in model.calls:
            types.append({g.ROTATE:1,g.TRANSFORM:2,g.SET:3,g.QUERY:4,g.FIND:5,g.FACTORY:6,g.COPY:7}[t]);args.append([v if isinstance(v,int)else 0 for v in a]+[0]*(10-len(a)));masks.append([int(isinstance(v,int))for v in a]+[0]*(10-len(a)))
            if t==g.FACTORY:size=a[1]
        for kind,blob in model.observed:
            if kind=='descriptor':descriptor=list(blob)
            elif kind=='source':source=list(blob[:92])
            else:extra_size=len(blob);extra=list(blob)+[0]*(24-len(blob))
        rows.append(dict(mutation=c.mutation,outcome=c.outcome,found=c.found,calls=len(types),factoryCalled=int(size!=0),size=size,extraSize=extra_size,countOut=g.get(model.m,g.COUNT),types=types+[0]*(7-len(types)),args=args+[[0]*10]*(7-len(args)),mask=masks+[[0]*10]*(7-len(masks)),recordIn=host_bytes(initial,g.RECORD,128,rf),recordOut=host_bytes(model.m,g.RECORD,128,rf),outputIn=host_bytes(initial,g.OUTPUT,608,of),outputOut=host_bytes(model.m,g.OUTPUT,608,of),followIn=host_bytes(initial,g.FOLLOW,224,ff),tableIn=host_bytes(initial,g.TABLE,1280,tf),idsIn=list(g.data(initial,g.IDS,8)),descriptor=descriptor,source=source,extra=extra))
    def brace(v):return'{'+','.join(brace(i)if isinstance(i,(list,tuple))else str(i&0xffffffff)+'u'for i in v)+'}'
    names=list(rows[0]);out='typedef struct {u32 mutation,outcome,found,calls,factoryCalled,size,extraSize,countOut,types[7],args[7][10],mask[7][10];u8 recordIn[128],recordOut[128],outputIn[608],outputOut[608],followIn[224],tableIn[1280],idsIn[8],descriptor[76],source[92],extra[24];} TestCase;\nstatic const TestCase cases[]={\n'
    for row in rows:out+=brace([row[n]for n in names])+',\n'
    (N/'cases.h').write_text(out+'};\n');(O/'replay-native-cases.json').write_text(json.dumps(dict(cases=len(rows),excludes='output aliases and undefined stack bytes'),indent=2)+'\n')
    flags=['gcc','-m32','-msse2','-mfpmath=sse','-fexcess-precision=standard','-ffp-contract=off','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I','conker/include/2.0L/PR','-I',str(N),'-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    def run(label,source,opt='-O2',expected=0):
        exe=N/(label+'.exe');args=flags+[opt,str(source),str(N/'caller.c'),str(target_packet.TOOLROOT/'tests/fixtures'/('game_record_actor_spawn_150130b4_native_harness.c')),str(N/'native_runtime.c'),str(N/'map.s'),str(N/'bindings.s'),'-o',str(exe)]
        q=subprocess.run(args,cwd=R,capture_output=True,text=True);(N/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);q=subprocess.run([str(dst)],capture_output=True,text=True,timeout=30)
        (N/(label+'-run.txt')).write_text(q.stdout+q.stderr);print(json.dumps(dict(label=label,exit=q.returncode,output=q.stdout.strip())),flush=True);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        return dict(label=label,command=args,exit=q.returncode)
    profiles=[run(opt,N/'target.c','-'+opt)for opt in('O0','O2','O3')];controls=[]
    for label,old,new in [('missing-flag','((u8 *)record)[0x16] |= 4;',';'),('wrong-size','&packet, 0x60','&packet, 0x5C'),('wrong-follow-index','kind - 13','kind - 12'),('wrong-case19-mask','~2','~0'),('wrong-color-shift','>> 16','>> 8'),('wrong-return','return 1;','return 0;'),('wrong-absolute','fabsf(D_8009663C)','D_8009663C')]:
        assert old in body,label;p=N/(label+'.c');p.write_text(prefix+body.replace(old,new)+'\n');controls.append(run(label,p,expected=42))
    q=dict(cases_per_wrapper_profile=len(rows),wrappers=['direct_typed_call','existing_C_dispatcher'],executions=6*len(rows),profiles=profiles,controls=controls,SDK32=True,separate_caller_target_provider_TUs=True,strict_aliasing_LTO_trapping_UBSan=True,binary32_SSE=True,all45_initialized_source_and74_descriptor_bytes_compared=True,all256_selectors_and_unsigned_table_parameter_addition=True,native_unwritten_and_4_20_28_source_overread_bytes_excluded_guest_checks_complete=True,source_SHA256=hashlib.sha256(source_path.read_bytes()).hexdigest(),source_installed=installed,matching_credit=0)
    (O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','controls')}),flush=True)
if __name__=='__main__':main()
