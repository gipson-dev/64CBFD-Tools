"""Freeze original text-clamp call sites, cosine provider and literal inputs."""
from pathlib import Path
import csv,hashlib,json,re,struct,sys
from tools.experiments.game_text_coordinate_clamp_1516d0cc_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
FN='func_1516D0CC';ENTRY=0x1516d0cc;PARENT=0x1516cc58;COS=0x15047c00;DELTA=0x15000000-0x2d4b0
def occurrences(blob,needle):
    at=0;out=[]
    while True:
        at=blob.find(needle,at)
        if at<0:return out
        if at%4==0:out.append(at)
        at+=1
def main():
    assert json.loads((O/'anchor.json').read_bytes())['passed']and not(O/'interfaces-v2.json').exists()
    rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();layout={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())}
    out=O/'interfaces-v2';assert not out.exists();out.mkdir();programs={};windows={}
    for name in(FN,'func_1516CC58','cosf'):
        row=layout[name];start,end=int(row['address'],0),int(row['end'],0);delta=0x10000000 if row['section']=='init'else DELTA
        blob=rom[start-delta:end-delta];assert len(blob)==end-start;(out/(name+'.bin')).write_bytes(blob);at=elf_slot_offset(image,start,len(blob));programs[name]=struct.unpack('>'+str(len(blob)//4)+'I',blob)
        windows[name]=dict(entry=hex(start),ROM=hex(start-delta),words=len(blob)//4,SHA256=hashlib.sha256(blob).hexdigest(),production_literal_retail=image[at:at+len(blob)]==blob)
    assert(out/(FN+'.bin')).read_bytes()==(O/'original-target.bin').read_bytes()
    root=CFG(programs[FN],ENTRY);parent=CFG(programs['func_1516CC58'],PARENT)
    assert [v['target']for v in root.calls.values()]==[COS]
    sites=[i for i,c in parent.calls.items()if c['target']==ENTRY];assert [PARENT+4*i for i in sites]==[0x1516cd64,0x1516cef8],sites
    pointers=occurrences(rom,ENTRY.to_bytes(4,'big'));jals=occurrences(rom,(0xc000000|((ENTRY>>2)&0x3ffffff)).to_bytes(4,'big'))
    assert not pointers and jals==[0x19a214,0x19a3a8],(pointers,jals)
    at=elf_slot_offset(image,0x800a6de4,8);pool=image[at:at+8];(out/'two-clamp-constants.bin').write_bytes(pool)
    reachable={n[1]for n in root.edges if n[0]in('i','d')}
    # The decoder retains the unsigned-conversion negative arms in its CFG.
    # Their actual u16 range proof is a separate qualification, still pending.
    rows=[]
    for i,c in sorted(parent.calls.items()):rows.append(dict(index=i,site=hex(PARENT+4*i),target=hex(c['target'])if c['target']is not None else None))
    p=O/'interfaces-v2.json'
    result=dict(passed=True,inventory_only=True,provisional_API='void(record *, f32 *x, f32 *y, unused A3 argument), pending caller/argument lifetime proof',windows=windows,root_calls=[dict(site=hex(ENTRY+4*i),target=hex(c['target']))for i,c in root.calls.items()],parent_calls=rows,actual_root_call_sites=[hex(PARENT+4*i)for i in sites],whole_ROM_JALs=list(map(hex,jals)),whole_ROM_aligned_pointers=[],pool=dict(address='0x800A6DE4',words=list(struct.unpack('>2I',pool)),SHA256=hashlib.sha256(pool).hexdigest()),CFG_reachable_words=len(reachable),structurally_unreachable_retained_word_indices=sorted(set(range(133))-reachable),u16_negative_conversion_arm_range_proof_pending=True,runtime_inputs=['u16 fields at D_80090562 and D_80090582','D_800BE628 viewport pointer and float bounds at +0x24/+0x28/+0x2C/+0x30','record scale/width/height/angle at +0x28/+0x38/+0x3C/+0x58','output x/y pointers and permitted same-type aliases'],source_installed=False,matching_credit=0,next_candidate_compiled=False,goal_status='active')
    p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
