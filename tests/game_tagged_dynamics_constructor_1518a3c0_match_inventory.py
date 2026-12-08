"""Read-only qualification of the next original routine, callers and owner."""
from pathlib import Path
import csv,hashlib,json,re,struct,sys
from tools.experiments.game_tagged_dynamics_constructor_1518a3c0_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.pad_generated_object import parse_object
ENTRY=0x1518a3c0;DELTA=0x15000000-0x2d4b0;FN='func_1518A3C0'
def locations(blob,word):
    needle=word.to_bytes(4,'big');at=0;out=[]
    while True:
        at=blob.find(needle,at)
        if at<0:return out
        if not at%4:out.append(at)
        at+=1
def main():
    path=O/'inventory-v6.json';assert not path.exists()and json.loads((O/'anchor.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];image=(B/'conker/build/conker.us.elf').read_bytes();rows=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));byname={r['function']:r for r in rows};byaddr={int(r['address'],0):r for r in rows}
    original=(O/'original-target.bin').read_bytes();ws=struct.unpack('>141I',original);assert ws[0]==0x27bdff50;cfg=CFG(ws,ENTRY)
    folder=O/'inventory-v6';assert not folder.exists();folder.mkdir();captures={}
    def capture(row):
        name=row['function']
        if name in captures:return
        start,end=int(row['address'],0),int(row['end'],0);delta=0x10000000 if row['section']=='init'else DELTA;blob=rom[start-delta:end-delta];at=elf_slot_offset(image,start,len(blob));(folder/(name+'.bin')).write_bytes(blob)
        captures[name]=dict(entry=hex(start),end=hex(end),words=len(blob)//4,SHA256=hashlib.sha256(blob).hexdigest(),production_literal_retail=image[at:at+len(blob)]==blob)
    capture(byname[FN]);calls=[]
    for index,row in cfg.calls.items():
        target=row['target'];owner=byaddr.get(target)
        if owner:capture(owner)
        calls.append(dict(index=index,VA=hex(ENTRY+4*index),target=hex(target)if target is not None else None,name=owner['function']if owner else None))
    sites=locations(rom,0xc000000|((ENTRY>>2)&0x3ffffff));tails=locations(rom,0x8000000|((ENTRY>>2)&0x3ffffff));pointers=locations(rom,ENTRY);parents=[]
    for at in sites+tails:
        va=at+DELTA;owners=[r for r in rows if r['section']=='game'and int(r['address'],0)<=va<int(r['end'],0)];assert len(owners)==1;row=owners[0];capture(row)
        parents.append(dict(function=row['function'],call_VA=hex(va),call_ROM=hex(at),kind='JAL'if at in sites else'J'))
    source=(B/'conker/src/game/generated_1B7870.c').read_text();assert 's32 func_1518A3C0() {\n    return 0;\n}'in source
    obj=B/'conker/build/src/game/generated_1B7870.c.o';data,refs=payload(obj,FN);_,functions,_=parse_object(obj);assert not refs and len(data)==12 and data==bytes.fromhex('0000102503e0000800000000')
    q=dict(passed=True,inventory_only=True,function=FN,owner='generated_1B7870',retail_words=141,frame=176,VA=['0x1518A3C0','0x1518A5F4'],ROM=['0x1B7870','0x1B7AA4'],existing_zero_return_placeholder_words=3,
           direct_call_sites=parents,aligned_pointer_ROM_offsets=[hex(v)for v in pointers],root_calls=calls,captured_windows=captures,owner_functions=len(functions),
           existing_typed_callers=['conker/src/game/generated_E7970.c','conker/src/game/generated_E4070.c'],root_float_third_word_captured_by_MTC1_index1=True,
           complete_caller_return_ABI_record_copy_extent_and_compiler_profile_pending=True,source_installed=False,candidate_compiles=0,matching_credit=0,Claude_calls_attempted=0,goal_status='active')
    path.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
