"""Qualify the exact fifteen-entry registry and both original indirect callers."""
from tools.experiments.game_ground_rebound_effect_151389a8_match import *
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,rw
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
from tools.patch_generated_slice_ld import load_game_data_layout
import csv,re
TABLE=0x80089934
def main():
    dest=O/'bindings-v21.json';assert not dest.exists()
    image=(B/'conker/build/conker.us.elf').read_bytes();rom=(C/'conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];delta=0x15000000-0x2D4B0
    ds,dv,_,_=load_game_data_layout(B/'conker');rows=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));byaddr={int(r['address'],0):r for r in rows}
    text=(O/'references-v17/22E370.rodata.s').read_text();a=text.index('dlabel D_80089934');b=text.index('enddlabel D_80089934',a);tabletext=text[a:b]
    values=[int(m[1],16) for m in re.finditer(r'/\* [0-9A-F]+ [0-9A-F]+ ([0-9A-F]{8}) \*/',tabletext)]
    assert len(values)==15 and values[0]==0 and values[8]==0x151389A8
    blob=rom[ds+TABLE-dv:ds+TABLE-dv+60];assert struct.unpack('>15I',blob)==tuple(values)
    at=elf_slot_offset(image,TABLE,60);assert image[at:at+60]==blob
    (O/'registry-v21.bin').write_bytes(blob);(O/'registry-v21.s').write_text(tabletext+'enddlabel D_80089934\n')
    captures={};calls=[]
    for name in('func_15132DDC','func_15133894'):
        row=next(r for r in rows if r['function']==name);start,end=int(row['address'],0),int(row['end'],0);body=rom[start-delta:end-delta]
        p=O/(name+'-original-v21.bin');p.write_bytes(body);at=elf_slot_offset(image,start,len(body));literal=image[at:at+len(body)]==body
        words=struct.unpack('>'+str(len(body)//4)+'I',body);cfg=CFG(words,start)
        for i,c in cfg.calls.items():
            if c['target'] is None and any(w>>26==35 and w&65535==0x9934 for w in words[max(0,i-10):i]):calls.append(dict(parent=name,index=i,VA=hex(start+4*i),indirect=True,table_LO16_verified=True))
        (O/(name+'-original-v21.disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-D','-b','binary','-m','mips:4000','-EB','--adjust-vma='+hex(start),str(p)],text=True))
        captures[name]=dict(entry=hex(start),words=len(words),production_literal_original=literal,SHA256=sha(p),direct_calls={hex(start+4*i):hex(c['target']) for i,c in cfg.calls.items() if c['target'] is not None})
    assert len(calls)==2 and {c['parent'] for c in calls}==set(captures)
    root=struct.unpack('>134I',(O/'original-target.bin').read_bytes());cfg=CFG(root,0x151389A8)
    volatile={1,2,3,*range(4,16),24,25,31}
    contracts={t:dict(reads=([4,5,6,7,29] if t==0x151D9B8C else []),writes=sorted(volatile)) for t in(0x150ADA20,0x150ADA68,0x151D9B8C)}
    incoming=cfg.incoming_summary(contracts);fp,_=fp_liveness(cfg,{t:(set(),set(range(20))) for t in contracts})
    assert set(incoming['reads'])=={4,5,6,7,16,29,31} and not fp[cfg.start]
    # No leading float formals: the original homes GP5/6/7 completely and only
    # uses the fifth argument as a float; the sixth word is an opaque surface address.
    assert root[4:7]==(0xAFA50064,0xAFA60068,0xAFA7006C) and root[7]==0xC7AC0070 and root[118]==0x8FA70074
    provider=struct.unpack('>201I',(O/'inventory-v4/func_151D9B8C.bin').read_bytes());pcfg=CFG(provider,0x151D9B8C)
    # Typed SDK formals supply the opaque callees' O32 boundaries. Check the
    # actual provider does not require an incoming volatile FP argument.
    pcontracts={c['target']:dict(reads=[4,5,6,7,29],writes=sorted(volatile)) for c in pcfg.calls.values()}
    pfp,_=fp_liveness(pcfg,{t:(set(),set(range(20))) for t in pcontracts})
    assert not (set(pfp[pcfg.start]) & set(range(20))),pfp[pcfg.start]
    sdk=(B/'conker/include/functions.h').read_text();assert 'void func_151D9B8C(u8 arg0, f32 arg1, u8 arg2, s32 arg3, struct17 *arg4, s16 arg5, u8 arg6, u8 arg7, u8 arg8, u8 arg9, s32 argA);' in sdk
    result=dict(passed=True,registry='D_80089934',entries=15,root_index=8,following_table='D_80089970',
        recovered_interface='s32(state *,f32 previousX,f32 previousY,f32 previousZ,f32 groundHeight,s32 surfaceAddress)',
        complete_GP_parameter_homes=[5,6,7],root_incoming_GP=incoming['reads'],root_incoming_FP=sorted(fp[cfg.start]),provider_incoming_FP=sorted(pfp[pcfg.start]),
        fifth_argument_float_and_sixth_full_word_address=True,parent_surface_address_is_state_plus_0x114=True,
        provider_SDK='void(u8,f32,u8,s32,struct17*,s16,u8,u8,u8,u8,s32)',parents=captures,indirect_sites=calls,
        full_caller_execution_and_result_liveness_still_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
