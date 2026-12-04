"""Audit the signed-halfword selector in every prepared incoming caller owner."""
import json,re
from tools.experiments import game_player_status_setter_15085710_match as p
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_embedded_dual_phase_position_update_match import diagnostics

REPAIRS={
 'conker/include/functions.h':('void func_15085710(s16, s32, s32);','void func_15085710(s16 slot, s16 field, s32 value);'),
 'conker/src/game/generated_B3020.c':('void func_15085710(s16, s32, s32);','void func_15085710(s16 slot, s16 field, s32 value);'),
 'conker/src/game/generated_20AE20.c':('void func_15085710(s16 player, s32 command, s32 value);','void func_15085710(s16 player, s16 command, s32 value);'),
}

def proposals():
 result={}
 for name,(old,new) in REPAIRS.items():
  source=(p.B/name).read_text();assert source.count(old)==1,(name,old)
  result[name]=source.replace(old,new,1)
 return result

def main():
 proposed=proposals();overlays={}
 for label,text in [('before',(p.B/'conker/include/functions.h').read_text()),('after',proposed['conker/include/functions.h'])]:
  path=p.O/('header-'+label)/'functions.h';path.parent.mkdir(exist_ok=True);path.write_bytes(text.encode());overlays[label]=path.relative_to(p.C).as_posix()
 census=json.loads((p.O/'corrected-census.json').read_bytes());owners={r['owner']:r for r in census['original_full_callers']};report=[]
 assert len(owners)==10
 for owner,row in sorted(owners.items()):
  name=row['source'];old=(p.B/name).read_text();new=proposed.get(name,old)
  profiles=[('normal',('-O2','-g3'))]
  if owner in ('game_33990','generated_B3020'):profiles.append(('no-unroll',('-O2','-g3','-Wo,-loopunroll,0')))
  for profile,flags in profiles:
   objects=[];diags=[]
   for label,source in [('before',old),('after',new)]:
    source=re.sub(r'(?m)^#\s*include\s*["<]functions\.h[">]',lambda _: '#include "'+overlays[label]+'"',source)
    obj,diag=p.compile_owner(p.R,p.O,source,'abi-'+owner+'-'+profile+'-'+label,flags=flags)
    objects.append(obj);diags.append(diagnostics(diag))
   assert diags[0]==diags[1],(owner,profile,'diagnostics')
   count=same_functions(*objects);assert alloc_pools(objects[0])==alloc_pools(objects[1]),(owner,profile,'pools')
   report.append(dict(owner=owner,source=name,profile=profile,functions_unchanged=count,all_allocatable_sections_unchanged=True,diagnostics_unchanged=True))
   (p.O/'ABI-progress.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report[-1]),flush=True)
 for name,source in proposed.items():
  path=p.O/'ABI-proposals'/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(source.encode())
 out=dict(function=p.FN,incoming_calls=25,incoming_functions=13,incoming_owners=10,profiles=report,all_raw_caller_functions_bindings_and_allocatable_sections_fixed=True,formal_interface='void(s16,s16,s32)',original_full_words_saved_before_narrowing=True,all_known_callers_ignore_result=True,source_installed=False,matching_credit=0)
 (p.O/'ABI-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
