"""Real SDK32 C objects, guest-derived byte effects, LTO and behavioral controls."""
from pathlib import Path
from tools.experiments import game_actor_category_flags_15039cc8_packet as target_packet
import hashlib,json,math,re,struct,subprocess,sys,time
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_actor_category_flags_15039cc8_reference import corpus, fixture, reference, types, floating
from tools.experiments.game_remaining_donor_candidates import function_span
def main():
 target_packet.prepare()
 assert json.loads((O/'guest.json').read_bytes())['executions']==7224
 assert json.loads((O/'interface-audit.json').read_bytes())['both_complete_caller_padded_owners_identical_to_frozen']
 for suffix,dst in [('native_harness.c','native_harness.c'),('runtime.h','native_runtime.h'),('runtime.c','native_runtime.c')]:
  src=target_packet.TOOLROOT/'tests/fixtures'/('game_actor_category_flags_15039cc8_'+suffix);data=src.read_bytes();assert hashlib.sha256(data).hexdigest()==target_packet.MANIFEST['task_files'][src.relative_to(target_packet.TOOLROOT).as_posix()];(O/dst).write_bytes(data)
 native=O/'native';native.mkdir(exist_ok=True);vectors=native/'vectors.bin'
 cases=[c for c in corpus()if c.alias<8 and math.isfinite(floating(c.value))]
 with vectors.open('wb')as f:
  f.write(struct.pack('<I',len(cases)))
  for c in cases:
   row=[c.category,c.kind,c.mode,c.count,c.state,c.health,c.water,c.child,c.value,c.flags,c.force,int(c.present),c.alias,c.seed,int(c.caller),c.service]
   f.write(struct.pack('<16I',*row));f.write(struct.pack('<256H',*types(c)));writes=[e for e in reference(fixture(c),c)[5]if e[0]=='W'];assert all(e[2]==1 for e in writes)
   f.write(struct.pack('<I',len(writes)))
   for _,address,n,value in writes:f.write(struct.pack('<II',address,value))
 source=(O/'selected-source.c').read_text();a,z=function_span(source,'func_15039CC8');body=source[a:z]
 prefix='#include <ultra64.h>\n#include "structs.h"\nextern u8 D_800BE9B4;\nextern u8 D_80097E7C[];\nextern u8 D_80098050[];\nextern u16 *D_80084380[];\n'
 target=native/'target.c';target.write_text(prefix+body+'\n')
 src=(O/'baseline/conker/src/game_83300.c').read_text();a,z=function_span(src,'func_150627D4');caller=native/'caller.c';caller.write_text('#include <ultra64.h>\n#include "functions.h"\nvoid func_1503B840(struct127 *);\n'+src[a:z]+'\n')
 flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I',str(O/'typed-include'),'-I','conker/include','-I','conker/include/2.0L','-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-ffp-contract=off','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
 profiles=[];controls=[];reuse='--reuse-compiled'in sys.argv
 def build(label,path,opt='-O2'):
  exe=native/(label+'.exe');args=[*flags,opt,str(path),str(caller),str(O/'native_harness.c'),str(O/'native_runtime.c'),'-o',str(exe)];q=subprocess.run(args,cwd=R,capture_output=True,text=True);(native/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,('Native build',label,q.stderr);return exe
 def run(label,path,opt='-O2',expected=0):
  exe=native/(label+'.exe')if reuse else build(label,path,opt);assert exe.is_file();q=subprocess.run([str(exe),str(vectors)],capture_output=True,text=True);(native/(label+'-run.txt')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr);return dict(label=label,exit=q.returncode,private_compilation_reused=reuse)
 for label,opt in [('O0','-O0'),('O2','-O2'),('O3','-O3')]:profiles.append(run(label,target,opt));print(json.dumps(profiles[-1]),flush=True)
 mutations=[('descriptor-value','channel[0x2F] = 40','channel[0x2F] = 41'),('descriptor-zero-offset','channel[0x32] = 0','channel[0x31] = 0'),('flag-mask','actor->unk2FB |= 4','actor->unk2FB |= 8'),('force-gate','D_800BE9B4 != 0','D_800BE9B4 == 0'),('special-type','actor->unk84.uh == 0x15','actor->unk84.uh == 0x16'),('health-gate','actor->health == 0','actor->health == 1'),('lower-threshold','actor->xz_velocity < 5.0f','actor->xz_velocity < 6.0f'),('upper-threshold','20.0f < actor->xz_velocity','19.0f < actor->xz_velocity'),('child-byte','((u8 *)actor->unk31C)[0x197]','((u8 *)actor->unk31C)[0x196]'),('scan-count','index < count','index <= count'),('fresh-category','D_80097E7C[category]','D_80097E7C[actor->id]')]
 for label,old,new in mutations:
  assert old in body,(label,old);path=native/(label+'.c');path.write_text(prefix+body.replace(old,new)+'\n');controls.append(run(label,path,expected=42));print(json.dumps(controls[-1]),flush=True)
 stale=body.replace('    u8 *descriptor;','    u16 initialType = actor->unk84.uh;\n    u8 *descriptor;').replace('actor->unk84.uh == types[index]','initialType == types[index]');assert stale!=body;path=native/'stale-type.c';path.write_text(prefix+stale+'\n');controls.append(run('stale-type',path,expected=42));print(json.dumps(controls[-1]),flush=True)
 abi=[]
 label='floating-actor';path=native/(label+'.c');path.write_text(prefix+'void func_15039CC8(f32 actor) {(void)actor;}\n');args=[*flags,'-O2',str(path),str(caller),str(O/'native_harness.c'),str(O/'native_runtime.c'),'-o',str(native/(label+'.exe'))];q=subprocess.run(args,cwd=R,capture_output=True,text=True);(native/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode!=0 and'lto-type-mismatch'in q.stderr and'func_15039CC8'in q.stderr,(label,q.returncode,q.stderr);abi.append(dict(control=label,specific_LTO_type_rejection=True))
 # This GCC accepts a conflicting return through LTO when the call discards it.
 # Keep that limitation explicit; require the definition to conform directly
 # to the real shared prototype, where the C frontend must reject the mismatch.
 for label,text,ok in [('shared-contract',body,True),('floating-result','f32 func_15039CC8(struct127 *actor) {(void)actor;return 0.0f;}',False)]:
  path=native/(label+'-contract.c');path.write_text(prefix+'#include "functions.h"\n'+text+'\n');q=subprocess.run([*flags,'-O2','-fsyntax-only',str(path)],cwd=R,capture_output=True,text=True);(native/(label+'-contract.txt')).write_text(q.stdout+q.stderr)
  if ok:assert q.returncode==0,q.stderr
  else:assert q.returncode!=0 and'conflicting types'in q.stderr and'func_15039CC8'in q.stderr,(label,q.returncode,q.stderr);abi.append(dict(control=label,shared_header_definition_type_rejection=True,unused_result_LTO_alone_rejected=False))
 q=dict(cases_per_profile=len(cases),rounding_modes=4,profiles=profiles,executions=len(cases)*12,complete_public_bytes_per_case=3441,whole_public_bytes_compared_without_hashing=True,real_proposed_SDK_structs_and_functions_headers=True,SDK32=True,strict_aliasing_trapping_UBSan_LTO=True,separate_translation_units=True,full_original_C_caller_cases=sum(c.caller for c in cases),finite_native_domain=True,native_alias_classes=8,guest_only_pointer_byte_alias_excluded=True,effective_controls=controls,specific_ABI_controls=abi,vectors_sha256=hashlib.sha256(vectors.read_bytes()).hexdigest(),source_sha256=hashlib.sha256((O/'selected-source.c').read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
