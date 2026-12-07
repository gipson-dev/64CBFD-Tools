"""Inventory the next original routine and callers without compiling a candidate."""
from pathlib import Path
import csv,hashlib,json,re,struct,subprocess,sys
from tools.experiments.game_randomized_vector_emitter_1514ff44_match import *
from tools.experiments.game_actor_state_tick_integration import symbol_rows,elf_slot_offset
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
ENTRY=0x1514ff44;DELTA=0x15000000-0x2d4b0
def locations(blob,needle):
    out=[];at=0
    while True:
        at=blob.find(needle,at)
        if at<0:return out
        if at%4==0:out.append(at)
        at+=1
def main():
    path=O/'inventory-v2.json';assert not path.exists()and json.loads((O/'anchor.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();rows=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));byname={r['function']:r for r in rows};byaddr={int(r['address'],0):r for r in rows};words=struct.unpack('>141I',(O/'original-target.bin').read_bytes());cfg=CFG(words,ENTRY)
    folder=O/'inventory-v2';assert not folder.exists();folder.mkdir();captures={}
    def capture(row):
        name=row['function']
        if name in captures:return
        start,end=int(row['address'],0),int(row['end'],0);delta=0x10000000 if row['section']=='init'else DELTA;blob=rom[start-delta:end-delta];at=elf_slot_offset(image,start,len(blob));(folder/(name+'.bin')).write_bytes(blob)
        captures[name]=dict(entry=hex(start),end=hex(end),ROM=hex(start-delta),words=len(blob)//4,production_literal_retail=image[at:at+len(blob)]==blob,SHA256=hashlib.sha256(blob).hexdigest())
    capture(byname['func_1514FF44']);calls=[]
    for index,call in cfg.calls.items():
        target=call['target'];row=byaddr.get(target)
        if row:capture(row)
        calls.append(dict(index=index,VA=hex(ENTRY+4*index),target=hex(target)if target is not None else None,name=row['function']if row else None))
    sites=locations(rom,(0xc000000|((ENTRY>>2)&0x3ffffff)).to_bytes(4,'big'));pointers=locations(rom,ENTRY.to_bytes(4,'big'));parents=[]
    for at in sites:
        va=at+DELTA;hits=[r for r in rows if r['section']=='game'and int(r['address'],0)<=va<int(r['end'],0)];assert len(hits)==1,(at,hits);row=hits[0];capture(row);parents.append(dict(function=row['function'],call_VA=hex(va),call_ROM=hex(at)))
    source=(B/'conker/src/game/generated_17CAF0.c').read_text();assert 's32 func_1514FF44(u8 *arg0, s32 arg1, s32 arg2, u8 arg3, s32 arg4) {\n    return 0;\n}'in source
    assert words[0]==0x27bdff48 and len(words)==141
    q=dict(passed=True,inventory_only=True,function='func_1514FF44',raw_production_is_zero_return_placeholder=True,retail_words=141,frame=184,body_VA=['0x1514FF44','0x15150178'],ROM=['0x17D3F4','0x17D628'],direct_JAL_sites=parents,aligned_pointer_ROM_offsets=[hex(v)for v in pointers],root_calls=calls,captured_windows=captures,existing_provisional_API='s32(u8 *,s32,s32,u8,s32)',fourth_argument_low_byte_captured_before_calls=True,fifth_argument_loaded_from_original_entrySP16=True,original_spill_at_entrySP12_preserves_full_fourth_word=True,original_runtime_stack_vector_SP=168,complete_parent_return_liveness_and_actual_provider_extents_pending=True,source_installed=False,candidate_compiles=0,matching_credit=0,Claude_calls_attempted=0,goal_status='active')
    path.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
