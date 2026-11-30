from tools.experiments import game_actor_quad_vertices_150ae36c_packet as target_packet
"""Exact semantic source under the SDK32 ABI, with typed mutable helper providers."""
from pathlib import Path
from dataclasses import replace
import hashlib,json,math,shutil,subprocess,tempfile
from tools.tests import game_actor_quad_vertices_150ae36c_guest as g
R=g.R;O=g.O;N=O/'replay-native';BANKS=((g.ACTOR,512),(g.BUFFER,320),(g.ALT,320),(g.CONTEXT,128),(g.ALTCONTEXT,128));AXES=tuple(g.TABLEX+4*i for i in range(8))
def host(m,base,n):
    b=bytearray(m[base+i]for i in range(n));word=[];half=[]
    if base==g.ACTOR:
        word=[0x2c,0x30,0x34,0x38,0x3c,0x40,0x48,0x100,0x104,0x108,0x10c,0x160];half=[0xc0+16*i+j for i in range(4)for j in range(0,12,2)]
    elif base in(g.BUFFER,g.ALT):half=[16*i+j for i in range(n//16)for j in range(0,12,2)]
    else:word=[4*i for i in g.FIELDS]
    for i in word:b[i:i+4]=b[i:i+4][::-1]
    for i in half:b[i:i+2]=b[i:i+2][::-1]
    return list(b)
def main():
    target_packet.prepare()
    N.mkdir(exist_ok=True);prior=target_packet.TOOLROOT/'tests/fixtures'
    for n in('native_runtime.c','native_runtime.h','map.s'):
        text=(prior/('game_actor_quad_vertices_150ae36c_'+n)).read_text()
        if n.startswith('native_runtime'):text=text.replace('memcpy','native_copy')
        (N/n).write_text(text)
    source_path=R/target_packet.MANIFEST['source']if target_packet.installed()else O/'qualified-source.c';source=source_path.read_text();a=source.index('Vtx *func_150AE36C(');body=source[a:source.rfind('}')+1];prefix=source[source.index('/* Partial view'):a]
    (N/'types.h').write_text('#ifndef N125_TYPES\n#define N125_TYPES\n#include <ultra64.h>\n'+prefix+'\nVtx *func_150AE36C(u8 *,s16);\ntypedef Vtx *(*QuadCallback150AE36C)(u8 *,s16);\nextern QuadCallback150AE36C D_80089E1C[39];\n#endif\n');(N/'target.c').write_text('#include "types.h"\n'+body+'\n')
    (N/'caller.c').write_text('#include "types.h"\nVtx *call_target(u8 *a,s16 view){return func_150AE36C(a,view);}\nVtx *call_registered(u8 *a,s32 view){return D_80089E1C[a[0x73]](a,(s16)view);}\n')
    (N/'bindings.s').write_text('.globl D_800DD1D8\n.set D_800DD1D8,0x800dd1d8\n.globl D_800DD1E8\n.set D_800DD1E8,0x800dd1e8\n.section .note.GNU-stack,"",@progbits\n')
    rows=[];seen=set()
    for original in g.cases()+[g.Case(redirect=1,mutation=7),g.Case(view=3,redirect=1,mutation=7)]:
        c=replace(original,phase=0)
        if c.rm or c.connected or c.private or c.alias or c.view not in(0,1,2,3):continue
        memory=g.fixture(c);memory[g.ACTOR+0x73]=21
        for p in AXES:
            for j,b in enumerate((g.bits(.125)).to_bytes(4,'big')):memory.setdefault(p+j,b)
        model=g.Semantics(memory,c).run()
        if any(g.q.trunc(v[1])[1]&0x10000 for v in model.ops if v[0]==13):continue
        floats=[c.width,c.height,c.axisX,c.axisZ,*c.outputs,*[v for op,a,b,csr in model.ops for v in(a,b)]]
        if any(v&0x7f800000==0x7f800000 for v in floats):continue
        calls=model.calls;targets=[t for t,args in calls];argc=[len(args)for t,args in calls];argv=[list(args)+[0]*(9-len(args))for t,args in calls]
        while len(targets)<5:targets.append(0);argc.append(0);argv.append([0]*9)
        row=[c.view,c.fresh,c.success,c.mutation,c.redirect,c.pattern,len(calls),model.value,targets,argc,argv,list(c.outputs),list(g.matrix_values(c)),[g.read(memory,p)for p in AXES],[g.read(model.m,p)for p in AXES]]
        row +=[host(memory,p,n)for p,n in BANKS]+[host(model.m,p,n)for p,n in BANKS]
        key=json.dumps(row)
        if key not in seen:seen.add(key);rows.append(row)
    def brace(v):return'{'+','.join(brace(x)if isinstance(x,(tuple,list))else str(x&0xffffffff)+'u'for x in v)+'}'
    decl='typedef struct {u32 view,fresh,success,mutation,redirect,pattern,calls,result,targets[5],argc[5],argv[5][9],outputs[3],matrix[16],axesIn[8],axesOut[8];u8 actorIn[512],bufferIn[320],altIn[320],contextIn[128],altContextIn[128],actorOut[512],bufferOut[320],altOut[320],contextOut[128],altContextOut[128];} TestCase;\nstatic const TestCase cases[]={\n'
    (N/'cases.h').write_text(decl+',\n'.join(brace(row)for row in rows)+'\n};\n')
    flags=['gcc','-m32','-msse2','-mfpmath=sse','-fexcess-precision=standard','-ffp-contract=off','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I','conker/include/2.0L/PR','-I',str(N),'-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error'];runroot=Path(tempfile.mkdtemp(prefix='cbfd-n125-native-'))
    def run(label,path,opt='-O2',expected=0):
        exe=N/(label+'.exe');args=flags+[opt,str(path),str(N/'caller.c'),str(target_packet.TOOLROOT/'tests/fixtures'/('game_actor_quad_vertices_150ae36c_native_harness.c')),str(N/'native_runtime.c'),str(N/'map.s'),str(N/'bindings.s'),'-o',str(exe)];q=subprocess.run(args,cwd=R,capture_output=True,text=True);(N/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);q=subprocess.run([str(dst)],capture_output=True,text=True,timeout=30);(N/(label+'-run.txt')).write_text(q.stdout+q.stderr);print(json.dumps(dict(label=label,exit=q.returncode,output=q.stdout.strip())),flush=True);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr);return dict(label=label,command=args,exit=q.returncode)
    profiles=[run(opt,N/'target.c','-'+opt)for opt in('O0','O2','O3')];controls=[]
    variants=[('wrong-buffer-size',body.replace('view, 0x40, &cursor','view, 0x20, &cursor')),('wrong-copy-page',body.replace('view * 4) + 0x40','view * 4) + 0x30')),('wrong-context-scale',body.replace('->scaleXZ','->scaleY')),('missed-fourth-flag',body.replace('cursor[3].v.flag = 0;','cursor[3].v.flag = 1;')),('wrong-upper-Y-sign',body.replace('*(f32 *)(actor + 0x30) + y','*(f32 *)(actor + 0x30) - y')),('return-current-buffer',body.replace('return first;','return cursor;')),('wrong-first-X-destination',body.replace('cursor[0].v.ob[0] = cursor[3].v.ob[0]','cursor[0].v.ob[2] = cursor[3].v.ob[0]'))]
    for label,changed in variants:
        assert body!=changed,label;p=N/(label+'.c');p.write_text('#include "types.h"\n'+changed+'\n');controls.append(run(label,p,expected=42))
    q=dict(cases_per_wrapper_profile=len(rows),wrappers=2,executions=6*len(rows),profiles=profiles,effective_source_controls=len(controls),source_controls=controls,SDK32=True,separate_target_caller_provider_TUs=True,all_public_actor_buffer_context_and_axes_bytes_compared=True,only_defined_finite_C_inputs_used=True,legitimate_escaped_cursor_redirection=True,strict_aliasing_LTO_trapping_UBSan=True,binary32_SSE=True,guest_private_home_and_overlap_claimed_natively=False,source_SHA256=hashlib.sha256(source_path.read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','source_controls')}),flush=True)
if __name__=='__main__':main()
