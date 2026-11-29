"""Exact semantic body, SDK32, independent caller TU, helper ABI and mutations."""
from pathlib import Path
from tools.experiments import game_direction_sample_grid_150124a0_packet as target_packet
import hashlib,json,shutil,struct,subprocess,sys,tempfile
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests import game_direction_sample_grid_150124a0_reference as g
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 target_packet.prepare()
 n=O/'native';n.mkdir(exist_ok=True);prior=target_packet.TOOLROOT/'tests/fixtures'
 for f in ['native_runtime.c','native_runtime.h']:shutil.copyfile(prior/("game_direction_sample_grid_150124a0_"+f),n/f)
 types='#include <ultra64.h>\n#include "structs.h"\n'+(O/'declarations.c').read_text()+'\nextern u8 D_800DCC10[];\nextern f32 D_80096570;\ns32 func_150ADA20(void);\nf32 func_151423D8(u8);\nstruct260 *func_151491F4(s16,s8,s8,u8,u8,s32,u8,s32);\nvoid *memcpy(void *,const void *,unsigned);\n'
 (n/'types.h').write_text(types)
 s=(O/'qualified-source.c').read_text();a,z=function_span(s,'func_150124A0');body=s[a:z];prefix='#include "types.h"\n';target=n/'target.c';target.write_text(prefix+body+'\n')
 caller=n/'caller.c';caller.write_text('extern void func_150124A0(void);\nvoid call_target(void){func_150124A0();}\n')
 rows=[]
 cases=[g.Case(seed,outcome,status,mutation)for seed in range(4)for outcome in (0,1)for status in range(4)for mutation in (0,1)]
 cases +=[g.Case(seed=rm,mutation=1,rm=rm)for rm in (1,2,3)]
 for c in cases:
  m=g.fixture(c);_,calls,out=g.reference(m,c);rays=[args[:6]for t,args in calls if t==g.RAY];angles=[args[0]for t,args in calls if t==g.SIN]
  values=[c.seed,c.outcome,c.status,c.mutation,c.rm]
  brace=lambda x:'{'+','.join(brace(v)if isinstance(v,(tuple,list))else str(v)+'u'for v in x)+'}'
  rows.append('{'+','.join(str(v)+'u'for v in values)+','+brace(angles)+','+brace(rays)+','+brace(out)+'}')
 table=struct.unpack('>65I',(O/'D_8009A220-data.bin').read_bytes());config=(O/'D_8009F920-data.bin').read_bytes()
 text='static const u32 sine_table[65]={'+','.join(str(x)+'u'for x in table)+'};\nstatic const u8 config_initial[48]={'+','.join(map(str,config))+'};\n'
 text+='typedef struct {u32 seed,outcome,status,mutation,rm;u32 angles[120],rays[30][6],outputs[30][3];} SampleCase;\nstatic const SampleCase cases[]={\n'+',\n'.join(rows)+'\n};\n'
 (n/'cases.h').write_text(text)
 flags=['gcc','-m32','-msse2','-mfpmath=sse','-ffp-contract=off','-frounding-math','-fno-fast-math','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(n),'-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
 runroot=Path(tempfile.mkdtemp(prefix='cbfd-n110-native-'))
 def run(label,source,opt='-O2',expected=0):
  exe=n/(label+'.exe');args=flags+[opt,str(source),str(caller),str(target_packet.TOOLROOT/'tests/fixtures'/('game_direction_sample_grid_150124a0_native_harness.c')),str(n/'native_runtime.c'),'-o',str(exe)]
  q=subprocess.run(args,cwd=R,capture_output=True,text=True);(n/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
  dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert sha(dst)==sha(exe)
  q=subprocess.run([str(dst)],capture_output=True,text=True,timeout=30);(n/(label+'-run.txt')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
  if expected==0:assert '67 SDK32'in q.stdout
  print(json.dumps(dict(label=label,exit=q.returncode)),flush=True);return dict(label=label,command=args,exit=q.returncode,SHA256=sha(exe))
 profiles=[run(v,target,'-'+v)for v in ['O0','O2','O3']];controls=[]
 for label,old,new in [('signed-remainder','(u32)func_150ADA20() % 13','func_150ADA20() % 13'),('fresh-scale','row[index].x = hit[0] * scale;','row[index].x = hit[0] * D_80096570;'),('payload-value','payload[1] = 50;','payload[1] = 49;')]:
  assert old in body;p=n/(label+'.c');p.write_text(prefix+body.replace(old,new)+'\n');controls.append(run(label,p,expected=42))
 q=dict(cases_per_profile=len(cases),executions=len(cases)*3,SDK32=True,separate_caller_TU=True,strict_aliasing_LTO_trapping_UBSan=True,rounding_modes=4,native_finite_cases_only=True,record_stride=16,config_heading_offset=12,full_output_retained_words_and_factory_payload_checked=True,profiles=profiles,controls=controls,source_SHA256=sha(O/'qualified-source.c'),source_installed=False,matching_credit=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in ['profiles','controls']}),flush=True);return q
if __name__=='__main__':main()
