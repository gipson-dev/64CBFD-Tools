"""Check the real parent continuation and provider windows; identify the ABI companion."""
from tools.experiments.game_shared_resource_expiration_15084a18_match import *
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
def main():
    dest=O/'interfaces-v23.json';assert not dest.exists();pins=json.loads((B/'fingerprints.json').read_bytes());rom=(C/'conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==pins['inputs']['conker/conker.us.bin']
    rows={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())};elf=(B/'conker/build/conker.us.elf').read_bytes();captures={};volatile={1,2,3,*range(4,16),24,25,31}
    for name in('func_1501878C','func_15125628','func_150843AC','func_1510D720','func_10004074'):
        r=rows[name];start,end=int(r['address'],0),int(r['end'],0);delta=0x15000000-0x2D4B0 if r['section']=='game' else 0x10000000;blob=rom[start-delta:end-delta];at=elf_slot_offset(elf,start,len(blob));p=O/(name+'-original-v23.bin');assert not p.exists();p.write_bytes(blob)
        captures[name]=dict(address=hex(start),words=len(blob)//4,SHA256=sha(p),production_literal_original=elf[at:at+len(blob)]==blob)
    parent=struct.unpack('>412I',(O/'func_1501878C-original-v23.bin').read_bytes());assert parent[316]==((3<<26)|((0x15084A18>>2)&0x3FFFFFF)) and parent[317]==0
    assert parent[318]==((3<<26)|((0x15125628>>2)&0x3FFFFFF)) and parent[319]==0
    nextwords=struct.unpack('>26I',(O/'func_15125628-original-v23.bin').read_bytes());cfg=CFG(nextwords,0x15125628)
    incoming=cfg.incoming_summary({c['target']:dict(reads=[4,5,6,7,29],writes=sorted(volatile)) for c in cfg.calls.values()});assert 2 not in incoming['reads'],incoming
    companion=(B/'conker/src/game_45B80.c').read_text();assert companion.count('s32 func_15084A18(void);')==1 and '            func_15084A18();\n            func_15125628();' in companion
    nextsource=(B/'conker/src/game_14FF90.c').read_text();assert 'void func_15125628(void)' in nextsource
    sdk=(B/'conker/include/functions.h').read_text();assert 'void func_10004074(void *arg0);' in sdk
    release=(B/'conker/src/game/generated_139FC0.c').read_text();assert 'void func_1510D720(s32 arg0)' in release
    paired=(B/('conker/'+SOURCE)).read_text();assert 'void func_150843AC(u8 *record, s32 slot)' in paired
    result=dict(passed=True,root_interface='void(void)',root_GP2_dead_at_actual_caller_continuation=True,immediate_following_callee='func_15125628',following_callee_original_incoming_GP=incoming['reads'],
        parent_words=412,parent_call_index=316,providers={'func_150843AC':'void(u8*,s32)','func_1510D720':'void(s32)','func_10004074':'void(void*)'},full_original_windows=captures,
        ABI_companion_required='conker/src/game_45B80.c',ABI_companion_change='s32 func_15084A18(void) -> void func_15084A18(void)',companion_compile_and_whole_owner_identity_pending=True,
        complete_parent_execution_guest_native_transfer_guard_image_and_production_gates_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
