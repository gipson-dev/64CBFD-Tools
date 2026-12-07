"""Pin the original ring-update callback, parent and event-provider interfaces."""
from pathlib import Path
import csv,hashlib,json,re,struct,sys
from tools.experiments.game_ring_player_reaction_150c9bdc_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,SAVED
from tools.tests.game_mesh_centroid_rotation_151196d4_match_fp_support import fp_rw
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
ENTRY=0x150c9bdc;PARENT=0x150c8a68;EVENT=0x1505d024;DELTA=0x15000000-0x2d4b0
VOLATILE={1,2,3,*range(4,16),24,25,31}
def occurrences(blob,needle):
    at=0;out=[]
    while True:
        at=blob.find(needle,at)
        if at<0:return out
        if at%4==0:out.append(at)
        at+=1
def main():
    assert not(O/'interfaces-v2.json').exists();assert json.loads((O/'anchor.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();layout={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())}
    out=O/'interfaces-v2';assert not out.exists();out.mkdir();windows={};programs={}
    for name in('func_150C9BDC','func_150C8A68','func_1505D024'):
        row=layout[name];start,end=int(row['address'],0),int(row['end'],0);data=rom[start-DELTA:end-DELTA];assert len(data)==end-start
        (out/(name+'.bin')).write_bytes(data);programs[name]=tuple(struct.unpack('>'+str(len(data)//4)+'I',data));at=elf_slot_offset(image,start,len(data))
        windows[name]=dict(entry=hex(start),ROM=hex(start-DELTA),words=len(data)//4,sha256=hashlib.sha256(data).hexdigest(),production_literal_retail=image[at:at+len(data)]==data)
    assert windows['func_150C8A68']['production_literal_retail']and windows['func_1505D024']['production_literal_retail']
    assert(out/'func_150C9BDC.bin').read_bytes()==(O/'original-target.bin').read_bytes()
    pointers=occurrences(rom,ENTRY.to_bytes(4,'big'));jals=occurrences(rom,(0xc000000|((ENTRY>>2)&0x3ffffff)).to_bytes(4,'big'));assert pointers==[0x22d324]and not jals,(pointers,jals)
    table=rom[0x22d318:0x22d330];at=elf_slot_offset(image,0x80088858,len(table));assert image[at:at+len(table)]==table
    (out/'callback-tables.bin').write_bytes(table)
    root=CFG(programs['func_150C9BDC'],ENTRY);summaries={EVENT:dict(reads=sorted(SAVED|{4,5,6,7,29,31}),writes=sorted(VOLATILE))};incoming=root.incoming_summary(summaries)
    assert set(incoming['reads'])<=SAVED|{4,5,29,31},incoming
    parent=CFG(programs['func_150C8A68'],PARENT);calls=[]
    for i,c in parent.calls.items():calls.append(dict(index=i,pc=hex(PARENT+4*i),target=hex(c['target'])if c['target']is not None else None,register=c.get('register')))
    text=(B/'conker/asm/F5800.s').read_text();a=text.index('glabel func_150C8A68\n');b=text.index('endlabel func_150C8A68',a);(out/'original-parent.s').write_text(text[a:b]+'endlabel func_150C8A68\n')
    result=dict(passed=True,provisional_API='void(RingUpdate150C8A68 *owner, f32 previousRadius)',second_argument_home_only=True,callback_table='D_80088864[0]',callback_pointer_VA='0x80088864',callback_pointer_ROM='0x22D324',callback_tables_SHA256=hashlib.sha256(table).hexdigest(),pointers=pointers,JALs=jals,windows=windows,root_incoming_GPR_summary=incoming,original_parent_calls=calls,parent_words=len(programs['func_150C8A68']),next_steps=['Resolve each original parent indirect-call contract and all volatile return liveness','Recover semantic player scan, respecting unused float argument home and 25-player boundary','Audit F5800 complete raw pool and existing ring checker before both padders'],source_installed=False,matching_credit=0)
    (O/'interfaces-v2.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
