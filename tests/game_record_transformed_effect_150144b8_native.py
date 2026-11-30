"""Exact target and dispatcher in SDK32 TUs, strict aliasing, LTO and UBSan."""
from tools.experiments import game_record_transformed_effect_150144b8_packet as target_packet
from pathlib import Path
import hashlib,json,math,shutil,subprocess,tempfile
from tools.tests import game_record_transformed_effect_150144b8_reference as g
from tools.experiments.game_remaining_donor_candidates import function_span
O=g.O;R=g.R;N=O/'replay-native'
def host_bytes(m,p,n,fields):
    b=bytearray(m[p+i]for i in range(n))
    for off,size in fields:b[off:off+size]=b[off:off+size][::-1]
    return list(b)
def main():
    target_packet.prepare()
    N.mkdir(exist_ok=True);prior=target_packet.TOOLROOT/'tests/fixtures'
    for n in('native_runtime.h','native_runtime.c','map.s'):shutil.copyfile(prior/('game_record_transformed_effect_150144b8_'+n),N/n)
    source_path=(R/target_packet.MANIFEST['source'])if target_packet.installed()else O/'qualified-source.c';s=source_path.read_text();lo,hi=function_span(s,'func_150144B8');body=s[lo:hi];declarations=s.split('/* Generated placeholder declarations. */')[0]
    header='#ifndef N117_TYPES\n#define N117_TYPES\n'+declarations+'\n#include "libc/string.h"\ns32 func_150144B8(DispatchRecord40490 *);\n#endif\n'
    (N/'types.h').write_text(header);prefix='#define memcpy traced_memcpy\n#include "types.h"\n';(N/'target.c').write_text(prefix+body+'\n')
    lo,hi=function_span(s,'func_15013000');(N/'caller.c').write_text('#include "types.h"\n'+s[lo:hi]+'\ns32 call_target(DispatchRecord40490 *p){return func_150144B8(p);}\n')
    words=[0,4,8,12,*range(20,56,4)];rf=[(6,2),(8,2),(12,4),(16,4),(24,4),(28,4)];of=[(14,2),(56,2),(58,2)]+[(40+i,4)for i in words];globals_=(g.MODE,g.PRE,g.POST);rows=[]
    for c in g.cases():
        if c.alias or c.fault:continue
        initial=g.fixture(c);model=g.Semantics(c);model.run();packet=model.observed[0]if model.observed else bytes(56)
        if model.observed and any(math.isnan(g.floating(int.from_bytes(packet[i:i+4],'big')))for i in range(20,56,4)):continue
        matrixargs=next((a[1:3]for t,a in model.calls if t==g.MATRIX),(0,0));atanargs=next((a for t,a in model.calls if t==g.ATAN),(0,0));point= g.STACK+c.phase-192+56
        rows.append(dict(case=c.__dict__,record_in=host_bytes(initial,c.record,128,rf),record_out=host_bytes(model.m,c.record,128,rf),output_in=host_bytes(initial,c.output,128,of),output_out=host_bytes(model.m,c.output,128,of),globals_in=[g.get(initial,p)for p in globals_],globals_out=[g.get(model.m,p)for p in globals_],packet=list(packet),calls=len(model.calls),matrix=g.matrix_values(c),matrix_args=matrixargs,point=[g.get(model.m,point+4*i)for i in range(3)],atan_args=atanargs))
    def brace(v):return'{'+','.join(brace(i)if isinstance(i,(list,tuple))else str(i)+'u'for i in v)+'}'
    out='typedef struct {u32 random,mutation,outcome,calls,yaw,pitch,atan;u8 recordIn[128],recordOut[128],outputIn[128],outputOut[128];u32 globalsIn[3],globalsOut[3];u8 packet[56];u32 matrix[16],matrixArgs[2],point[3],atanArgs[2];} TestCase;\nstatic const TestCase cases[]={\n'
    for row in rows:
        c=row['case'];out+=brace([c['random'],c['mutation'],c['outcome'],row['calls'],c['yaw'],c['pitch'],c['atan'],row['record_in'],row['record_out'],row['output_in'],row['output_out'],row['globals_in'],row['globals_out'],row['packet'],row['matrix'],row['matrix_args'],row['point'],row['atan_args']])+',\n'
    (N/'cases.h').write_text(out+'};\n');(O/'replay-native-cases.json').write_text(json.dumps(rows,indent=2)+'\n')
    flags=['gcc','-m32','-msse2','-mfpmath=sse','-fexcess-precision=standard','-ffp-contract=off','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I','conker/include/2.0L/PR','-I',str(N),'-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n117-native-'))
    def run(label,source,opt='-O2',expected=0):
        exe=N/(label+'.exe');args=flags+[opt,str(source),str(N/'caller.c'),str(target_packet.TOOLROOT/'tests/fixtures'/('game_record_transformed_effect_150144b8_native_harness.c')),str(N/'native_runtime.c'),str(N/'map.s'),'-o',str(exe)]
        q=subprocess.run(args,cwd=R,capture_output=True,text=True);(N/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert hashlib.sha256(dst.read_bytes()).digest()==hashlib.sha256(exe.read_bytes()).digest()
        q=subprocess.run([str(dst)],capture_output=True,text=True,timeout=30);(N/(label+'-run.txt')).write_text(q.stdout+q.stderr);print(json.dumps(dict(label=label,exit=q.returncode,output=q.stdout.strip())),flush=True);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        return dict(label=label,command=args,exit=q.returncode)
    profiles=[run(opt,N/'target.c','-'+opt)for opt in('O0','O2','O3')];controls=[]
    for label,old,new in [('missing-flag','((u8 *)record)[0x16] |= 4;',';'),('unsigned-mode','D_80082FA0 >= 2','(u32)D_80082FA0 >= 2'),('signed-remainder','(u32)func_150ADA20() % (packet.extraRange + 1)','func_150ADA20() % (s32)(packet.extraRange + 1)'),('wrong-size','(struct37 *)sizeof(packet)','(struct37 *)52'),('wrong-return','return 1;','return 0;')]:
        assert old in body;p=N/(label+'.c');p.write_text(prefix+body.replace(old,new)+'\n');controls.append(run(label,p,expected=42))
    changed=body.replace('    ((u8 *)record)[0x16] |= 4;','    f32 cachedPost = D_8009668C;\n    ((u8 *)record)[0x16] |= 4;').replace('(1.0f / 256.0f) * D_8009668C','(1.0f / 256.0f) * cachedPost');p=N/'stale-post.c';p.write_text(prefix+changed+'\n');controls.append(run('stale-post',p,expected=42))
    q=dict(cases_per_wrapper_profile=len(rows),wrappers=['direct_typed_call','existing_C_dispatcher'],executions=6*len(rows),profiles=profiles,controls=controls,SDK32=True,separate_caller_target_and_provider_TUs=True,strict_aliasing_LTO_trapping_UBSan=True,binary32_SSE_rounding=True,all56_payload_bytes_128_record_bytes_128_output_bytes_and3_globals_compared=True,helper_order_all_arguments_and_private_matrix_point_values_checked=True,guest_only_literal_address_aliases_and_faults=True,native_NaN_payload_matching_claimed=False,source_SHA256=hashlib.sha256(source_path.read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','controls')}),flush=True)
if __name__=='__main__':main()
