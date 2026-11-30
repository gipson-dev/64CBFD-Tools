"""SDK32 separate-TU target/caller/provider with LTO and trapping UBSan."""
from tools.experiments import game_record_strip_span_150156f4_packet as target_packet
from pathlib import Path
import hashlib,json,math,shutil,subprocess,tempfile
from tools.tests import game_record_strip_span_150156f4_reference as g
from tools.experiments.game_remaining_donor_candidates import function_span
O=g.O;R=g.R;N=O/'replay-native'
def host_bytes(m,p,n):
 b=bytearray(m[p+i]for i in range(n))
 for off,size in [(i,2)for i in(0,2,4,8)]+[(12,4),(16,4),(24,4)]:b[off:off+size]=b[off:off+size][::-1]
 return list(b)
def main():
 target_packet.prepare()
 N.mkdir(exist_ok=True);prior=target_packet.TOOLROOT/'tests/fixtures'
 for n in('native_runtime.h','native_runtime.c','map.s'):shutil.copyfile(prior/('game_record_strip_span_150156f4_'+n),N/n)
 source_path=(R/target_packet.MANIFEST['source'])if target_packet.installed()else O/'qualified-source.c';s=source_path.read_text();lo,hi=function_span(s,'func_150156F4');body=s[lo:hi];declarations=s.split('/* Generated placeholder declarations. */')[0]
 header='#ifndef N120_TYPES\n#define N120_TYPES\n'+declarations+'\n#include "libc/string.h"\ns32 func_150156F4(DispatchRecord40490 *);\n#endif\n'
 (N/'types.h').write_text(header);prefix='#include "types.h"\n';(N/'target.c').write_text(prefix+body+'\n')
 lo,hi=function_span(s,'func_15013000');(N/'caller.c').write_text(prefix+s[lo:hi]+'\ns32 call_target(DispatchRecord40490 *p){return func_150156F4(p);}\n')
 rows=[]
 for c in g.cases():
  if c.fault or any(math.isnan(g.floating(v))for v in c.endpoint):continue
  initial=g.fixture(c);model=g.Semantics(c);model.run();packet=next((b for n,b in model.observed if n=='packet'),bytes(36));matrix=next((b for n,b in model.observed if n=='matrix'),bytes(64))
  fields=[0,*range(4,33)];rows.append(dict(case=c.__dict__,record_in=host_bytes(initial,c.record,128),record_out=host_bytes(model.m,c.record,128),mode_out=g.get(model.m,g.MODE),packet=[packet[i]for i in fields],matrix=[int.from_bytes(matrix[i:i+4],'big')for i in range(0,64,4)],calls=len(model.calls)))
 def brace(v):return'{'+','.join(brace(i)if isinstance(i,(list,tuple))else str(i&0xffffffff)+'u'for i in v)+'}'
 out='typedef struct {u32 mode,mutation,result,calls,angles[2],endpoint[3],modeOut;u8 recordIn[128],recordOut[128],packet[30];u32 matrix[16];} TestCase;\nstatic const TestCase cases[]={\n'
 for row in rows:
  c=row['case'];out+=brace([c['mode'],c['mutation'],c['result'],row['calls'],c['angles'],c['endpoint'],row['mode_out'],row['record_in'],row['record_out'],row['packet'],row['matrix']])+',\n'
 (N/'cases.h').write_text(out+'};\n');(O/'replay-native-cases.json').write_text(json.dumps(rows,indent=2)+'\n')
 flags=['gcc','-m32','-msse2','-mfpmath=sse','-fexcess-precision=standard','-ffp-contract=off','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I','conker/include/2.0L/PR','-I',str(N),'-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
 runroot=Path(tempfile.mkdtemp(prefix='cbfd-n120-native-'))
 def run(label,source,opt='-O2',expected=0):
  exe=N/(label+'.exe');args=flags+[opt,str(source),str(N/'caller.c'),str(target_packet.TOOLROOT/'tests/fixtures'/('game_record_strip_span_150156f4_native_harness.c')),str(N/'native_runtime.c'),str(N/'map.s'),'-o',str(exe)]
  q=subprocess.run(args,cwd=R,capture_output=True,text=True);(N/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
  dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700)
  q=subprocess.run([str(dst)],capture_output=True,text=True,timeout=30);(N/(label+'-run.txt')).write_text(q.stdout+q.stderr);print(json.dumps(dict(label=label,exit=q.returncode,output=q.stdout.strip())),flush=True);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
  return dict(label=label,command=args,exit=q.returncode)
 profiles=[run(opt,N/'target.c','-'+opt)for opt in('O0','O2','O3')];controls=[]
 for label,old,new in [('signed-gate','*(u32 *)((u8 *)record + 0x18) <','*(s32 *)((u8 *)record + 0x18) <'),('wrong-threshold','0x18) < 6','0x18) < 7'),('tie-select','points[0].unk4 < points[1].unk4','points[0].unk4 <= points[1].unk4'),('reverse-lower','points[1].unk4 < points[0].unk4','points[0].unk4 < points[1].unk4'),('unsigned-coordinate','*(s16 *)((u8 *)record + 0)','*(u16 *)((u8 *)record + 0)'),('wrong-height','fabsf(points[1].unk4 - points[0].unk4)','(points[1].unk4 - points[0].unk4)'),('wrong-flags','packet.flags = 0;','packet.flags = 4;'),('wrong-return','return 1;','return 0;')]:
  assert old in body,(label,body);p=N/(label+'.c');p.write_text(prefix+body.replace(old,new)+'\n');controls.append(run(label,p,expected=42))
 q=dict(cases_per_wrapper_profile=len(rows),wrappers=['direct_typed_call','existing_C_dispatcher'],executions=6*len(rows),profiles=profiles,controls=controls,SDK32=True,separate_caller_target_provider_TUs=True,strict_aliasing_LTO_trapping_UBSan=True,binary32_SSE=True,all30_initialized_payload_bytes_and_record_state_compared=True,six_uninitialized_padding_bytes_guest_only=True,native_NaN_payload_matching_claimed=False,source_SHA256=hashlib.sha256(source_path.read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','controls')}),flush=True)
if __name__=='__main__':main()
