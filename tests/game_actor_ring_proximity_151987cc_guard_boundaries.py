"""Every new instruction guard is effective; actual Make stops on a bad pool."""
from pathlib import Path
from tools.experiments import game_actor_ring_proximity_151987cc_packet as target_packet
import csv,io,json,shlex,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_actor_ring_proximity_151987cc_match as objects
from tools import pad_generated_object as pg
from tools import pad_c_object as pc
from tools.experiments.game_paired_ground_constructor_match import payload
FN='func_151987CC';OWNER='generated_1C2C60'
def main():
 target_packet.prepare()
 where=O/'guard-boundaries';where.mkdir(exist_ok=True);obj=O/'selected-bound.o';truth=payload(O/'original-target.o',FN)
 head=(B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO((O/'selected-guards.csv').read_text()));fields=reader.fieldnames;rows=[row for row in reader if row['function']==FN];assert len(rows)==58
 def write(changed):
  buf=io.StringIO(newline='');writer=csv.DictWriter(buf,fieldnames=fields,lineterminator='\n');writer.writerows(changed);path=where/'mutated.csv';path.write_bytes(head+buf.getvalue().encode());return path
 def emitted(kind,guards):
  return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards)if kind=='generic'else pg.emit_padded_assembly(obj,B/'conker/asm/1C2C60.s',filename=OWNER,word_patches_path=guards)
 removed=rejected=0
 for i,row in enumerate(rows):
  for kind in('generic','generated'):
   guards=write(rows[:i]+rows[i+1:]);text=emitted(kind,guards);path=where/'removed.o';objects.assemble(text,path);assert payload(path,FN)!=truth;removed+=1
   changed=[dict(r)for r in rows];changed[i]['expected']=hex(int(row['expected'],0)^1);guards=write(changed)
   try:emitted(kind,guards)
   except ValueError:rejected+=1
   else:raise AssertionError(('Accepted wrong expected word',i,kind))
 # Execute the expanded real recipe, keeping compiler/profile/flags intact.
 commands=json.loads((O/'actual-Make-commands.json').read_bytes());assert len(commands)==5
 where2=where/'rejected-recipe';where2.mkdir(exist_ok=True);bad_source=where2/'wrong.c';bad_source.write_text((O/'selected-source.c').read_text().replace('2500.0f','2501.0f'))
 before_target=commands[0][commands[0].index('-o')+1].removesuffix('.compact');bad_target=(where2/'owner.o').relative_to(R/'conker').as_posix();selected_source=(O/'selected-source.c').relative_to(R/'conker').as_posix()
 rewritten=[[a.replace(before_target,bad_target)if a!=selected_source else bad_source.relative_to(R/'conker').as_posix()for a in cmd]for cmd in commands]
 assert all(not (R/'conker'/(bad_target+s)).exists()for s in('', '.bound.s','.bound.compact','.padded.s'))
 makefile=where2/'reject.mk';makefile.write_text('.PHONY: FORCE\n'+bad_target+': FORCE\n'+''.join('\t'+shlex.join(cmd)+'\n'for cmd in rewritten))
 q=subprocess.run(['make','-f',str(makefile),bad_target],cwd=R/'conker',capture_output=True,text=True)
 assert q.returncode==2 and 'Literal bits, order, or zero alignment changed'in q.stderr,(q.stdout,q.stderr)
 assert len(q.stdout.splitlines())==2 and not (R/'conker'/bad_target).exists()and not (R/'conker'/(bad_target+'.bound.s')).exists()
 result=dict(new_guards=58,removals_visible=removed,wrong_expected_words_rejected=rejected,both_padders=True,actual_GNU_Make_rejects_at_checker_before_assembly=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guard-boundaries.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True);return result
if __name__=='__main__':main()
