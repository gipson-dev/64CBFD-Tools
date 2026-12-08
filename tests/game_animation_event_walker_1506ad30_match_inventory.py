"""Inventory the actor updater, every original direct caller and its full owner."""
from pathlib import Path
import csv,hashlib,json,re,struct,subprocess,sys
from tools.experiments.game_animation_event_walker_1506ad30_match import *
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
from tools.pad_generated_object import parse_object
ENTRY=0x1506AD30;FN='func_1506AD30';DELTA=0x15000000-0x2D4B0
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def locations(blob,word):
    needle=word.to_bytes(4,'big');at=0;out=[]
    while True:
        at=blob.find(needle,at)
        if at<0:return out
        if not at%4:out.append(at)
        at+=1

def main():
    dest=O/'inventory-v1.json';assert not dest.exists();anchor=json.loads((O/'anchor.json').read_bytes());assert anchor['passed']and anchor['candidate_compiles']==0
    pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];rom=(R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    image=(B/'conker/build/conker.us.elf').read_bytes()
    for n in('conker/src/game_981E0.c','conker/asm/nonmatchings/game_981E0/func_1506AD30.s','conker/build/conker.us.elf','conker/retail_word_patches.us.csv'):
        assert sha(R/n)==sha(B/n)==pins[n],n
    rows=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));byaddr={int(r['address'],0):r for r in rows}
    original=(O/'original-target.bin').read_bytes();words=struct.unpack('>145I',original);assert words[0]==0x27BDFFB0 and original==rom[0x981E0:0x98424]
    cfg=CFG(words,ENTRY);folder=O/'inventory-v1';assert not folder.exists();folder.mkdir();captures={}
    def capture(row):
        name=row['function']
        if name in captures:return
        start,end=int(row['address'],0),int(row['end'],0);delta=0x10000000 if row['section']=='init'else DELTA
        blob=rom[start-delta:end-delta];assert len(blob)==end-start;p=folder/(name+'.bin');p.write_bytes(blob)
        at=elf_slot_offset(image,start,len(blob));captures[name]=dict(entry=hex(start),end=hex(end),words=len(blob)//4,SHA256=sha(p),production_literal_retail=image[at:at+len(blob)]==blob)
        (folder/(name+'.disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-D','-b','binary','-m','mips:4000','-EB','--adjust-vma='+hex(start),str(p)],text=True))
    capture(byaddr[ENTRY]);calls=[];unresolved=[]
    for index,call in cfg.calls.items():
        target=call['target']
        if target in byaddr:capture(byaddr[target]);name=byaddr[target]['function']
        else:name=None;unresolved.append(dict(index=index,target=hex(target)if target is not None else None))
        calls.append(dict(index=index,VA=hex(ENTRY+4*index),target=hex(target)if target is not None else None,name=name))
    sites=locations(rom,0x0C000000|((ENTRY>>2)&0x3FFFFFF));tails=locations(rom,0x08000000|((ENTRY>>2)&0x3FFFFFF));pointers=locations(rom,ENTRY)
    parents=[];unowned=[]
    for at in sites+tails:
        va=at+DELTA;owners=[r for r in rows if r['section']=='game'and int(r['address'],0)<=va<int(r['end'],0)]
        if len(owners)!=1:unowned.append(dict(ROM=hex(at),VA=hex(va),owners=len(owners)));continue
        row=owners[0];capture(row);parents.append(dict(function=row['function'],call_VA=hex(va),call_ROM=hex(at),kind='JAL'if at in sites else'J'))
    assert parents
    source='conker/src/game_981E0.c';owner=byaddr[ENTRY]['filename'];obj=B/'conker/build/src/game_981E0.c.o'
    data,refs=payload(obj,FN);_,functions,_=parse_object(obj);assert len(data)==12 and not refs
    guards=[r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').open())if r['filename']==owner]
    text=(B/'conker/asm/nonmatchings/game_981E0/func_1506AD30.s').read_text()
    result=dict(passed=True,inventory_only=True,function=FN,owner=owner,source=source,retail_words=145,slot_words=145,frame=80,
      VA=['0x1506AD30','0x1506AF74'],ROM=['0x981E0','0x98424'],existing_placeholder_words=3,
      observed_first_float_from_GP5=words[4]==0x4485A000,observed_third_word_narrowed_to_u8=words[5]==0x30D000FF,
      formal_third_parameter_type_not_inferred_from_mask=True,float_result_and_all_caller_liveness_pending=True,
      direct_call_sites=parents,unowned_encoded_call_candidates=unowned,aligned_pointer_ROM_offsets=[hex(p)for p in pointers],root_calls=calls,unresolved_direct_or_indirect_boundaries=unresolved,
      captured_windows=captures,owner_functions={n:v['size']//4 for n,v in functions.items()},existing_owner_guard_rows=len(guards),
      previous_provider_mock_does_not_qualify_original_body=True,all_caller_ABIs_full_owner_and_return_qualification_pending=True,
      candidate_compiles=0,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('captured_windows','owner_functions')}),flush=True)
if __name__=='__main__':main()
