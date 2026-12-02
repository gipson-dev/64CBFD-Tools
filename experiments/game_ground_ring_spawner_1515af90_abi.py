"""Repair the ignored-return wrapper declaration and audit its entire dependent owner."""
import hashlib,json,shlex,shutil,subprocess
from pathlib import Path
from tools.experiments import game_ground_ring_spawner_1515af90_compile as r
from tools.experiments import game_ground_ring_spawner_1515af90_packet as target_packet
from tools.tests.game_owner_pool import normalized_pools
SOURCE='src/game_14FF90.c';NAME='conker/'+SOURCE;OBJECT='conker/build/'+SOURCE+'.o'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 target_packet.prepare()
 fp=json.loads((r.B/'fingerprints.json').read_bytes())
 for n in(NAME,OBJECT):
  assert n in fp['inputs']and sha(r.B/n)==fp['inputs'][n]and sha(r.R/n)==(target_packet.MANIFEST['proposals'][n]['sha256']if target_packet.installed()and n in target_packet.MANIFEST['proposals']else fp['inputs'][n]),n
 old=(r.B/NAME).read_text();needle='s32 func_1515BA1C(s16);';assert old.count(needle)==1
 proposal=r.O/'replay-caller-proposed-source.c';proposal.write_text(old.replace(needle,'void func_1515BA1C(s16);'))
 outputs=[];recipes=[]
 for label,body in(('before',old),('proposed',proposal.read_text())):
  source=r.O/('replay-caller-'+label+'-source.c');source.write_text(body)
  target=r.O/('replay-caller-'+label+'-make')/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
  q=subprocess.run(['make','-f',str(r.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+(r.O/('replay-caller-'+label+'-make')).relative_to(r.C).as_posix(),target.relative_to(r.C).as_posix()],cwd=r.C,capture_output=True,text=True)
  assert q.returncode==0,q.stderr
  recipe=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')]
  recipe=[[source.relative_to(r.C).as_posix()if x==SOURCE else str(target_packet.TOOLROOT/x[9:])if x.startswith('../tools/')else x for x in row]for row in recipe]
  assert len(recipe)==5 and recipe[0][1].endswith('/asm-processor/asm_processor.py')and recipe[3][1].endswith('/pad_c_object.py')
  assert all(x in recipe[1]for x in('-O2','-g3','-mips2','-o32'))
  mk=r.O/('replay-caller-'+label+'-actual.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(x if x=='>'else shlex.quote(x)for x in row)+'\n'for row in recipe))
  q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=r.C,capture_output=True,text=True)
  (r.O/('replay-caller-'+label+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
  raw=Path(str(target)+'.compact');shutil.copyfile(raw,r.O/('replay-caller-'+label+'-raw.o'));shutil.copyfile(target,r.O/('replay-caller-'+label+'-padded.o'))
  outputs.append((raw,target));recipes.append(recipe)
 assert outputs[0][1].read_bytes()==outputs[1][1].read_bytes()==(r.B/OBJECT).read_bytes()
 count=r.same_functions(outputs[0][0],outputs[1][0],set());assert normalized_pools(outputs[0][0])==normalized_pools(outputs[1][0])
 # The wrapper body is fully unchanged in the target-owner audit too.
 assert r.payload(r.O/'typed-selected-owner.o','func_1515BA1C')==r.payload(r.O/'baseline-recipe-owner.o','func_1515BA1C')
 q=dict(caller='func_151236D0',wrapper='func_1515BA1C',target=r.FN,wrapper_return_ignored=True,prototype_changed_only_to_void=True,actual_recipe_commands_per_owner=5,all_raw_functions_and_bindings_unchanged=count,raw_literal_pools_unchanged=True,complete_padded_dependent_owner_equals_frozen_production=True,comparison_exclusions=0,caller_proposal_SHA256=sha(proposal),padded_owner_SHA256=sha(outputs[1][1]),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-ground-caller-abi.json').write_text(json.dumps(q,indent=2)+'\n');(r.O/'replay-ground-caller-recipes.json').write_text(json.dumps(recipes,indent=2)+'\n');print(json.dumps(q),flush=True)
 return q
