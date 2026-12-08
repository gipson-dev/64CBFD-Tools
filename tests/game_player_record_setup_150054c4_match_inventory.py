"""Capture the original initializer, every direct caller and each direct provider."""
from pathlib import Path
import csv,hashlib,json,re,struct,subprocess,sys
from tools.experiments.game_player_record_setup_150054c4_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.pad_generated_object import parse_object
ENTRY=0x150054C4;DELTA=0x15000000-0x2D4B0;FN='func_150054C4'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def locations(blob,word):
    needle=word.to_bytes(4,'big');at=0;out=[]
    while True:
        at=blob.find(needle,at)
        if at<0:return out
        if not at%4:out.append(at)
        at+=1

def root_inventory():
    out=O/'inventory-v1.json';assert not out.exists()
    anchor=json.loads((O/'anchor.json').read_bytes());assert anchor['passed']and not anchor['candidate_compiles']if 'candidate_compiles'in anchor else anchor['passed']
    pins=json.loads((B/'fingerprints.json').read_bytes())['inputs']
    rom=(R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    image=(B/'conker/build/conker.us.elf').read_bytes()
    for n in ('conker/src/game_32740.c','conker/build/conker.us.elf','conker/retail_word_patches.us.csv'):
        assert sha(B/n)==pins[n] and sha(R/n) in MANIFEST['live_inputs'][n]
    rows=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()))
    byname={r['function']:r for r in rows};byaddr={int(r['address'],0):r for r in rows}
    original=(O/'original-target.bin').read_bytes();ws=struct.unpack('>213I',original)
    assert ws[0]==0x27BDFFD8 and original==rom[0x32974:0x32CC8]
    cfg=CFG(ws,ENTRY);folder=O/'inventory-v1';assert not folder.exists();folder.mkdir()
    captures={}
    def capture(row):
        name=row['function']
        if name in captures:return
        start,end=int(row['address'],0),int(row['end'],0)
        assert row['section']in('game','init')
        delta=0x10000000 if row['section']=='init'else DELTA
        blob=rom[start-delta:end-delta];assert len(blob)==end-start
        path=folder/(name+'.bin');path.write_bytes(blob)
        at=elf_slot_offset(image,start,len(blob))
        captures[name]=dict(entry=hex(start),end=hex(end),words=len(blob)//4,SHA256=sha(path),
            production_literal_retail=image[at:at+len(blob)]==blob)
        disasm=subprocess.check_output(['mips-linux-gnu-objdump','-D','-b','binary','-m','mips:4000',
            '-EB','--adjust-vma='+hex(start),str(path)],text=True)
        (folder/(name+'.disasm.txt')).write_text(disasm)
    capture(byname[FN]);calls=[]
    for index,row in cfg.calls.items():
        target=row['target'];owner=byaddr.get(target);assert owner is not None
        capture(owner)
        calls.append(dict(index=index,VA=hex(ENTRY+4*index),target=hex(target),name=owner['function']))
    assert len(calls)==11
    sites=locations(rom,0x0C000000|((ENTRY>>2)&0x3FFFFFF))
    tails=locations(rom,0x08000000|((ENTRY>>2)&0x3FFFFFF))
    pointers=locations(rom,ENTRY);parents=[]
    for at in sites+tails:
        va=at+DELTA
        owners=[r for r in rows if r['section']=='game'and int(r['address'],0)<=va<int(r['end'],0)]
        assert len(owners)==1
        row=owners[0];capture(row)
        parents.append(dict(function=row['function'],call_VA=hex(va),call_ROM=hex(at),kind='JAL'if at in sites else'J'))
    assert {r['function']for r in parents}=={'func_15005290','func_1507D1D8'}
    capture(byname['func_15181DC8'])
    source=(B/'conker/src/game_32740.c').read_text()
    assert 's32 func_150054C4(struct108 *arg0, u32 arg1, s16 arg2, s32 arg3) {\n    return 0;\n}'in source
    obj=B/'conker/build/src/game_32740.c.o'
    data,refs=payload(obj,FN);_,functions,_=parse_object(obj)
    result=dict(passed=True,inventory_only=True,function=FN,owner='game_32740',retail_words=213,frame=40,
        VA=['0x150054C4','0x15005818'],ROM=['0x32974','0x32CC8'],
        existing_placeholder_words=len(data)//4,existing_placeholder_relocations=refs,
        direct_call_sites=parents,aligned_pointer_ROM_offsets=[hex(v)for v in pointers],
        root_calls=calls,captured_windows=captures,owner_functions=len(functions),
        existing_typed_interface='s32(struct108 *,u32,s16,s32)',
        source_reference_inventory_pending=True,complete_caller_return_and_provider_ABI_pending=True,
        input_extents_and_float_contract_pending=True,compiler_profile_pending=True,
        source_installed=False,candidate_compiles=0,matching_credit=0,Claude_calls_attempted=0,goal_status='active')
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)

"""Resolve and preserve every defined original callback; do not guess its ABI."""
from pathlib import Path
import csv,hashlib,json,struct,subprocess,sys
from tools.experiments.game_player_record_setup_150054c4_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def callback_inventory():
    dest=O/'callbacks-v5.json';assert not dest.exists()
    assert json.loads((O/'inventory-v1.json').read_bytes())['passed']
    rows=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()))
    byaddr={int(r['address'],0):r for r in rows}
    rom=(R/'conker/conker.us.bin').read_bytes()
    assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    image=(B/'conker/build/conker.us.elf').read_bytes()
    table=rom[0x227600:0x227674]
    at=elf_slot_offset(image,0x80082B40,len(table));assert image[at:at+len(table)]==table
    pointers=struct.unpack('>29I',table)
    assert pointers[0]==pointers[27]==0 and pointers[28]==0xFF000000
    folder=O/'callbacks-v5';assert not folder.exists();folder.mkdir()
    (folder/'callback-table29.bin').write_bytes(table)
    callbacks=[];nested={}
    for index,target in enumerate(pointers[1:27],1):
        row=byaddr[target];assert row['section']=='game'
        end=int(row['end'],0);offset=target-(0x15000000-0x2D4B0)
        blob=rom[offset:offset+end-target];name=row['function']
        cfg=CFG(struct.unpack('>'+str(len(blob)//4)+'I',blob),target)
        path=folder/(name+'.bin');path.write_bytes(blob)
        (folder/(name+'.disasm.txt')).write_text(subprocess.check_output(
            ['mips-linux-gnu-objdump','-D','-b','binary','-m','mips:4000','-EB',
             '--adjust-vma='+hex(target),str(path)],text=True))
        calls=[]
        for site,call in cfg.calls.items():
            callee=call['target'];owner=byaddr.get(callee)
            calls.append(dict(index=site,target=hex(callee)if callee is not None else None,
                name=owner['function']if owner else None))
            nested[hex(callee)if callee is not None else 'indirect']=owner['function']if owner else None
        callbacks.append(dict(index=index,function=name,entry=hex(target),words=len(blob)//4,
            SHA256=hashlib.sha256(blob).hexdigest(),calls=calls))
    result=dict(passed=True,inventory_only=True,table_address='0x80082B40',callback_indices=[1,26],
        zero_selector_skips_callback=True,defined_callbacks=26,trailing_null_index=27,
        sentinel_index=28,valid_dispatch_domain='selector zero or a defined nonnull callback index1..26',
        callbacks=callbacks,nested_provider_targets=nested,
        complete_callback_and_provider_ABI_pending=True,source_installed=False,candidate_compiles=0,
        matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)

def main():
    root_inventory();callback_inventory()
