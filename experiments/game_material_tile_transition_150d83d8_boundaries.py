"""Every guard is effective in both padders; GNU rebases include low-half seams."""
from pathlib import Path
from tools.experiments import game_material_tile_transition_150d83d8_packet as target_packet
import csv,io,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_material_tile_transition_150d83d8_match as objects
from tools.tests import game_material_tile_transition_150d83d8_symbolic as prove_transfer
from tools import pad_generated_object as pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
FN='func_150D83D8';OWNER='generated_105760'
def main():
 target_packet.prepare()
 w=O/'boundaries';w.mkdir(exist_ok=True);obj=O/'selected-owner.o';truth=payload(O/'original-target.o',FN)
 head=(B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO((O/'selected-guards.csv').read_text()));fields=reader.fieldnames;rows=[r for r in reader if r['function']==FN];assert len(rows)==16
 def write(changed):
  buf=io.StringIO(newline='');writer=csv.DictWriter(buf,fieldnames=fields,lineterminator='\n');writer.writerows(changed);p=w/'mutated.csv';p.write_bytes(head+buf.getvalue().encode());return p
 def emitted(kind,guards):
  return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards)if kind=='generic'else pg.emit_padded_assembly(obj,B/'conker/asm/105760.s',filename=OWNER,word_patches_path=guards)
 removed=rejected=0
 for i,row in enumerate(rows):
  for kind in('generic','generated'):
   guards=write(rows[:i]+rows[i+1:]);text=emitted(kind,guards);p=w/'removed.o';objects.assemble(text,p);assert payload(p,FN)!=truth;removed+=1
   changed=[dict(r)for r in rows];changed[i]['expected']=hex(int(row['expected'],0)^1);guards=write(changed)
   try:emitted(kind,guards)
   except ValueError:rejected+=1
   else:raise AssertionError(('accepted stale expected word',i,kind))
 routes=[]
 for label,p in(('raw',obj),('retail',O/'original-target.o'),('generic',O/'qualified-owner/selected-generic.o'),('generated',O/'qualified-owner/selected-generated.o')):
  raw,refs=payload(p,FN);target=w/(label+'.o');objects.assemble(assembly(raw,refs,FN),target);routes.append((label,target,raw,refs))
 links=0;all_names={n for _,_,_,refs in routes for rr in refs.values()for _,n in rr}
 for group,low in enumerate((0,0x7ffc,0x8000,0xfffc)):
  entry=0x150d83d8+group*0x1000000
  syms={n:0x80010000+group*0x1000000+i*0x10000+((low+i*4)&65535)for i,n in enumerate(sorted(all_names))}
  wanted=bound_blob(*truth,syms)
  for label,path,raw,refs in routes:
   script=w/(str(group)+'-'+label+'.ld');script.write_text(f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n');elf=script.with_suffix('.elf')
   q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-e',FN,*[f'--defsym={n}=0x{v:X}'for n,v in syms.items()],'-o',str(elf),str(path)],capture_output=True,text=True);assert q.returncode==0,q.stderr
   blob=sections(elf)['.text'][1];assert not any(blob[440:]);ws=list(struct.unpack_from('>110I',blob));assert ws==bound_blob(raw,refs,syms)
   if label=='raw':prove_transfer.prove(ws,wanted)
   else:assert ws==wanted
   links+=1
 q=dict(new_guards=16,removals_visible=removed,stale_expected_words_rejected=rejected,both_padders=True,
  GNU_links=links,rebase_groups=4,independent_global_addresses=True,signed_HI16_LO16_carries=True,raw_inductive_proof_at_each_rebase=True,
  source_installed=target_packet.installed(),matching_credit=0)
 (O/'boundaries.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
