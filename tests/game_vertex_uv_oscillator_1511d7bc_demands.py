"""Fail-closed original-window callee demand census and actual caller liveness."""
from pathlib import Path
import csv,hashlib,json,re,struct
from tools.experiments import game_vertex_uv_oscillator_1511d7bc_match as p
from tools.tests.game_vertex_uv_oscillator_1511d7bc_static import CFG,ALL,SAVED
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def main():
    out=p.O/'demands-v31';assert not out.exists();out.mkdir();image=(p.B/'conker/build/conker.us.elf').read_bytes();rom=(p.R/'conker/conker.us.bin').read_bytes();layout={r['function']:r for r in csv.DictReader((p.B/'conker/retail_layout.us.txt').open())};byaddr={p.SYMBOLS[n]:n for n in layout if n in p.SYMBOLS};loaded={};summaries={};details={}
    def load(name):
        if name in loaded:return loaded[name]
        row=layout[name];entry,end=int(row['address'],0),int(row['end'],0);master=p.B/('conker/asm/'+row['filename'].removeprefix('generated_').removeprefix('game_')+'.s');at=elf_slot_offset(image,entry,end-entry)
        if master.exists():
            text=master.read_text();a=text.index('glabel '+name+'\n');b=text.index('endlabel '+name,a)+len('endlabel '+name);snippet=text[a:b]+'\n';rows=list(re.finditer(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',snippet));blob=struct.pack('>'+str(len(rows))+'I',*(int(m[3],16)for m in rows));offset=int(rows[0][1],16);assert len(blob)==end-entry and rom[offset:offset+len(blob)]==blob
            (out/(name+'.s')).write_text(snippet)
        else:
            blob=image[at:at+end-entry];hits=[];start=0
            while True:
                found=rom.find(blob,start)
                if found<0:break
                if found%4==0:hits.append(found)
                start=found+1
            assert len(hits)==1,('Need original window qualification',name,hits);offset=hits[0]
        (out/(name+'.bin')).write_bytes(blob);words=struct.unpack('>'+str(len(blob)//4)+'I',blob);cfg=CFG(words,entry);loaded[name]=cfg
        details[name]=dict(entry=hex(entry),ROM=hex(offset),words=len(words),sha256=hashlib.sha256(blob).hexdigest(),current_slot_literal_retail=image[at:at+len(blob)]==blob,direct_calls={str(i):hex(c['target'])if c['target']is not None else None for i,c in cfg.calls.items()})
        return cfg
    # Unknown child entry registers are conservatively demanded. No volatile
    # writes are assumed. Expand a child only when needed by a later proof.
    for name in('func_150489B0','func_15048A40','func_1511A410','func_1510D874','func_1510D0EC','func_1511A494'):
        cfg=load(name);calls={c['target']for c in cfg.calls.values()};sub={a:summaries.get(a,dict(reads=sorted(ALL),writes=[]))for a in calls};summary=cfg.incoming_summary(sub);summaries[cfg.entry]=summary;details[name]['summary']=summary;details[name]['unqualified_child_targets']=[hex(a)if a is not None else None for a in calls if a not in summaries]
    root=load('func_15113E54');live,passes=root.liveness({None:dict(reads=sorted(SAVED|{4,31}),writes=[])});sites=[]
    for i,c in root.calls.items():
        assert c['target']is None;demand=live[('i',i+2)];assert demand<=(SAVED|{31});sites.append(dict(call=hex(root.entry+4*i),return_live_GPRs=sorted(demand),no_volatile_return_reads=True))
    row=dict(function=p.FN,actual_complete_math_inputs=details['func_15048A40']['summary']['reads'],material_helper_conservative_inputs=details['func_1511A494']['summary']['reads'],unqualified_nested_calls_demand_all_GPRs_and_define_none=True,full_original_caller_words=127,caller_liveness_passes=passes,caller_sites=sites,windows=details,source_installed=False,matching_credit=0)
    (p.O/'provider-demands-v31.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='windows'}),flush=True)
if __name__=='__main__':main()
