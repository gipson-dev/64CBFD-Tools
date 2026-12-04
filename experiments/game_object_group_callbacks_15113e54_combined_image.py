"""Link both qualified owner objects without excluding the dependent caller."""
import json
from tools.experiments import game_object_group_callbacks_15113e54_match as p
def link(target,caller,label):
 script=(p.B/'conker/build/conker.ld').read_text()
 for key,obj in [('build/src/game/generated_13D350.c.o',target),('build/src/game_45B80.c.o',caller)]:assert script.count(key)==1;script=script.replace(key,obj.relative_to(p.C).as_posix())
 path=p.O/(label+'.ld');elf=p.O/(label+'.elf');assert not path.exists() and not elf.exists();path.write_bytes(script.encode())
 args=['mips-linux-gnu-ld','-T',path.relative_to(p.C).as_posix(),*['-T'+name for name in ('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(p.C).as_posix()]
 q=p.subprocess.run(args,cwd=p.C,capture_output=True,text=True);(p.O/(label+'-link.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,q.stderr[-2000:];return elf
def main():
 recipes=json.loads((p.O/'actual-caller-Make-screen.json').read_bytes());assert all(r['complete_padded_object_identical_to_baseline'] for r in recipes['recipes'])
 before=p.O/'actual-caller-before-v2-make/src/game_45B80.c.o';selected=p.O/'actual-caller-selected-v2-make/src/game_45B80.c.o';base=p.B/'conker/build/src/game_45B80.c.o'
 assert before.read_bytes()==selected.read_bytes()==base.read_bytes()
 original=link(p.B/'conker/build/src/game/generated_13D350.c.o',before,'combined-baseline');assert original.read_bytes()==(p.B/'conker/build/conker.us.elf').read_bytes()
 reference=link(p.O/'original-substitution-generated.o',before,'combined-reference');a=link(p.O/'selected-generated.o',selected,'combined-generated');b=link(p.O/'selected-generic.o',selected,'combined-generic')
 assert reference.read_bytes()==a.read_bytes()==b.read_bytes()==(p.O/'predicted.elf').read_bytes()
 target=json.loads((p.O/'image-screen.json').read_bytes());assert target['exclusions']==0 and target['other_named_functions_fixed']==5948
 out=dict(function=p.FN,linked_owners=2,independent_baseline_reproduced=True,original_substitution_and_both_complete_padders_equal=True,dependent_caller_complete_object_fixed=True,dependent_caller_excluded=False,exclusions=0,predicted_ELF_sha256=p.sha(a),changed_bytes=target['changed_bytes'],changed_code_bytes=target['changed_code_bytes'],other_named_functions_fixed=5948,protected_data=target['protected_data'],actual_recipe_stages=16,private_compiler_invocations=4,production_and_execution_pending=True,source_installed=False,matching_credit=0)
 (p.O/'combined-image-screen.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
