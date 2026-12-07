"""Inventory original body/slot, direct caller, sampling helpers and constructor ABI."""
from pathlib import Path
import csv,hashlib,json,re,struct,sys
from tools.experiments.game_random_angle_dispatch_1514c858_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
FN='func_1514C858';ENTRY=0x1514c858;DELTA=0x15000000-0x2d4b0
def occurrences(blob,needle):
    at=0;out=[]
    while True:
        at=blob.find(needle,at)
        if at<0:return out
        if at%4==0:out.append(at)
        at+=1
def main():
    assert json.loads((O/'anchor.json').read_bytes())['passed']and not(O/'interfaces-v3.json').exists()
    rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes()
    layout={q['function']:q for q in csv.DictReader((B/'conker/retail_layout.us.txt').open())};by_address={int(q['address'],0):name for name,q in layout.items()}
    out=O/'interfaces-v3';assert not out.exists();out.mkdir();windows={};programs={}
    def capture(name):
        if name in windows:return
        if name not in layout:
            assert name=='func_150ADA20'
            source=(B/'conker/asm/nonmatchings/game_DAE50/func_150ADA20.s').read_text()
            rows=re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',source)
            assert len(rows)==18 and int(rows[0][1],16)==0x150ada20 and int(rows[-1][1],16)==0x150ada64
            start,end,delta=0x150ada20,0x150ada68,DELTA;blob=rom[start-delta:end-delta]
            assert blob==b''.join(bytes.fromhex(r[2])for r in rows);slot_words=18
        else:
            row=layout[name];assert row['section']in('init','game');start,end=int(row['address'],0),int(row['end'],0)
            delta=0x10000000 if row['section']=='init'else DELTA;blob=rom[start-delta:end-delta];slot_words=len(blob)//4
        if name==FN:
            original=(O/'original-target.bin').read_bytes();assert blob[:len(original)]==original and blob[len(original):]==bytes(12);blob=original
        (out/(name+'.bin')).write_bytes(blob);programs[name]=struct.unpack('>'+str(len(blob)//4)+'I',blob)
        at=elf_slot_offset(image,start,len(blob));windows[name]=dict(entry=hex(start),ROM=hex(start-delta),body_packet_words=len(blob)//4,layout_slot_words=slot_words,
            SHA256=hashlib.sha256(blob).hexdigest(),production_literal_retail=image[at:at+len(blob)]==blob)
    capture(FN);assert len(programs[FN])==135 and windows[FN]['layout_slot_words']==138
    root=CFG(programs[FN],ENTRY);reachable={q[1]for q in root.edges if q[0]in('i','d')}
    jals=occurrences(rom,(0xc000000|((ENTRY>>2)&0x3ffffff)).to_bytes(4,'big'));pointers=occurrences(rom,ENTRY.to_bytes(4,'big'));sites=[]
    for at in jals:
        owners=[]
        for name,row in layout.items():
            if row['section']not in('init','game'):continue
            delta=0x10000000 if row['section']=='init'else DELTA;start,end=int(row['address'],0)-delta,int(row['end'],0)-delta
            if start<=at<end:
                capture(name);i=(at-start)//4;entry=int(row['address'],0);cfg=CFG(programs[name],entry)
                owners.append(dict(function=name,index=i,VA=hex(entry+4*i),decoded_target=hex(cfg.calls[i]['target'])if i in cfg.calls else None))
        sites.append(dict(ROM=hex(at),owners=owners))
    for target in{v['target']for v in root.calls.values()}-{None}:capture(by_address.get(target,'func_'+f'{target:08X}'))
    text=(B/'conker/asm/data/22EF80.rodata.s').read_text();a=text.index('dlabel D_8008AA00\n');b=text.index('enddlabel D_8008AA00',a)
    rows=re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',text[a:b]);assert len(rows)==28
    table=b''.join(bytes.fromhex(q[2])for q in rows);assert table==rom[0x22f4c0:0x22f530]
    at=elf_slot_offset(image,0x8008aa00,len(table));assert image[at:at+len(table)]==table;(out/'constructor-table.bin').write_bytes(table)
    providers=[]
    for i,value in enumerate(struct.unpack('>28I',table)):
        if value:
            name=by_address[value];capture(name);providers.append(dict(slot=i,function=name,entry=hex(value),production_literal_retail=windows[name]['production_literal_retail']))
    source=(B/'conker/src/game/generated_E0F60.c').read_text();prototypes=[line.strip()for line in source.splitlines()if 'void func_1514C858('in line];assert len(prototypes)==1
    assert 's16 angle; } EffectPosition150B3AB0;'in source and'position.angle = (*(u16 *)(actor + 0x7A) >> 8) + 0x40;'in source
    assert 'f32 originX,f32 originY,f32 originZ,s32 angle,s32 start,f32 radius,'in source
    owner=(B/'conker/src/game/generated_176A00.c').read_text();typedef=next(line for line in owner.splitlines()if line.startswith('typedef s32 (*RadialCallback176A00)'))
    reads=[]
    for i,w in enumerate(programs[FN]):
        off=((w&65535)^32768)-32768
        if w>>21&31==29 and w>>26 in(32,33,35,36,37,49,53)and off>=216:reads.append(dict(index=i,opcode=w>>26,entry_SP_offset=off-216,word=(off-216)//4,byte=(off-216)%4))
    q=dict(passed=True,inventory_only=True,function=FN,body_words=135,layout_slot_words=138,trailing_alignment_zero_words=3,frame=216,
           windows=windows,root_calls=[dict(index=i,site=hex(ENTRY+4*i),target=hex(v['target'])if v['target']is not None else None)for i,v in root.calls.items()],
           whole_ROM_JALs=sites,whole_ROM_aligned_pointers=list(map(hex,pointers)),CFG_reachable_body_words=len(reachable),
           structurally_unreachable_body_words=sorted(set(range(135))-reachable),constructor_table=dict(address='0x8008AA00',ROM='0x22F4C0',words=28,non_null_entries=len(providers),SHA256=hashlib.sha256(table).hexdigest()),
           constructors=providers,handwritten_RNG_entry_words=18,RNG_has_no_separate_retail_layout_row=True,RNG_is_original_retained_assembly_without_C_matching_credit=True,existing_C_prototype=prototypes[0],existing_table_typedef=typedef,original_incoming_stack_reads=reads,
           sole_visible_C_caller='func_150B3AB0',visible_C_caller_selector=8,visible_C_caller_angle_range_before_transform=[64,319],visible_C_caller_count_range=[40,70],
           selected_constructor_150B3C0C_uses_s32_angle_and_start_formals=True,
           ABI_risk='Existing radial typedef narrows constructor words8/9 to u8. Original random dispatcher forwards a signed16 start word; valid visible caller angles include256..319. Preserve the original full argument word and qualify any wider callback type without changing matched owner neighbors.',
           pending=['full original caller GP/FP liveness and all13 root formals','prove actual transform output extent and signed angle lifetime','qualify signed16 inclusive span and unsigned DIVU, including zero-span break','qualify sine/RNG/constructor clobbers and all15 original callback words','qualify both trailing alignment and function symbol size before owner compilation'],
           source_installed=False,matching_credit=0,next_candidate_compiled=False,goal_status='active')
    (O/'interfaces-v3.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('windows','constructors','original_incoming_stack_reads')}),flush=True)
if __name__=='__main__':main()
