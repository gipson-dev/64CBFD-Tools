"""Audit actual UV/math incoming GPR reads and complete caller liveness."""
from pathlib import Path
import csv,hashlib,json,struct,sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd())]
from tools.experiments import game_vertex_uv_initializer_1511d9e4_match as p
from tools.tests.game_vertex_uv_initializer_1511d9e4_static import CFG,SAVED
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def main():
    where=p.O/'provider-demands-v23';assert not where.exists();where.mkdir()
    image=(p.B/'conker/build/conker.us.elf').read_bytes();rom=(p.R/'conker/conker.us.bin').read_bytes();layout={r['function']:r for r in csv.DictReader((p.B/'conker/retail_layout.us.txt').open())};summaries={};details={}
    for fn in('sinf','cosf'):
        r=layout[fn];va,end=int(r['address'],0),int(r['end'],0);at=elf_slot_offset(image,va,end-va);blob=image[at:at+end-va];hits=[];start=0
        while True:
            found=rom.find(blob,start)
            if found<0:break
            if found%4==0:hits.append(found)
            start=found+1
        assert len(hits)==1,(fn,hits);(where/(fn+'.bin')).write_bytes(blob)
        words=struct.unpack('>'+str(len(blob)//4)+'I',blob);cfg=CFG(words,va);print(json.dumps(dict(function=fn,words=len(words),calls=cfg.calls)),flush=True)
        assert not cfg.calls,'Need separately qualified nested math calls'
        s=cfg.incoming_summary({});summaries[va]=s;details[fn]=dict(entry=hex(va),ROM=hex(hits[0]),words=len(words),sha256=hashlib.sha256(blob).hexdigest(),**s)
    blob=(p.O/'original-UV-helper-func_15094AB8.bin').read_bytes();words=struct.unpack('>250I',blob);uv=CFG(words,0x15094AB8);assert{c['target']for c in uv.calls.values()}=={p.SYMBOLS['sinf'],p.SYMBOLS['cosf']}
    summary=uv.incoming_summary(summaries);details['func_15094AB8']=dict(entry='0x15094ab8',words=250,sha256=hashlib.sha256(blob).hexdigest(),**summary)
    assert set(summary['reads'])<={4,5,6,7,16,29,31},('Unqualified UV helper GPR input',summary['reads'])
    root=struct.unpack('>127I',(p.O/'original-dispatcher-func_15113E54.bin').read_bytes());cfg=CFG(root,0x15113E54);assert len(cfg.calls)==2 and all(c['target']is None for c in cfg.calls.values())
    callback=dict(reads=sorted(SAVED|{4,31}),writes=[]);live,passes=cfg.liveness({None:callback});sites=[]
    for i in cfg.calls:
        successor=('i',i+2);demand=live[successor];assert demand<=(SAVED|{31}),('Caller consumes volatile return register',i,sorted(demand))
        sites.append(dict(call_address=hex(cfg.entry+i*4),return_address=hex(cfg.entry+(i+2)*4),live_GPRs=sorted(demand),no_caller_saved_return_value_reads=True))
    row=dict(actual_math_windows_ROM_and_frozen_ELF_equal=True,complete_UV_helper_GPR_entry_reads=summary['reads'],UV_helper_does_not_read_incoming_dead_temporary_registers=True,UV_nested_math=details,complete_original_caller_words=127,caller_fixed_point_passes=passes,caller_sites=sites,callback_contract='one A0 argument; o32 preserved registers; no assumed volatile writes',raw_all_return_GPR_identity_claimed=False,source_installed=False,matching_credit=0)
    dst=p.O/'provider-and-caller-demands-v23.json';assert not dst.exists();dst.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='UV_nested_math'}),flush=True)
if __name__=='__main__':main()
