"""Recheck the fresh complete-owner ABI and native entry/projection boundaries."""
import json,subprocess
from tools.experiments import game_menu_action_dispatch_151e4bd8_compile as r
def main():
 a=json.loads((r.O/'abi-audit.json').read_bytes());assert a['signature']=='void (void)' and a['V0_ignored_in_both_callers'] and a['physical_first_call_words']==[6,'signed sequence',0,0,1]
 source=(r.O/'selected-source.c').read_text();assert 'void func_151E4BD8(void)' in source and 's32 func_151E4BD8()' not in source
 n=json.loads((r.O/'native-screen.json').read_bytes());assert n['native_button_global_projected_to_real_u16_subobject'] and n['linker_alias_not_used'] and n['executions']==7680 and n['negative_controls']==10
 for opt in ('O0','O2','O3'):
  d=subprocess.check_output(['objdump','-d',str(r.O/('native-selected-'+opt))],text=True);entry=d.split('<_start>:',1)[1].split('\n\n',1)[0];assert '$0xfffffff0,%esp' in entry and 'call' in entry and '<run_fixture>' in entry
 a.update(fresh_native_entry_profiles=['O0','O2','O3'],native_alias_projection='actual u16 subobject in a shared C view; no linker-only alias',void_return_not_compared=True);(r.O/'abi-audit.json').write_text(json.dumps(a,indent=2)+'\n');print(json.dumps(a),flush=True)
if __name__=='__main__':main()
