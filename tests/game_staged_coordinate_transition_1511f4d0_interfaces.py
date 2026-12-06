"""Original registry, installer, dispatcher and full post-callback GPR liveness."""
from tools.experiments.game_staged_coordinate_transition_1511f4d0_match import *
import csv
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,SAVED
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

def main():
    out=O/'interfaces-v20';out.mkdir(exist_ok=True);image=(B/'conker/build/conker.us.elf').read_bytes();rom=(R/'conker/conker.us.bin').read_bytes();layout={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())};windows={};cfgs={}
    for fn in(FN,'func_15113E54','func_1509E900'):
        row=layout[fn];entry,end=int(row['address'],0),int(row['end'],0);master=B/('conker/asm/'+row['filename'].removeprefix('generated_').removeprefix('game_')+'.s');text=master.read_text();a=text.index('glabel '+fn+'\n');b=text.index('endlabel '+fn,a)+len('endlabel '+fn);snippet=text[a:b]+'\n';rows=list(re.finditer(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',snippet));blob=struct.pack('>'+str(len(rows))+'I',*(int(m[3],16)for m in rows));offset=int(rows[0][1],16);assert len(blob)==end-entry and rom[offset:offset+len(blob)]==blob
        (out/(fn+'.s')).write_text(snippet);(out/(fn+'.bin')).write_bytes(blob);at=elf_slot_offset(image,entry,len(blob))
        if fn!='func_1509E900':cfgs[fn]=CFG(struct.unpack('>'+str(len(blob)//4)+'I',blob),entry)
        windows[fn]=dict(entry=hex(entry),ROM=hex(offset),words=len(blob)//4,sha256=sha(out/(fn+'.bin')),current_slot_literal_retail=image[at:at+len(blob)]==blob)
    assert not cfgs[FN].calls
    root=cfgs['func_15113E54'];live,passes=root.liveness({None:dict(reads=sorted(SAVED|{4,31}),writes=[])});sites=[]
    for i,c in root.calls.items():
        assert c['target']is None;demand=live[('i',i+2)];assert demand<=SAVED|{31};sites.append(dict(call=hex(root.entry+4*i),return_live_GPRs=sorted(demand),volatile_return_registers_unread=True))
    va=0x80088f90;at=elf_slot_offset(image,va,12);registry=image[at:at+12];assert struct.unpack('>3I',registry)==(ENTRY,0,0)and rom[0x22da50:0x22da5c]==registry
    (out/'callback-record.bin').write_bytes(registry)
    hits=[i for i in range(0,len(rom)-3,4)if rom[i:i+4]==struct.pack('>I',ENTRY)];assert hits==[0x22da50],hits
    formal=json.loads((O/'closed-progress-proof-v14.json').read_bytes());reachable=set(formal['original_covered_words']);static=cfgs[FN].incoming_summary({})
    constant_guard_words=sorted(set(static['reachable_words'])-reachable);static_dead=sorted(set(range(166))-set(static['reachable_words']))
    assert static_dead==[11]and constant_guard_words==[105,109,110,111,123,127,128,129,143,147,148,149]
    row=dict(function=FN,windows=windows,registry='D_80088C90[64]',registry_stride=12,registry_address=hex(va),registry_ROM='0x22da50',unique_aligned_callback_pointer_in_ROM=True,callback_slot_offset=0x38,argument='A0, four consecutive 0xA0-byte records',source_signature='void func_1511F4D0(u8 *record)',no_direct_calls_or_nested_providers=True,caller='func_15113E54',caller_words=127,full_CFG_post_call_liveness=True,caller_liveness_passes=passes,caller_sites=sites,leaf_GPR_inputs=static['reads'],static_dead_words=static_dead,division_guard_words_unreachable_for_literal_thirteen=constant_guard_words,all_166_words_preserved=True,source_installed=False,matching_credit=0)
    (O/'interfaces-qualification-v20.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
