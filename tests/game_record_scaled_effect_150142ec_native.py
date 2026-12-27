"""Exact private C and existing dispatcher in SDK32 TUs, LTO and trapping UBSan."""
from tools.experiments import game_record_scaled_effect_150142ec_packet as target_packet
from pathlib import Path
import hashlib,json,math,shutil,subprocess,tempfile
from tools.tests import game_record_scaled_effect_150142ec_reference as g
from tools.experiments.game_remaining_donor_candidates import function_span
O=g.O;R=g.R;N=O/'replay-native'

def host_bytes(m,p,n,fields):
    b=bytearray(m[p+i]for i in range(n))
    for off,size in fields:b[off:off+size]=b[off:off+size][::-1]
    return list(b)

def main():
    target_packet.prepare()
    source_path=(R/target_packet.MANIFEST['source'])if target_packet.installed()else O/'qualified-source.c'
    replay(source_path, target_packet.installed())

def replay(source_path, installed):
    N.mkdir(exist_ok=True);prior=target_packet.TOOLROOT/'tests/fixtures'
    for n in('native_runtime.h','native_runtime.c','map.s'):shutil.copyfile(prior/('game_record_scaled_effect_150142ec_'+n),N/n)
    s=source_path.read_text();lo,hi=function_span(s,'func_150142EC');body=s[lo:hi]
    declarations=s.split('/* Generated placeholder declarations. */')[0]
    header='#ifndef N116_TYPES\n#define N116_TYPES\n'+declarations+'\n#include "libc/string.h"\ns32 func_150142EC(DispatchRecord40490 *);\n#endif\n'
    (N/'types.h').write_text(header)
    prefix='#define memcpy traced_memcpy\n#include "types.h"\n'
    (N/'target.c').write_text(prefix+body+'\n')
    lo,hi=function_span(s,'func_15013000')
    (N/'caller.c').write_text('#include "types.h"\n'+s[lo:hi]+'\ns32 call_target(DispatchRecord40490 *p){return func_150142EC(p);}\n')
    rows=[];rf=[(6,2),(8,2),(10,2),(0x1c,4),(0x20,4)];of=[(14,2)]+[(i,4)for i in range(40,64,4)]
    globals_=(g.MODE,g.CONTEXT,g.SELECTION,g.SCALE,g.POST)
    for c in g.cases():
        if c.alias or c.fault:continue
        initial=g.fixture(c);model=g.Semantics(c);model.run()
        packet=model.observed[0]if model.observed else bytes(24)
        if model.observed and any(math.isnan(g.floating(int.from_bytes(packet[i:i+4],'big')))for i in range(4,24,4)):continue
        rows.append(dict(case=c.__dict__,record_in=host_bytes(initial,c.record,128,rf),record_out=host_bytes(model.m,c.record,128,rf),output_in=host_bytes(initial,c.output,128,of),output_out=host_bytes(model.m,c.output,128,of),globals_in=[g.get(initial,p)for p in globals_],globals_out=[g.get(model.m,p)for p in globals_],packet=list(packet),calls=len(model.calls)))
    assert rows
    def brace(v):return'{'+','.join(brace(i)if isinstance(i,(list,tuple))else str(i)+'u'for i in v)+'}'
    out='typedef struct {u32 factor,mutation,outcome,calls;u8 recordIn[128],recordOut[128],outputIn[128],outputOut[128];u32 globalsIn[5],globalsOut[5];u8 packet[24];} TestCase;\nstatic const TestCase cases[]={\n'
    for row in rows:
        c=row['case'];out+=brace([c['factor'],c['mutation'],c['outcome'],row['calls'],row['record_in'],row['record_out'],row['output_in'],row['output_out'],row['globals_in'],row['globals_out'],row['packet']])+',\n'
    (N/'cases.h').write_text(out+'};\nstatic const u8 context_masks[]='+brace([r['case']['mask']for r in rows])+';\n');(O/'replay-native-cases.json').write_text(json.dumps(rows,indent=2)+'\n')
    flags=['gcc','-m32','-msse2','-mfpmath=sse','-fexcess-precision=standard','-ffp-contract=off','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(N),'-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    flags+=['-I','conker/include/2.0L/PR']
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n116-native-'))
    def run(label,source,opt='-O2',expected=0):
        exe=N/(label+'.exe');args=flags+[opt,str(source),str(N/'caller.c'),str(target_packet.TOOLROOT/'tests/fixtures'/('game_record_scaled_effect_150142ec_native_harness.c')),str(N/'native_runtime.c'),str(N/'map.s'),'-o',str(exe)]
        q=subprocess.run(args,cwd=R,capture_output=True,text=True);(N/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert hashlib.sha256(dst.read_bytes()).digest()==hashlib.sha256(exe.read_bytes()).digest()
        q=subprocess.run([str(dst)],capture_output=True,text=True,timeout=30);(N/(label+'-run.txt')).write_text(q.stdout+q.stderr)
        print(json.dumps(dict(label=label,exit=q.returncode,output=q.stdout.strip())),flush=True);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        return dict(label=label,command=args,exit=q.returncode)
    profiles=[run(opt,N/'target.c','-'+opt)for opt in('O0','O2','O3')]
    controls=[]
    for label,old,new in [('missing-flag','((u8 *)record)[0x16] |= 4;',';'),('unsigned-mode','D_80082FA0 >= 2','(u32)D_80082FA0 >= 2'),('wrong-half','packed & 0xFFFF','packed & 0x7FFF'),('wrong-size','(struct37 *)sizeof(packet)','(struct37 *)20'),('wrong-return','return 1;','return 0;')]:
        assert old in body;p=N/(label+'.c');p.write_text(prefix+body.replace(old,new)+'\n');controls.append(run(label,p,expected=42))
    old='    ((u8 *)record)[0x16] |= 4;';changed=body.replace(old,'    f32 cachedPost = D_80096684;\n'+old).replace('factor * D_80096684','factor * cachedPost')
    p=N/'stale-post.c';p.write_text(prefix+changed+'\n');controls.append(run('stale-post',p,expected=42))
    q=dict(cases_per_wrapper_profile=len(rows),wrappers=['direct_typed_call','existing_C_dispatcher'],executions=6*len(rows),profiles=profiles,controls=controls,SDK32=True,separate_caller_target_and_provider_TUs=True,strict_aliasing_LTO_trapping_UBSan=True,binary32_SSE_rounding=True,all24_packet_bytes_128_record_bytes_128_output_bytes_and5_globals_compared=True,helper_order_and_all_arguments_checked=True,full_original_helpers_executed_separately_in_guest=True,guest_only_literal_address_aliases_and_faults=True,native_NaN_payload_matching_claimed=False,source_SHA256=hashlib.sha256(source_path.read_bytes()).hexdigest(),source_installed=installed,matching_credit=0)
    (O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','controls')}),flush=True)
if __name__=='__main__':main()
