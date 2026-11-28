"""Actual five-command GLOBAL_ASM owner recipe and declared ABI-only delta."""
from pathlib import Path
from tools.experiments import game_entity_overlap_collector_151873e4_packet as target_packet
import hashlib,json,re,shlex,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_paired_ground_constructor_match import payload
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def compile_owner(phase,source):
 sourcefile=O/('provider-'+phase+'.c');sourcefile.write_bytes(source);shadow=O/('provider-'+phase+'-make');target=shadow/'src/game/generated_D3040.c.o';target.parent.mkdir(parents=True,exist_ok=True)
 q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+shadow.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
 (O/('provider-'+phase+'-Make-plan.txt')).write_text(q.stdout+q.stderr);commands=[]
 for line in q.stdout.replace('\\\n','').splitlines():
  args=shlex.split(line)
  if not args or args[0]=='rm':continue
  args=[str(target_packet.TOOLROOT/a.removeprefix('../tools/'))if a.startswith('../tools/')else sourcefile.relative_to(C).as_posix()if a=='src/game/generated_D3040.c'else str(B/'conker/retail_word_patches.us.csv')if a=='retail_word_patches.us.csv'else a for a in args]
  if '>'in args:
   i=args.index('>');dest=C/args[i+1];assert i+2==len(args)
   with dest.open('w')as out:p=subprocess.run(args[:i],cwd=C,stdout=out,stderr=subprocess.PIPE,text=True)
   assert p.returncode==0 and not p.stderr,(args,p.returncode,p.stderr)
  else:
   p=subprocess.run(args,cwd=C,capture_output=True,text=True);assert p.returncode==0,(args,p.returncode,p.stdout,p.stderr)
   if '--post-process'in args:
    assert not p.stdout;warnings=[]
    for line in p.stderr.splitlines():
     if re.fullmatch(r'/tmp/asm-processor\w+\.s: Assembler messages:',line):continue
     m=re.fullmatch(r'/tmp/asm-processor\w+\.s:(\d+): Warning: float register should be even, was (\d+)',line);assert m,line;warnings.append(tuple(map(int,m.groups())))
    assert warnings and all(reg&1 for _,reg in warnings)
    (O/('provider-'+phase+'-assembler-diagnostics.txt')).write_text(p.stderr)
    (O/('provider-'+phase+'-assembler-warnings.json')).write_text(json.dumps(warnings,indent=2)+'\n')
   else:assert not(p.stdout or p.stderr),(args,p.stdout,p.stderr)
  commands.append(args)
 assert len(commands)==5,len(commands)
 (O/('provider-'+phase+'-Make-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');return target
def main():
 target_packet.prepare()
 before=compile_owner('before',(B/'conker/src/game/generated_D3040.c').read_bytes());after=compile_owner('selected',(O/'provider-selected-source.c').read_bytes());frozen=B/'conker/build/src/game/generated_D3040.c.o'
 assert before.read_bytes()==frozen.read_bytes()
 compact=[Path(str(p)+'.compact')for p in (before,after)];n=same_functions(*compact,('func_150A5E44',));assert n==16 and normalized_pools(compact[0])==normalized_pools(compact[1])
 old_words=[0x00001025,0x03e00008,0];new_words=[0xafa40000,0xafa50004,0xafa60008,0xafa7000c,*old_words]
 assert payload(compact[0],'func_150A5E44')==(struct.pack('>3I',*old_words),{})
 assert payload(compact[1],'func_150A5E44')==(struct.pack('>7I',*new_words),{})
 # Independently construct the exact declaration-only delta in the whole
 # frozen owner. This is an ABI reference, not retail matching credit.
 text=Path(str(before)+'.padded.s').read_text();start=text.index('func_150A5E44:\n')+len('func_150A5E44:\n');prefix=''.join('.word 0x%08X\n'%w for w in old_words);assert text[start:].startswith(prefix)
 assert text.count('.space 0x154, 0')==1
 expected=text[:start]+''.join('.word 0x%08X\n'%w for w in new_words)+text[start+len(prefix):];expected=expected.replace('.space 0x154, 0','.space 0x144, 0')
 asm=O/'provider-ABI-reference.s';asm.write_text(expected);reference=O/'provider-ABI-reference.o'
 subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(reference),str(asm)],cwd=C,check=True,capture_output=True)
 assert reference.read_bytes()==after.read_bytes()
 bw=json.loads((O/'provider-before-assembler-warnings.json').read_bytes());aw=json.loads((O/'provider-selected-assembler-warnings.json').read_bytes());assert [[line+4,reg]for line,reg in bw]==aw,(bw[:3],aw[:3])
 q=dict(provider='func_150A5E44',ABI_only=True,unrecovered_null_result_unchanged=True,raw_stub_before_words=3,raw_stub_after_words=7,added_O32_argument_home_stores=4,all_other_raw_functions_unchanged=n,pools_unchanged=True,all_complete_padded_owner_bytes_equal_declared_ABI_reference=True,before_equals_frozen_object=True,actual_Make_commands_per_phase=5,GLOBAL_ASM_pre_and_postprocessing_complete=True,compiler_warnings=0,preexisting_handwritten_odd_FPR_warnings=len(bw),assembler_warning_line_shift_from_added_instructions=4,new_assembler_warnings=0,selected_source_sha256=sha(O/'provider-selected-source.c'),padded_sha256=sha(after),matching_credit=0,source_installed=target_packet.installed())
 (O/'provider-owner.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
