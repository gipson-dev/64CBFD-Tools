"""Inventory original actor-update entry references, provider images and pools."""
from pathlib import Path
import csv,hashlib,json,struct,sys
from tools.experiments.game_linked_actor_position_150b17dc_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
FN='func_150B17DC';ENTRY=0x150b17dc;DELTA=0x15000000-0x2d4b0
def occurrences(blob,needle):
    at=0;out=[]
    while True:
        at=blob.find(needle,at)
        if at<0:return out
        if at%4==0:out.append(at)
        at+=1
def main():
    assert json.loads((O/'anchor.json').read_bytes())['passed']and not(O/'interfaces-v3.json').exists()
    rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();layout={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())}
    where=O/'interfaces-v3';assert not where.exists();where.mkdir();windows={};programs={}
    for name in(FN,'func_1505EEB0','func_15056B08','func_150AD78C','func_1505A770','func_1505A184','func_1505A630'):
        row=layout[name];start,end=int(row['address'],0),int(row['end'],0);blob=rom[start-DELTA:end-DELTA];assert len(blob)==end-start
        (where/(name+'.bin')).write_bytes(blob);programs[name]=tuple(struct.unpack('>'+str(len(blob)//4)+'I',blob));at=elf_slot_offset(image,start,len(blob))
        windows[name]=dict(entry=hex(start),ROM=hex(start-DELTA),words=len(blob)//4,sha256=hashlib.sha256(blob).hexdigest(),current_production_literal_retail=image[at:at+len(blob)]==blob)
    assert(where/(FN+'.bin')).read_bytes()==(O/'original-target.bin').read_bytes()
    # Original provider snapshots remain the interface authority; current states are reported per provider.
    cfg=CFG(programs[FN],ENTRY);sites=[dict(site=hex(ENTRY+4*i),target=hex(v['target'])if v['target']is not None else None)for i,v in sorted(cfg.calls.items())]
    assert len(sites)==6 and{v['target']for v in sites}=={'0x1505eeb0','0x15056b08','0x150ad78c','0x1505a770','0x1505a184','0x1505a630'}
    pools={}
    for base,size,name in((0x8009f8c4,8,'two-position-constants'),):
        at=elf_slot_offset(image,base,size);blob=image[at:at+size];(where/(name+'.bin')).write_bytes(blob);pools[name]=dict(address=hex(base),words=list(struct.unpack('>'+str(size//4)+'I',blob)),sha256=hashlib.sha256(blob).hexdigest())
    pointers=occurrences(rom,ENTRY.to_bytes(4,'big'));jals=occurrences(rom,(0xc000000|((ENTRY>>2)&0x3ffffff)).to_bytes(4,'big'))
    result=dict(passed=True,inventory_only=True,provisional_API='void(struct127 *actor), pending actual caller return liveness',target_words=129,frame=64,windows=windows,pools=pools,runtime_inputs={'phase_step':{'address':'0x800BE9A0','width':1},'actor_byte_bias':{'address':'0x800C3E78','width':1},'player_zero':'D_800CC2D0[0]'},whole_ROM_aligned_pointer_occurrences=list(map(hex,pointers)),whole_ROM_aligned_JAL_occurrences=list(map(hex,jals)),direct_call_sites=sites,six_distinct_helper_contracts_still_to_qualify=True,source_field_recovery_needed=['selector return and output-pointer types','u8 phase/u16 counter and wraparound','six-argument vector-helper out slots and exact ordered FP operations'],next_steps=['Resolve pointer registry and full original caller GPR/FPR lifetime','Qualify actual helper and alias contracts before a semantic candidate','Compile complete owner and run raw guest/native, both padders, complete image and production gates'],source_installed=False,matching_credit=0,next_candidate_compiled=False,goal_status='active')
    (O/'interfaces-v3.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
