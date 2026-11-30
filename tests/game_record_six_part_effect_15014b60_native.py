"""Exact target and dispatcher in SDK32 TUs, strict aliasing, LTO and UBSan."""
from tools.experiments import game_record_six_part_effect_15014b60_packet as target_packet
from pathlib import Path
import hashlib,json,math,shutil,subprocess,tempfile
from tools.tests import game_record_six_part_effect_15014b60_reference as g
from tools.experiments.game_remaining_donor_candidates import function_span
O=g.O;R=g.R;N=O/'replay-native'
def host_bytes(m,p,n,fields):
 b=bytearray(m[p+i]for i in range(n))
 for off,size in fields:b[off:off+size]=b[off:off+size][::-1]
 return list(b)
def main():
 target_packet.prepare()
 N.mkdir(exist_ok=True);prior=target_packet.TOOLROOT/'tests/fixtures'
 for n in('native_runtime.h','native_runtime.c','map.s'):shutil.copyfile(prior/('game_record_six_part_effect_15014b60_'+n),N/n)
 source_path=(R/target_packet.MANIFEST['source'])if target_packet.installed()else O/'qualified-source.c';s=source_path.read_text();lo,hi=function_span(s,'func_15014B60');body=s[lo:hi];declarations=s.split('/* Generated placeholder declarations. */')[0]
 header='#ifndef N119_TYPES\n#define N119_TYPES\n'+declarations+'\n#include "libc/string.h"\ns32 func_15014B60(DispatchRecord40490 *);\n#endif\n'
 (N/'types.h').write_text(header);prefix='#define memcpy traced_memcpy\n#include "types.h"\n';(N/'target.c').write_text(prefix+body+'\n')
 lo,hi=function_span(s,'func_15013000');(N/'caller.c').write_text('#include "types.h"\n'+s[lo:hi]+'\ns32 call_target(DispatchRecord40490 *p){return func_15014B60(p);}\n')
 rf=[(i,2)for i in range(0,6,2)]+[(24,4),(28,4)];of=[(14,2)]+[(40+i,4)for i in range(0,68,4)];globals_=(g.MODE,*g.COEFS);rows=[]
 for c in g.cases():
  if c.alias or c.fault or any(math.isnan(g.floating(v))for v in c.coefs):continue
  initial=g.fixture(c);model=g.Semantics(c);model.run();packet=model.observed[0]if model.observed else bytes(72)
  if model.observed and any(math.isnan(g.floating(int.from_bytes(packet[i:i+4],'big')))for i in (*range(0,36,4),60)):continue
  child_args=[a for t,a in model.calls if t==g.CHILD];deleted=[a[0]for t,a in model.calls if t==g.DELETE]
  rows.append(dict(case=c.__dict__,record_in=host_bytes(initial,c.record,128,rf),record_out=host_bytes(model.m,c.record,128,rf),output_in=host_bytes(initial,c.output,128,of),output_out=host_bytes(model.m,c.output,128,of),globals_in=[g.get(initial,p)for p in globals_],globals_out=[g.get(model.m,p)for p in globals_],palette_in=[initial[g.PALETTE+i]for i in range(18)],palette_out=[model.m[g.PALETTE+i]for i in range(18)],packet=list(packet[:69]),calls=len(model.calls),headers=[list(h[:5])for h,p in model.children],positions=[list(p)for h,p in model.children],colors=[list(a[3:6])for a in child_args],deletes=len(deleted),delete_args=deleted+[0]*(6-len(deleted))))
 def brace(v):return'{'+','.join(brace(i)if isinstance(i,(list,tuple))else str(i)+'u'for i in v)+'}'
 out='typedef struct {u32 mutation,outcome,mask,calls,counts[3],randoms[3];u8 recordIn[128],recordOut[128],outputIn[128],outputOut[128];u32 globalsIn[8],globalsOut[8];u8 paletteIn[18],paletteOut[18],packet[69],headers[6][5];u32 positions[6][3],colors[6][3],deletes,deleteArgs[6];} TestCase;\nstatic const TestCase cases[]={\n'
 for row in rows:
  c=row['case'];out+=brace([c['mutation'],c['outcome'],c['mask'],row['calls'],c['counts'],c['randoms'],row['record_in'],row['record_out'],row['output_in'],row['output_out'],row['globals_in'],row['globals_out'],row['palette_in'],row['palette_out'],row['packet'],row['headers'],row['positions'],row['colors'],row['deletes'],row['delete_args']])+',\n'
 (N/'cases.h').write_text(out+'};\n');(O/'replay-native-cases.json').write_text(json.dumps(rows,indent=2)+'\n')
 flags=['gcc','-m32','-msse2','-mfpmath=sse','-fexcess-precision=standard','-ffp-contract=off','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I','conker/include/2.0L/PR','-I',str(N),'-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
 runroot=Path(tempfile.mkdtemp(prefix='cbfd-n119-native-'))
 def run(label,source,opt='-O2',expected=0):
  exe=N/(label+'.exe');args=flags+[opt,str(source),str(N/'caller.c'),str(target_packet.TOOLROOT/'tests/fixtures'/('game_record_six_part_effect_15014b60_native_harness.c')),str(N/'native_runtime.c'),str(N/'map.s'),'-o',str(exe)]
  q=subprocess.run(args,cwd=R,capture_output=True,text=True);(N/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
  dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert hashlib.sha256(dst.read_bytes()).digest()==hashlib.sha256(exe.read_bytes()).digest()
  q=subprocess.run([str(dst)],capture_output=True,text=True,timeout=30);(N/(label+'-run.txt')).write_text(q.stdout+q.stderr);print(json.dumps(dict(label=label,exit=q.returncode,output=q.stdout.strip())),flush=True);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
  return dict(label=label,command=args,exit=q.returncode)
 profiles=[run(opt,N/'target.c','-'+opt)for opt in('O0','O2','O3')];controls=[]
 for label,old,new in [('missing-flag','((u8 *)record)[0x16] |= 4;',';'),('wrong-mask','& 0xFFFF','& 0x7FFF'),('unsigned-coordinate','*(s16 *)((u8 *)record + 0)','*(u16 *)((u8 *)record + 0)'),('five-children','index < 6','index < 5'),('missing-cleanup','func_1516972C((struct102 *)packet.children[index]);',';'),('wrong-size','(struct37 *)sizeof(packet)','(struct37 *)68'),('wrong-return','return 1;','return 0;')]:
  assert old in body;p=N/(label+'.c');p.write_text(prefix+body.replace(old,new)+'\n');controls.append(run(label,p,expected=42))
 changed=body.replace('    for (index = 0; index < 6; index++) {','    { s32 cachedMode = D_800BE9F0;\n    for (index = 0; index < 6; index++) {',1).replace('D_800BE9F0 == 0x40','cachedMode == 0x40').replace('    /* The legacy factory','    }\n    /* The legacy factory');p=N/'stale-mode.c';p.write_text(prefix+changed+'\n');controls.append(run('stale-mode',p,expected=42))
 q=dict(cases_per_wrapper_profile=len(rows),wrappers=['direct_typed_call','existing_C_dispatcher'],executions=6*len(rows),profiles=profiles,controls=controls,SDK32=True,separate_caller_target_and_provider_TUs=True,strict_aliasing_LTO_trapping_UBSan=True,binary32_SSE_rounding=True,all69_initialized_payload_bytes_and_all_other_public_state_compared=True,native_uninitialized_payload_tail3_and_initial_descriptor_padding_excluded=True,descriptor_pad5_verified_after_provider_initializes_it=True,all64_child_null_masks=True,helper_order_all_arguments_checked=True,guest_only_literal_address_aliases_and_faults=True,native_NaN_payload_matching_claimed=False,source_SHA256=hashlib.sha256(source_path.read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','controls')}),flush=True)
if __name__=='__main__':main()
