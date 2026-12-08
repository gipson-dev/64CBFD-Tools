"""Inventory the complete original actor-placement routine, callers and owner."""
from pathlib import Path
import csv,hashlib,json,re,struct,subprocess,sys
from tools.experiments.game_actor_placement_15085430_match import *
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
from tools.pad_generated_object import parse_object
ENTRY=0x15085430;FN='func_15085430';DELTA=0x15000000-0x2D4B0
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def locations(blob,word):
    needle=word.to_bytes(4,'big');at=0;out=[]
    while True:
        at=blob.find(needle,at)
        if at<0:return out
        if not at%4:out.append(at)
        at+=1
def main():
    dest=O/'inventory-v1.json';assert not dest.exists()
    anchor=json.loads((O/'anchor.json').read_bytes());assert anchor['passed']and anchor['candidate_compiles']==0
    pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];rom=(R/'conker/conker.us.bin').read_bytes()
    assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    image=(B/'conker/build/conker.us.elf').read_bytes()
    for n in('conker/src/game/generated_B21B0.c','conker/asm/B21B0.s','conker/build/conker.us.elf','conker/retail_word_patches.us.csv'):
        assert sha(B/n)==pins[n] and sha(R/n)in MANIFEST['live_inputs'][n]
    rows=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));byaddr={int(r['address'],0):r for r in rows}
    original=(O/'original-target.bin').read_bytes();words=struct.unpack('>184I',original);assert words[0]==0x27BDFF80
    assert original==rom[0xB28E0:0xB2BC0];cfg=CFG(words,ENTRY)
    folder=O/'inventory-v1';assert not folder.exists();folder.mkdir();captures={}
    def capture(row):
        name=row['function']
        if name in captures:return
        start,end=int(row['address'],0),int(row['end'],0);delta=0x10000000 if row['section']=='init'else DELTA
        blob=rom[start-delta:end-delta];assert len(blob)==end-start;p=folder/(name+'.bin');p.write_bytes(blob)
        at=elf_slot_offset(image,start,len(blob));captures[name]=dict(entry=hex(start),end=hex(end),words=len(blob)//4,
          SHA256=sha(p),production_literal_retail=image[at:at+len(blob)]==blob)
        (folder/(name+'.disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-D','-b','binary','-m','mips:4000','-EB','--adjust-vma='+hex(start),str(p)],text=True))
    capture(byaddr[ENTRY]);calls=[]
    for index,call in cfg.calls.items():
        target=call['target'];assert target in byaddr;capture(byaddr[target]);calls.append(dict(index=index,VA=hex(ENTRY+4*index),target=hex(target),name=byaddr[target]['function']))
    sites=locations(rom,0x0C000000|((ENTRY>>2)&0x3FFFFFF));tails=locations(rom,0x08000000|((ENTRY>>2)&0x3FFFFFF))
    pointers=locations(rom,ENTRY);parents=[]
    for at in sites+tails:
        va=at+DELTA;owners=[r for r in rows if r['section']=='game'and int(r['address'],0)<=va<int(r['end'],0)]
        assert len(owners)==1;row=owners[0];capture(row);parents.append(dict(function=row['function'],call_VA=hex(va),call_ROM=hex(at),kind='JAL'if at in sites else'J'))
    assert parents
    owner=byaddr[ENTRY]['filename'];source='conker/src/game/generated_B21B0.c';obj=B/'conker/build/src/game/generated_B21B0.c.o'
    data,refs=payload(obj,FN);_,functions,_=parse_object(obj);assert len(data)==12 and not refs
    guards=[r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').open())if r['filename']==owner]
    result=dict(passed=True,inventory_only=True,function=FN,owner=owner,source=source,retail_words=184,slot_words=184,frame=128,
      VA=['0x15085430','0x15085710'],ROM=['0xB28E0','0xB2BC0'],existing_placeholder_words=3,
      direct_call_sites=parents,aligned_pointer_ROM_offsets=[hex(p)for p in pointers],root_calls=calls,captured_windows=captures,
      owner_functions={n:v['size']//4 for n,v in functions.items()},existing_owner_guard_rows=len(guards),
      root_as_previous_parent_executed=True,own_caller_return_ABI_full_owner_and_source_qualification_pending=True,
      candidate_compiles=0,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('captured_windows','owner_functions')}),flush=True)
if __name__=='__main__':main()
