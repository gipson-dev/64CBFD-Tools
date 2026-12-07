"""Inventory original actor-update entry references, provider images and pools."""
from pathlib import Path
import csv,hashlib,json,struct,sys
from tools.experiments.game_swimming_proximity_150b10f0_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
FN='func_150B10F0';ENTRY=0x150b10f0;DELTA=0x15000000-0x2d4b0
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
    for name in(FN,'func_1505A6F8','func_1505A630','func_1505A184','func_1505E650'):
        row=layout[name];start,end=int(row['address'],0),int(row['end'],0);blob=rom[start-DELTA:end-DELTA];assert len(blob)==end-start
        (where/(name+'.bin')).write_bytes(blob);programs[name]=tuple(struct.unpack('>'+str(len(blob)//4)+'I',blob));at=elf_slot_offset(image,start,len(blob))
        windows[name]=dict(entry=hex(start),ROM=hex(start-DELTA),words=len(blob)//4,sha256=hashlib.sha256(blob).hexdigest(),current_production_literal_retail=image[at:at+len(blob)]==blob)
    assert(where/(FN+'.bin')).read_bytes()==(O/'original-target.bin').read_bytes()
    assert all(v['current_production_literal_retail']for n,v in windows.items()if n!=FN)
    cfg=CFG(programs[FN],ENTRY);sites=[dict(site=hex(ENTRY+4*i),target=hex(v['target'])if v['target']is not None else None)for i,v in sorted(cfg.calls.items())]
    assert len(sites)==5 and{v['target']for v in sites}=={'0x1505a6f8','0x1505a630','0x1505a184','0x1505e650'}
    pools={}
    for base,size,name in((0x8009f8a0,28,'seven-proximity-constants'),):
        at=elf_slot_offset(image,base,size);blob=image[at:at+size];(where/(name+'.bin')).write_bytes(blob);pools[name]=dict(address=hex(base),words=list(struct.unpack('>'+str(size//4)+'I',blob)),sha256=hashlib.sha256(blob).hexdigest())
    pointers=occurrences(rom,ENTRY.to_bytes(4,'big'));jals=occurrences(rom,(0xc000000|((ENTRY>>2)&0x3ffffff)).to_bytes(4,'big'))
    result=dict(passed=True,inventory_only=True,provisional_API='void(struct127 *actor), pending actual caller return liveness',target_words=131,frame=88,windows=windows,pools=pools,runtime_inputs={'time_scale':{'address':'0x800D1550','section':'BSS','file_bytes_present':False},'player_zero_Y_alias':{'address':'0x800CC2E8','aliases':'D_800CC2D0[0].y_position','section':'BSS','file_bytes_present':False}},whole_ROM_aligned_pointer_occurrences=list(map(hex,pointers)),whole_ROM_aligned_JAL_occurrences=list(map(hex,jals)),direct_call_sites=sites,four_distinct_helper_contracts_still_to_qualify=True,source_field_recovery_needed=['float-bit snapshots at actor+0x174/+0x178 without incompatible typed aliasing','D_800CC2E8 equals D_800CC2D0[0].y_position','final helper argument1 is u16 zero, remaining scalar/output widths match existing declarations'],next_steps=['Resolve pointer registry and full original caller GPR/FPR lifetime','Qualify actual helper and alias contracts before a semantic candidate','Compile complete owner and run raw guest/native, both padders, complete image and production gates'],source_installed=False,matching_credit=0,next_candidate_compiled=False,goal_status='active')
    (O/'interfaces-v3.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
