"""Exact SDK32 source with isolated caller/provider TUs and copied-byte checks."""
from tools.experiments import game_record_preset_effect_150139ac_packet as target_packet
from pathlib import Path
import hashlib,json,math,shutil,subprocess,tempfile
from tools.tests import game_record_preset_effect_150139ac_reference as g
from tools.experiments.game_remaining_donor_candidates import function_span
O=g.O;R=g.R;N=O/'replay-native'
def host_bytes(m,p,n,fields):
 b=bytearray(m[p+i]for i in range(n))
 for off,size in fields:b[off:off+size]=b[off:off+size][::-1]
 return list(b)
def main():
 target_packet.prepare()
 N.mkdir(exist_ok=True);prior=target_packet.TOOLROOT/'tests/fixtures'
 for n in('native_runtime.h','native_runtime.c','map.s'):shutil.copyfile(prior/('game_record_preset_effect_150139ac_'+n),N/n)
 source_path=(R/target_packet.MANIFEST['source'])if target_packet.installed()else O/'qualified-source.c';s=source_path.read_text();lo,hi=function_span(s,'func_150139AC');body=s[lo:hi];declarations=s.split('/* Generated placeholder declarations. */')[0]
 header='#ifndef N122_TYPES\n#define N122_TYPES\n'+declarations+'\n#include "libc/string.h"\ns32 func_150139AC(DispatchRecord40490 *);\n#endif\n'
 (N/'types.h').write_text(header);prefix='#define memcpy traced_memcpy\n#include "types.h"\n';(N/'target.c').write_text(prefix+body+'\n')
 lo,hi=function_span(s,'func_15013000');(N/'caller.c').write_text('#include "types.h"\n'+s[lo:hi]+'\ns32 call_target(DispatchRecord40490 *p){return func_150139AC(p);}\n')
 rows=[];rf=[(i,2)for i in range(0,12,2)]+[(24,4)];tf=[(r*56+o,n)for r in range(6)for o,n in [(i,4)for i in(0,4,8,12,16,24,28,32,36,40,44)]+[(20,2),(22,2)]]
 pf=[(i,4)for i in(*range(0,36,4),*range(40,64,4),72,96,104,108)]+[(36,2),(38,2),(68,2)];of=[(14,2)]+[(40+i,n)for i,n in pf]
 for c in g.cases():
  if c.fault or c.alias or c.index>=6 or any(math.isnan(g.floating(v))for v in c.coefs):continue
  initial=g.fixture(c);model=g.Semantics(c);model.run();packet=model.observed[0][1];types=[];args=[]
  for t,a in model.calls:types.append({g.SET:1,g.QUERY:2,g.SOUND:3,g.FACTORY:4,g.COPY:5}[t]);args.append(list(a)+[0]*(12-len(a)))
  rows.append(dict(case=c.__dict__,record_in=host_bytes(initial,c.record,128,rf),record_out=host_bytes(model.m,c.record,128,rf),output_in=host_bytes(initial,c.output,192,of),output_out=host_bytes(model.m,c.output,192,of),table_in=host_bytes(initial,g.TABLE,336,tf),table_out=host_bytes(model.m,g.TABLE,336,tf),globals_in=[g.get(initial,p)for p in g.COEFS],globals_out=[g.get(model.m,p)for p in g.COEFS],packet=[packet[i]for i in g.FIELDS],calls=len(model.calls),types=types+[0]*(5-len(types)),args=args+[[0]*12]*(5-len(args))))
 def brace(v):return'{'+','.join(brace(i)if isinstance(i,(list,tuple))else str(i&0xffffffff)+'u'for i in v)+'}'
 out='typedef struct {u32 index,mutation,outcome,leaf,soundResult,calls,types[5],args[5][12];u8 recordIn[128],recordOut[128],outputIn[192],outputOut[192],tableIn[336],tableOut[336];u32 globalsIn[2],globalsOut[2];u8 packet[87];} TestCase;\nstatic const TestCase cases[]={\n'
 for row in rows:
  c=row['case'];out+=brace([c['index'],c['mutation'],c['outcome'],c['leaf'],c['sound_result'],row['calls'],row['types'],row['args'],row['record_in'],row['record_out'],row['output_in'],row['output_out'],row['table_in'],row['table_out'],row['globals_in'],row['globals_out'],row['packet']])+',\n'
 (N/'cases.h').write_text(out+'};\n');(O/'replay-native-cases.json').write_text(json.dumps(rows,indent=2)+'\n')
 flags=['gcc','-m32','-msse2','-mfpmath=sse','-fexcess-precision=standard','-ffp-contract=off','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I','conker/include/2.0L/PR','-I',str(N),'-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
 runroot=Path(tempfile.mkdtemp(prefix='cbfd-n122-native-'))
 def run(label,source,opt='-O2',expected=0):
  exe=N/(label+'.exe');args=flags+[opt,str(source),str(N/'caller.c'),str(target_packet.TOOLROOT/'tests/fixtures'/('game_record_preset_effect_150139ac_native_harness.c')),str(N/'native_runtime.c'),str(N/'map.s'),'-o',str(exe)]
  q=subprocess.run(args,cwd=R,capture_output=True,text=True);(N/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
  dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);q=subprocess.run([str(dst)],capture_output=True,text=True,timeout=30)
  (N/(label+'-run.txt')).write_text(q.stdout+q.stderr);print(json.dumps(dict(label=label,exit=q.returncode,output=q.stdout.strip())),flush=True);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
  return dict(label=label,command=args,exit=q.returncode)
 profiles=[run(opt,N/'target.c','-'+opt)for opt in('O0','O2','O3')];controls=[]
 for label,old,new in [('missing-flag','((u8 *)record)[0x16] |= 4;',';'),('wrong-mode','[0x15] & 3','[0x15] & 1'),('wrong-area','* 4.0f','* 2.0f'),('wrong-preset','&D_80095FA0[index]','&D_80095FA0[0]'),('wrong-size','sizeof(packet)','108'),('wrong-sound-id','packet.sound = func_1000FA64','packet.sound = 0; func_1000FA64'),('wrong-return','return 1;','return 0;')]:
  assert old in body,label;p=N/(label+'.c');p.write_text(prefix+body.replace(old,new)+'\n');controls.append(run(label,p,expected=42))
 changed=body.replace('    u32 index;','    u32 index; u8 cachedSound;').replace('    if (preset->spatial) {','    cachedSound = preset->sound;\n    if (preset->spatial) {').replace('if (preset->sound)','if (cachedSound)');p=N/'stale-sound.c';p.write_text(prefix+changed+'\n');controls.append(run('stale-sound',p,expected=42))
 q=dict(cases_per_wrapper_profile=len(rows),wrappers=['direct_typed_call','existing_C_dispatcher'],executions=6*len(rows),profiles=profiles,controls=controls,SDK32=True,separate_caller_target_provider_TUs=True,strict_aliasing_LTO_trapping_UBSan=True,binary32_SSE=True,all87_initialized_bytes_and_public_state_compared=True,all6_retail_presets_modes_and12_sound_arguments_checked=True,native_25_unwritten_bytes_excluded_guest_compares_all112=True,source_SHA256=hashlib.sha256(source_path.read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','controls')}),flush=True)
if __name__=='__main__':main()
