"""Effective literal/code/ABI/addend corruption guards and independent GNU rebases."""
from pathlib import Path
from tools.experiments import game_rate_driven_emitter_150e9e34_packet as target_packet
import json,shlex,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_rate_driven_emitter_150e9e34_match as objects
from tools import check_rate_driven_emitter_150e9e34_pool as checker
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
compile_owner=target_packet.compile_owner
FN='func_150E9E34';PROVIDER='func_150E9890';OWNER='generated_116D40'
def main():
 target_packet.prepare()
 w=O/'pool-boundaries';w.mkdir(exist_ok=True);obj=O/'selected-owner.o';blob=obj.read_bytes();h=pg.ELF_HEADER.unpack_from(blob);headers=list(pg.SECTION_HEADER.iter_unpack(blob[h[6]:h[6]+h[11]*h[12]]));names_h=headers[h[13]];strings=blob[names_h[4]:names_h[4]+names_h[5]];by_name={pg.read_c_string(strings,s[0]):(i,s)for i,s in enumerate(headers)}
 pi,pool=by_name['.rodata'];ti,text=by_name['.text'];ri,rel=by_name['.rel.text'];mi,debug=by_name['.mdebug'];raw,functions,refs=pg.parse_object(obj);target=functions[FN]
 rejected=[]
 def check(name,bad,reason):
  path=w/'mutated.o';path.write_bytes(bad)
  try:checker.verify(path)
  except ValueError as error:assert reason in str(error),(name,str(error));rejected.append(name)
  else:raise AssertionError(('Accepted corruption',name))
 def field(index,column,value):
  bad=bytearray(blob);struct.pack_into('>I',bad,h[6]+index*40+column*4,value);return bad
 for bit in range(128):
  bad=bytearray(blob);bad[pool[4]+bit//8]^=1<<(bit%8);check('pool-bit-'+str(bit),bad,'Literal bits')
 for name in(FN,PROVIDER):
  f=functions[name]
  for offset in range(0,f['size'],4):
   bad=bytearray(blob);bad[text[4]+f['value']+offset+3]^=4;check(name+'-word-'+str(offset//4),bad,'Compact owner text')
 for j in range(rel[5]//8):
  at,info=pg.RELOCATION.unpack_from(blob,rel[4]+j*8);bad=bytearray(blob);kind=info&255;struct.pack_into('>I',bad,rel[4]+j*8+4,(info&~255)|(6 if kind==5 else 5));check('relocation-kind-'+str(j),bad,'Literal binding')
 for size in(0,4,12,20,32):check('pool-size-'+str(size),field(pi,5,size),'16-byte')
 for flags in(0,1,3,6):check('pool-flags-'+str(flags),field(pi,2,flags),'non-writable')
 check('pool-NOBITS',field(pi,1,8),'16-byte')
 check('missing-pool',field(pi,0,0),'exactly one')
 check('duplicate-pool',field(mi,0,pool[0]),'exactly one')
 check('extra-allocated-data',field(mi,2,2),'Unexpected allocated')
 check('relocations-in-pool',field(ri,7,pi),'cannot own relocations')
 # Change the target's ELF function extent without changing any instruction.
 si,sym=by_name['.symtab'];strtab=headers[sym[6]];symnames=blob[strtab[4]:strtab[4]+strtab[5]]
 for offset in range(sym[4],sym[4]+sym[5],sym[9]):
  values=pg.SYMBOL.unpack_from(blob,offset)
  if pg.read_c_string(symnames,values[0])==FN:
   bad=bytearray(blob);struct.pack_into('>I',bad,offset+8,values[2]+4);check('function-extent',bad,'extent changed');break
 else:raise AssertionError('Missing target symbol')
 # A real source edit changes only the literal bits, leaving target words and
 # bindings identical. Mapping its address alone would silently hide the edit.
 changed=(O/'selected-source.c').read_text().replace('600.0f * 0.01f','600.0f * 0.02f');assert changed!=(O/'selected-source.c').read_text()
 changed_obj,diag=compile_owner(R,w,changed,'wrong-source-literal');assert not diag and payload(changed_obj,FN)==payload(obj,FN)
 try:checker.verify(changed_obj)
 except ValueError as error:assert 'Literal bits'in str(error)
 else:raise AssertionError('Compiled wrong literal accepted')
 rejected.append('actual-compiled-0.02f')
 original_payload=payload(O/'original-target.o',FN)
 bypasses=0
 for kind in('generic','generated'):
  text=pc.emit_padded_assembly(changed_obj,B/'conker/retail_layout.us.txt',OWNER,rodata_symbol='D_800A140C',word_patches_path=B/'conker/retail_word_patches.us.csv')if kind=='generic'else pg.emit_padded_assembly(changed_obj,B/'conker/asm/116D40.s',filename=OWNER,rodata_symbol='D_800A140C',word_patches_path=B/'conker/retail_word_patches.us.csv')
  path=w/('unguarded-'+kind+'.o');objects.assemble(text,path);assert payload(path,FN)==original_payload;bypasses+=1
 cli=w/'should-not-exist.s';assert not cli.exists();q=subprocess.run([sys.executable,str(target_packet.TOOLROOT/'check_rate_driven_emitter_150e9e34_pool.py'),str(changed_obj),'--bind-assembly',str(cli)],cwd=R,capture_output=True,text=True);assert q.returncode==1 and 'Literal bits'in q.stderr and not cli.exists()
 positive=w/'verified.s';q=subprocess.run([sys.executable,str(target_packet.TOOLROOT/'check_rate_driven_emitter_150e9e34_pool.py'),str(obj),'--bind-assembly',str(positive)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and json.loads(q.stdout)['verified']and positive.read_text()==checker.bind_assembly(obj)
 # Execute the expanded production recipe through GNU Make. A wrong literal
 # must stop at the checker, before any bound or final object is produced.
 commands=json.loads((O/'actual-Make-commands.json').read_bytes());assert len(commands)==5
 negative=w/'rejected-recipe';negative.mkdir(exist_ok=True)
 bad_source=negative/'wrong.c';bad_source.write_text(changed)
 before_target=commands[0][commands[0].index('-o')+1].removesuffix('.compact')
 bad_target=(negative/'owner.o').relative_to(R/'conker').as_posix()
 selected_source=(O/'selected-source.c').relative_to(R/'conker').as_posix()
 rewritten=[[a.replace(before_target,bad_target) if a!=selected_source else bad_source.relative_to(R/'conker').as_posix() for a in cmd]for cmd in commands]
 assert all(not (R/'conker'/(bad_target+suffix)).exists()for suffix in('', '.bound.s','.bound.compact','.padded.s'))
 makefile=negative/'reject.mk';makefile.write_text('.PHONY: FORCE\n'+bad_target+': FORCE\n'+''.join('\t'+shlex.join(cmd)+'\n'for cmd in rewritten))
 run=subprocess.run(['make','-f',str(makefile),bad_target],cwd=R/'conker',capture_output=True,text=True)
 assert run.returncode==2 and 'Literal bits, order, or zero alignment changed'in run.stderr,(run.stdout,run.stderr)
 assert len(run.stdout.splitlines())==2 and not (R/'conker'/bad_target).exists()and not (R/'conker'/(bad_target+'.bound.s')).exists()
 # Isolate target payloads only after verifying the complete owner. Each route
 # gets independent global/helper addresses, including signed-low carry seams.
 routes=[]
 for label,path in(('raw',obj),('bound',O/'selected-bound.o'),('retail',O/'original-target.o'),('generic',O/'qualified-owner/selected-generic.o'),('generated',O/'qualified-owner/selected-generated.o')):
  b,rs=payload(path,FN);p=w/(label+'.o');objects.assemble(assembly(b,rs,FN),p);routes.append((label,p,b,rs))
 links=0
 all_names={n for _,_,_,rs in routes for rows in rs.values()for _,n in rows}
 for group,low in enumerate((0,0x7ffc,0x8000,0xfffc)):
  entry=0x150e9e34+group*0x10000000;syms={}
  for i,n in enumerate(sorted(all_names-{'.rodata'})):syms[n]=(0x15080000+group*0x10000000+i*0x1000+low)if n.startswith('func_')else(0x80010000+group*0x1000000+i*0x10000+((low+i*4)&65535))
  syms['.rodata']=syms['D_800A140C'];expected=bound_blob(*original_payload,syms)
  for label,path,b,rs in routes:
   script=w/(str(group)+'-'+label+'.ld');script.write_text(f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n');elf=script.with_suffix('.elf');q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-e',FN,*[f'--defsym={n}=0x{v:X}'for n,v in syms.items()],'-o',str(elf),str(path)],capture_output=True,text=True);assert q.returncode==0,q.stderr;data=sections(elf)['.text'][1];assert not any(data[420:]);words=list(struct.unpack_from('>105I',data));assert words==bound_blob(b,rs,syms)==expected;links+=1
 q=dict(pool_bit_controls=128,target_and_provider_word_controls=112,relocation_controls=rel[5]//8,total_rejected_controls=len(rejected),controls=rejected,compiled_literal_mutation_preserves_all_target_words_and_bindings=True,unguarded_address_mapping_hides_mutation_routes=bypasses,CLI_rejects_without_creating_output=True,positive_CLI_and_API_identical=True,actual_GNU_Make_rejects_at_checker_before_assembly=True,all105_words_equal_under_independent_GNU_links=True,GNU_links=links,rebase_groups=4,independent_time_coefficient_and_helpers=True,signed_HI16_LO16_carries=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'pool-boundaries.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='controls'}),flush=True);return q
if __name__=='__main__':main()
