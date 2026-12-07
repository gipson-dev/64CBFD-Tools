"""Inventory the original effect packet and all indirect parent boundaries."""
from pathlib import Path
import csv,hashlib,json,re,struct,sys
from tools.experiments.game_owner_packet_1514eecc_match import *
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,SAVED
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
FN='func_1514EECC';ENTRY=0x1514eecc;DELTA=0x15000000-0x2d4b0;PARENT=0x1514d15c;TABLE=0x8008aa70
VOLATILE={1,2,3,*range(4,16),24,25,31}
def occurrences(blob,needle):
    start=0;values=[]
    while True:
        at=blob.find(needle,start)
        if at<0:return values
        if not at%4:values.append(at)
        start=at+1
def main():
    assert not(O/'interfaces-v2.json').exists()and json.loads((O/'anchor.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();layout={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())};by_address={int(r['address'],0):n for n,r in layout.items()}
    syms={n:r[1]for _,n,r,_ in symbol_rows(image)if n};assert syms['D_8008AA70']==TABLE and syms['D_8008AB58']==TABLE+232
    out=O/'interfaces-v2';assert not out.exists();out.mkdir();windows={};programs={}
    def capture(name):
        if name in windows:return
        row=layout[name];assert row['section']=='game';start,end=int(row['address'],0),int(row['end'],0);blob=rom[start-DELTA:end-DELTA];at=elf_slot_offset(image,start,len(blob))
        (out/(name+'.bin')).write_bytes(blob);programs[name]=struct.unpack('>'+str(len(blob)//4)+'I',blob)
        windows[name]=dict(entry=hex(start),ROM=hex(start-DELTA),words=len(blob)//4,SHA256=hashlib.sha256(blob).hexdigest(),production_literal_retail=image[at:at+len(blob)]==blob)
    capture(FN);capture('func_1514D15C');root=CFG(programs[FN],ENTRY);parent=CFG(programs['func_1514D15C'],PARENT)
    assert len(programs[FN])==145 and programs[FN][0]==0x27bdfee0
    assert [(i,c['target'])for i,c in root.calls.items()]==[(26,0x15160a58),(30,0x1514ec1c),(139,0x15189ff0)]
    for call in root.calls.values():capture(by_address[call['target']])
    blob=rom[0x22f530:0x22f618];assert len(blob)==232;at=elf_slot_offset(image,TABLE,len(blob));assert image[at:at+232]==blob
    pointers=occurrences(rom,ENTRY.to_bytes(4,'big'));jals=occurrences(rom,(0xc000000|((ENTRY>>2)&0x3ffffff)).to_bytes(4,'big'));assert pointers==[0x22f5a0]and not jals
    values=struct.unpack('>58I',blob);assert values[28]==ENTRY;(out/'action-table-58-slots.bin').write_bytes(blob)
    indirect=[i for i,c in parent.calls.items()if c['target']is None];assert len(indirect)==4
    formals={0x15155fd4:{4},0x1516972c:{4},0x15155780:{4,5},0x1514ca80:{4,5,6,7}}
    contracts={t:dict(reads=sorted(SAVED|args|{29,31}),writes=sorted(VOLATILE))for t,args in formals.items()};fp={t:(set(),set())for t in formals}
    patched=CFG(programs['func_1514D15C'],PARENT)
    for i in indirect:patched.calls[i]['target']=ENTRY
    contracts[ENTRY]=dict(reads=sorted(SAVED|{4,29,31}),writes=sorted(VOLATILE));fp[ENTRY]=(set(),set())
    assert {c['target']for c in patched.calls.values()}<=set(contracts)
    gl,gpasses=patched.liveness(contracts);fl,fpasses=fp_liveness(patched,fp);boundaries=[]
    for i in indirect:
        post=('i',i+2);assert not(gl[post]&(VOLATILE-{31}))and not(fl[post]&set(range(20))),(i,gl[post],fl[post])
        boundaries.append(dict(index=i,VA=hex(PARENT+4*i),post_GP_live=sorted(gl[post]),post_FP_live=sorted(fl[post]),all_volatile_outputs_ignored=True))
    source=(B/'conker/src/game/generated_179F30.c').read_text();assert 'extern void (*D_8008AA70[])(u8 *);'in source
    q=dict(passed=True,inventory_only=True,function=FN,body_words=145,layout_words=145,frame=288,windows=windows,direct_JAL_sites=0,aligned_pointer_ROM_offsets=[hex(v)for v in pointers],table=dict(symbol='D_8008AA70',entry=hex(TABLE),slots_to_next_distinct_table=58,target_slot=28,entire232_bytes_literal_retail=True),original_parent='func_1514D15C',full_parent_words=len(programs['func_1514D15C']),full_parent_frame=65536-(programs['func_1514D15C'][0]&65535),indirect_boundaries=boundaries,GP_fixed_point_passes=gpasses,FP_fixed_point_passes=fpasses,existing_typed_table_API='void (*)(u8 *)',proposed_root_API='void func_1514EECC(u8 *owner)',root_last_provider_V0_reaches_return_but_parent_ignores_it=True,all_four_indirect_boundaries_liveness_checked=True,one_is_alias_D_8008AACC_and_three_use_action_table=True,precise_slot_selection_paths_and_connected_parent_execution_pending=True,escaped_stack_parameter_SP=196,escaped_stack_vectors_SP=104,record_extent_gap_and_semantic_C_gates_pending=True,source_installed=False,candidate_compiles=0,matching_credit=0)
    (O/'interfaces-v2.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
