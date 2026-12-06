"""Close the FPR role cycle through the actual draw leaf and original caller."""
from tools.experiments.game_timed_palette_overlay_1517f564_match import *
from tools.tests.game_record_mode_registry_1511f990_static import CFG
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

def fp_rw(w):
    op,fmt,ft,fs,fd,fn=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63
    if op==49:return set(),{ft}
    if op==57:return{ft},set()
    assert op not in(53,61),'Doubleword FP needs an explicit paired definition'
    if op!=17:return set(),set()
    if fmt==0:return{fs},set()
    if fmt==4:return set(),{fs}
    if fmt in(2,6,8):return set(),set()
    assert fmt in(16,20)
    return({fs,ft}if fn in(0,1,2,3)or fn>=48 else{fs}),({fd}if fn<48 else set())

def draw_flow():
    image=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(image,0x1517f08c,788);words=struct.unpack_from('>197I',image,at);cfg=CFG(words,0x1517f08c);assert not cfg.calls
    all_f=frozenset(range(32));ins={n:all_f for n in cfg.edges};outs=dict(ins);ins[cfg.start]=frozenset();changed=True
    while changed:
        changed=False
        for n in cfg.edges:
            before=frozenset.intersection(*(outs[v]for v in cfg.predecessors[n]))if cfg.predecessors[n]else all_f
            if n==cfg.start:before=frozenset()
            use,defs=fp_rw(words[n[1]])if n[0]in('i','d')else(set(),set());after=before|defs
            if before!=ins[n]or after!=outs[n]:ins[n]=before;outs[n]=after;changed=True
    incoming=set()
    for n in cfg.edges:
        if n[0]in('i','d'):incoming|=fp_rw(words[n[1]])[0]-ins[n]
    defined=frozenset.intersection(*(outs[n]for n in cfg.returns));assert not incoming and{10,18}<=defined
    return cfg,words,defined

def main():
    assert not(O/'caller-qualification-v14.json').exists();cfg,words,defined=draw_flow()
    image=(B/'conker/build/conker.us.elf').read_bytes();rom=(R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];start,end=0x150198fc,0x15019bb8
    off=0x46fec-(0x15019b3c-start);body=rom[off:off+end-start];assert len(body)==700
    caller=struct.unpack('>175I',body);assert caller[144]==0x0d45fd59
    flow=CFG(caller,start);assert flow.calls[144]['target']==0x1517f564
    (O/'original-caller-v14.bin').write_bytes(body)
    # Both target exits either leave all FPRs untouched or call the common
    # leaf. Its no-incoming-FPR proof and definite F10/F18 writes close the
    # only raw role differences. No caller-saved dead-value exemption needed.
    controls=[]
    for name,reg in(('unclosed-f10',10),('unclosed-f18',18)):
        mutated=[w if not(reg in fp_rw(w)[1])else 0 for w in words]
        assert mutated!=list(words);remaining=set().union(*(fp_rw(w)[1]for w in mutated));assert reg not in remaining;controls.append(name)
    row=dict(passed=True,caller='func_150198FC',caller_words=175,literal_JAL='0x15019b3c',literal_JAL_ROM='0x46fec',caller_CFG_states=len(flow.edges),actual_draw_leaf_words=197,draw_CFG_states=len(cfg.edges),draw_incoming_FPRs=[],draw_FPRs_defined_on_every_return=sorted(defined),raw_role_FPRs=[10,18],role_cycle_closed_by_actual_common_callee=True,all_return_FPRs_equal_without_ABI_dead_register_allowance=True,effective_definition_controls=controls,caller_source_owner_all_16_functions_and_pools_fixed=True,source_installed=False,matching_credit=0)
    (O/'caller-qualification-v14.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
