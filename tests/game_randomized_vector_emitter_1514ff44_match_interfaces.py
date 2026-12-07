"""Full parent liveness, handwritten RNG span, and real outgoing ABI."""
from pathlib import Path
import csv,hashlib,json,re,struct,sys
from tools.experiments.game_randomized_vector_emitter_1514ff44_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,SAVED
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
ENTRY=0x1514ff44;VOLATILE={1,2,3,*range(4,16),24,25,31};DELTA=0x15000000-0x2d4b0
def main():
    p=O/'interfaces-v6.json';assert not p.exists()and json.loads((O/'inventory-v2.json').read_bytes())['passed'];folder=O/'interfaces-v6';assert not folder.exists();folder.mkdir()
    rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();rows={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())};byaddr={int(r['address'],0):n for n,r in rows.items()};programs={};captures={}
    def capture(name):
        if name in programs:return
        if name=='func_150ADA20':start,end=0x150ada20,0x150ada68
        else:start,end=int(rows[name]['address'],0),int(rows[name]['end'],0)
        blob=rom[start-DELTA:end-DELTA];programs[name]=struct.unpack('>'+str(len(blob)//4)+'I',blob);(folder/(name+'.bin')).write_bytes(blob);at=elf_slot_offset(image,start,len(blob));captures[name]=dict(entry=hex(start),words=len(blob)//4,production_literal_retail=image[at:at+len(blob)]==blob,SHA256=hashlib.sha256(blob).hexdigest())
    boundaries=[];contracts_used={}
    for name,entry,site in(('func_1514FEFC',0x1514fefc,12),('func_151D09A8',0x151d09a8,135)):
        capture(name);words=programs[name];cfg=CFG(words,entry);assert cfg.calls[site]['target']==ENTRY,(name,cfg.calls)
        gp={};fp={}
        for call in cfg.calls.values():
            target=call['target'];args=set()if target in(0x150ada20,0x150ada68)else{4,5,6,7}
            gp[target]=dict(reads=sorted(SAVED|args|{29,31}),writes=sorted(VOLATILE))
            # Conservatively retain FP temporaries across unknown void calls.
            # Only the actual float RNG has an established F0 result here.
            fp[target]=(set(),{0})if target==0x150ada68 else(set(),set())
            if target in byaddr:capture(byaddr[target])
            elif target==0x150ada20:capture('func_150ADA20')
            contracts_used[str(target)]=dict(GP=gp[target],FP_reads=sorted(fp[target][0]),FP_writes=sorted(fp[target][1]))
        gl,gpasses=cfg.liveness(gp);fl,fpasses=fp_liveness(cfg,fp);post=('i',site+2)
        assert not(gl[post]&(VOLATILE-{31})),(name,sorted(gl[post]));assert not(fl[post]&set(range(20))),(name,sorted(fl[post]))
        boundaries.append(dict(function=name,words=len(words),frame=65536-(words[0]&65535),call_VA=hex(entry+site*4),post_GP_live=sorted(gl[post]),post_FP_live=sorted(fl[post]),GP_passes=gpasses,FP_passes=fpasses,return_contract='existing void wrapper'if name=='func_1514FEFC'else'root outputs dead in complete original parent'))
    for name in('func_1514FF44','func_1514F6E8','func_1514F808','func_150ADA20','func_150ADA68','func_151D9014'):capture(name)
    assert len(programs['func_150ADA20'])==18 and all(captures[n]['production_literal_retail']for n in('func_1514F6E8','func_1514F808','func_150ADA20','func_150ADA68','func_151D9014'))
    provider=programs['func_151D9014'];(folder/'provider-event.s.txt').write_text((B/'conker/asm/nonmatchings/game_2062D0/func_151D9014.s').read_text())
    # The provider snapshots its two pointer records through literal loads/copy.
    root=programs['func_1514FF44'];assert root[8]==0x30fe00ff and root[19]==0xafa700c4 and root[36]==0x8fb500c8 and root[38]==0x27b400a8
    unit=0x800a5ff0;at=elf_slot_offset(image,unit,4);unit_word=int.from_bytes(image[at:at+4],'big');assert unit_word==0x3fb33333,hex(unit_word)
    q=dict(passed=True,full_original_parent_boundaries=boundaries,all_volatile_GP_FP_outputs_ignored_at_both_calls=True,existing_wrapper_returns_void=True,proposed_root_API='void(CachedVectorBasis17CAF0 *,EffectEmitterSettings1514FF44 *,s32,u8,s32)',current_definition_and_forward_declaration_and_typed_wrapper_must_change_together=True,unchanged_full_wrapper_object_still_to_be_proved=True,root_argument_words=5,outgoing_event_argument_words=16,root_input_GP=[4,5,6,7],root_input_FP=[],root_stack_words=1,fourth_low_byte_captured=True,fifth_full_word_entrySP16=True,live_settings_and_basis_pointer_reads_after_callbacks=True,local_vector_bytes=12,original_vector_SP=168,raw_incoming_home_slot12_full_fourth_word=True,cached_parameter_float_word=hex(unit_word),captures=captures,contracts_used=contracts_used,handwritten_RNG_is18_words_and_receives_no_C_credit=True,source_installed=False,candidate_compiles=0,matching_credit=0,Claude_calls_attempted=0)
    p.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('captures','contracts_used')}),flush=True)
if __name__=='__main__':main()
