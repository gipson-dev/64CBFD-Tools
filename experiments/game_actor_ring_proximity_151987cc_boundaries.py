"""Effective literal/code/ABI/addend corruption guards and independent GNU rebases."""
from pathlib import Path
from tools.experiments import game_actor_ring_proximity_151987cc_packet as target_packet
import json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_actor_ring_proximity_151987cc_match as objects
from tools import check_actor_ring_proximity_151987cc_pool as checker
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
compile_owner=target_packet.compile_owner
FN='func_151987CC';PROVIDER='func_150E9890';OWNER='generated_1C2C60'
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
 for name in functions:
  f=functions[name]
  for offset in (range(0,f['size'],4)if name==FN else (0,)):
   bad=bytearray(blob);bad[text[4]+f['value']+offset+3]^=4;check(name+'-word-'+str(offset//4),bad,'Compact owner text')
 selected_relocations=[]
 for j in range(rel[5]//8):
  at,info=pg.RELOCATION.unpack_from(blob,rel[4]+j*8)
  if not target['value']<=at<target['value']+target['size']:continue
  selected_relocations.append(j);bad=bytearray(blob);kind=info&255;struct.pack_into('>I',bad,rel[4]+j*8+4,(info&~255)|(6 if kind==5 else 5));check('relocation-kind-'+str(j),bad,'Literal binding')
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
 changed=(O/'selected-source.c').read_text().replace('2500.0f','2501.0f');assert changed!=(O/'selected-source.c').read_text()
 changed_obj,diag=compile_owner(R,w,changed,'wrong-source-literal');assert not diag and payload(changed_obj,FN)==payload(obj,FN)
 try:checker.verify(changed_obj)
 except ValueError as error:assert 'Literal bits'in str(error)
 else:raise AssertionError('Compiled wrong literal accepted')
 rejected.append('actual-compiled-2501f')
 original_payload=payload(O/'original-target.o',FN)
 bypasses=0
 for kind in('generic','generated'):
  text=pc.emit_padded_assembly(changed_obj,B/'conker/retail_layout.us.txt',OWNER,rodata_symbol='D_800A8ADC',word_patches_path=O/'selected-guards.csv')if kind=='generic'else pg.emit_padded_assembly(changed_obj,B/'conker/asm/1C2C60.s',filename=OWNER,rodata_symbol='D_800A8ADC',word_patches_path=O/'selected-guards.csv')
  path=w/('unguarded-'+kind+'.o');objects.assemble(text,path);assert payload(path,FN)==original_payload;bypasses+=1
 cli=w/'should-not-exist.s';assert not cli.exists();q=subprocess.run([sys.executable,str(target_packet.TOOLROOT/'check_actor_ring_proximity_151987cc_pool.py'),str(changed_obj),'--bind-assembly',str(cli)],cwd=R,capture_output=True,text=True);assert q.returncode==1 and 'Literal bits'in q.stderr and not cli.exists()
 positive=w/'verified.s';q=subprocess.run([sys.executable,str(target_packet.TOOLROOT/'check_actor_ring_proximity_151987cc_pool.py'),str(obj),'--bind-assembly',str(positive)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and json.loads(q.stdout)['verified']and positive.read_text()==checker.bind_assembly(obj)
 # Isolate target payloads only after verifying the complete owner. Each route
 # gets independent global/helper addresses, including signed-low carry seams.
 routes=[]
 for label,path in(('raw',obj),('bound',O/'selected-bound.o'),('retail',O/'original-target.o'),('generic',O/'qualified-owner/selected-generic.o'),('generated',O/'qualified-owner/selected-generated.o')):
  b,rs=payload(path,FN);p=w/(label+'.o');objects.assemble(assembly(b,rs,FN),p);routes.append((label,p,b,rs))
 links=0
 all_names={n for _,_,_,rs in routes for rows in rs.values()for _,n in rows}
 for group,low in enumerate((0,0x7ffc,0x8000,0xfffc)):
  entry=0x151987cc+group*0x10000000;syms={}
  for i,n in enumerate(sorted(all_names-{'.rodata'})):syms[n]=(0x15080000+group*0x10000000+i*0x1000+low)if n.startswith('func_')else(0x80010000+group*0x1000000+i*0x10000+((low+i*4)&65535))
  syms['.rodata']=syms['D_800A8ADC'];expected=bound_blob(*original_payload,syms)
  for label,path,b,rs in routes:
   script=w/(str(group)+'-'+label+'.ld');script.write_text(f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n');elf=script.with_suffix('.elf');q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-e',FN,*[f'--defsym={n}=0x{v:X}'for n,v in syms.items()],'-o',str(elf),str(path)],capture_output=True,text=True);assert q.returncode==0,q.stderr;data=sections(elf)['.text'][1];assert not any(data[432:]);words=list(struct.unpack_from('>108I',data));assert words==bound_blob(b,rs,syms);assert label in('raw','bound')or words==expected;links+=1
   if label=='raw':
    from tools.tests import game_actor_ring_proximity_151987cc_symbolic as proof
    prior=proof.COEF,proof.END
    proof.COEF,proof.END=syms['D_800A8ADC'],syms['D_800D121C']
    import contextlib,io
    with contextlib.redirect_stdout(io.StringIO()):proof.prove(words,expected)
    proof.COEF,proof.END=prior
 q=dict(pool_bit_controls=128,target_and_neighbor_word_controls=176,relocation_controls=len(selected_relocations),total_rejected_controls=len(rejected),controls=rejected,compiled_literal_mutation_preserves_all_target_words_and_bindings=True,unguarded_address_mapping_hides_mutation_routes=bypasses,CLI_rejects_without_creating_output=True,positive_CLI_and_API_identical=True,all108_normalized_words_equal_under_independent_GNU_links=True,raw_inductive_proof_repeated_at_all_rebases=True,GNU_links=links,rebase_groups=4,independent_time_coefficient_and_helpers=True,signed_HI16_LO16_carries=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'pool-boundaries.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='controls'}),flush=True);return q
if __name__=='__main__':main()
