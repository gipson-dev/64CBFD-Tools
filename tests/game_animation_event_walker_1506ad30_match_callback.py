"""Conservative O32 callback input closure over original retail code."""
from tools.tests.game_animation_event_walker_1506ad30_match_inventory import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import SAVED
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
from tools.tests.game_mesh_centroid_rotation_151196d4_match_fp_support import fp_rw
from collections import deque
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import ALL,fields,rw as base_rw
import ast

_switches={}
def rw(word):
    op,rs,rt,rd,sa,fn=word>>26,(word>>21)&31,(word>>16)&31,(word>>11)&31,(word>>6)&31,word&63
    if op==16 and rs in(0,4):return(frozenset()if rs==0 else frozenset({rt}-{0}),frozenset({rt}-{0})if rs==0 else frozenset())
    if op==47:return frozenset({rs}-{0}),frozenset()
    if op==55:return frozenset({rs}-{0}),frozenset({rt}-{0})
    if op==0 and fn in(44,45,46,47):return frozenset({rs,rt}-{0}),frozenset({rd}-{0})
    if op==0 and fn in(56,58,59,60,62,63):return frozenset({rt}-{0}),frozenset({rd}-{0})
    if op==0 and fn in(28,29,30,31):return frozenset({rs,rt}-{0}),frozenset()
    return base_rw(word)

_src=(TOOLROOT/'tests/game_staged_coordinate_transition_1511f4d0_static.py').read_text();_tree=ast.parse(_src)
_node=next(n for n in _tree.body if isinstance(n,ast.ClassDef)and n.name=='CFG');_code=ast.get_source_segment(_src,_node).replace('class CFG:','class EnhancedCFG:')
_before="if f==8:assert rs==31;out=[delay(('r',i))]"
_after="""if f==8:
                        if rs==31:out=[delay(('r',i))]
                        else:
                            assert i in _switches,('Unqualified indirect jump',hex(entry+4*i))
                            out=[delay(('i',(p-entry)//4))for p in _switches[i]]"""
assert _before in _code;exec(compile(_code.replace(_before,_after),'<qualified-private-switch-CFG>','exec'),globals())

def switch_targets(words,entry,image):
    found={}
    for i,w in enumerate(words):
        if w>>26 or w&63!=8 or(w>>21)&31==31:continue
        assert i>=4;load,add,lui=words[i-1],words[i-2],words[i-3];reg=(w>>21)&31;base=(load>>21)&31
        assert load>>26==35 and(load>>16)&31==reg
        assert lui>>26==15 and(lui>>16)&31==base
        assert add>>26==0 and add&63==33 and(add>>11)&31==base
        ar,br=(add>>21)&31,(add>>16)&31;assert base in(ar,br);index=br if ar==base else ar
        shifts=[j for j in range(max(0,i-8),i-3)if words[j]>>26==0 and words[j]&63==0 and(words[j]>>11)&31==index and(words[j]>>6)&31==2]
        assert len(shifts)==1;shift=shifts[0];source=(words[shift]>>16)&31
        bounds=[j for j in range(max(0,shift-8),shift)if words[j]>>26==11 and(words[j]>>21)&31==source and 0<words[j]&65535<=256]
        assert bounds;bound=bounds[-1];count=words[bound]&65535;cond=(words[bound]>>16)&31;branch=words[bound+1]
        assert branch>>26==4 and{(branch>>21)&31,(branch>>16)&31}=={cond,0}
        assert bound+2+(((branch&65535)^32768)-32768)>i
        address=((lui&65535)<<16)+(((load&65535)^32768)-32768);at=elf_slot_offset(image,address,count*4)
        targets=struct.unpack('>'+str(count)+'I',image[at:at+4*count]);assert all(entry<=p<entry+4*len(words)and not(p-entry)%4 for p in targets)
        found[i]=tuple(sorted(set(targets)))
    return found

def prefix_contract(words):
    # Every encoded FP read is included; only entry-prefix definitions can
    # remove a possible input. Unsupported GPR instructions retain all GP args.
    allgp=set();allfp=set();known_gp=True
    for word in words:
        try:allgp|=set(rw(word)[0])
        except AssertionError:known_gp=False
        allfp|=fp_rw(word)[0]
    gd=set();fd=set();gr=set();fr=set()
    for word in words:
        try:uses,defs=rw(word)
        except AssertionError:break
        fu,fw=fp_rw(word);gr|=set(uses)-gd;fr|=fu-fd;gd|=set(defs);fd|=fw
        op,rs,fn=word>>26,(word>>21)&31,word&63
        if op in(1,2,3,4,5,6,7,20,21,22,23)or op==17 and rs==8 or op==0 and fn in(8,9,12,13):break
    gp=({4,5,6,7}&((allgp-gd)|gr))if known_gp else{4,5,6,7}
    fp={12,13,14,15}&((allfp-fd)|fr)
    return gp,fp

VOL={1,2,3,*range(4,16),24,25,31};FPVOL=set(range(20))

def main():
    dest=O/'callback-abis-v17.json';assert not dest.exists()
    bindings=json.loads((O/'bindings-v6.json').read_bytes());assert bindings['passed']
    slots=bindings['slots'][:165];assert int(bindings['slots'][165]['target'],0)==0x0FA10CDF
    rows=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));byaddr={int(r['address'],0):r for r in rows}
    rom=(R/'conker/conker.us.bin').read_bytes();callbacks=sorted({int(r['target'],0)for r in slots if int(r['target'],0)})
    special={0x1506D4EC:8,0x1507304C:8}
    folder=O/'callback-abis-v17';assert not folder.exists();folder.mkdir()
    def original(entry):
        if entry in special:size=special[entry];section='game'
        elif entry in byaddr:
            r=byaddr[entry];size=int(r['end'],0)-entry;section=r['section']
        else:
            covering=[r for r in rows if int(r['address'],0)<entry<int(r['end'],0)]
            if len(covering)!=1:raise ValueError('No retail boundary')
            r=covering[0];size=int(r['end'],0)-entry;section=r['section']
        delta=0x10000000 if section=='init'else DELTA;blob=rom[entry-delta:entry-delta+size]
        assert len(blob)==size and not size%4
        return struct.unpack('>'+str(size//4)+'I',blob)
    for p in special:assert original(p)==(0x03E00008,0)
    cfgs={};opaque={};programs={};frontier={};switches={};image=(B/'conker/build/conker.us.elf').read_bytes();todo=deque(callbacks)
    while todo:
        entry=todo.popleft()
        if entry in cfgs or entry in opaque:continue
        try:
            ws=original(entry);programs[entry]=ws;frontier[entry]=prefix_contract(ws);_switches.clear();_switches.update(switch_targets(ws,entry,image));switches[entry]=dict(_switches);cfg=EnhancedCFG(ws,entry)
            for node in cfg.edges:
                if node[0]in('i','d'):fp_rw(ws[node[1]])
        except(AssertionError,ValueError,KeyError)as e:
            opaque[entry]=str(e)[:260];continue
        cfgs[entry]=cfg;programs[entry]=ws
        for call in cfg.calls.values():
            if call['target']is not None:todo.append(call['target'])
        assert len(cfgs)+len(opaque)<=1800,'Bounded ABI closure cap reached'
    qualified=json.loads((O/'qualified-cuts-v16.json').read_bytes());assert qualified['passed']
    cuts={int(r['entry'],0):(set(r['GP_argument_upper_bound']),set(r['FP_argument_registers']))for r in qualified['provider_cuts']}
    def inputs(owner,target,gp,fp):
        if target is None and owner==0x15071D38:return {4},set()
        if target in cuts:return cuts[target]
        if target is None and owner==ENTRY:
            return set().union(*(gp.get(p,{4,5,6,7})for p in callbacks)),set().union(*(fp.get(p,{12,13,14,15})for p in callbacks))
        return gp.get(target,frontier.get(target,({4,5,6,7},{12,13,14,15}))[0]),fp.get(target,frontier.get(target,({4,5,6,7},{12,13,14,15}))[1])
    gp={entry:set()for entry in cfgs};fp={entry:set()for entry in cfgs};changed=True;passes=0
    unknown_gp={4,5,6,7};unknown_fp={12,13,14,15}
    while changed:
        changed=False;passes+=1;assert passes<=64
        for entry,cfg in cfgs.items():
            targets={v['target']for v in cfg.calls.values()}
            contracts={t:dict(reads=sorted(SAVED|{31}|inputs(entry,t,gp,fp)[0]),writes=sorted(VOL))for t in targets}
            summary=cfg.incoming_summary(contracts);newgp=set(summary['reads'])-set(SAVED)-{31}
            fps={t:(inputs(entry,t,gp,fp)[1],FPVOL)for t in targets};fl,_=fp_liveness(cfg,fps);newfp=fl[cfg.start]&FPVOL
            assert gp[entry]<=newgp and fp[entry]<=newfp,('Non-monotone input closure',hex(entry))
            if newgp!=gp[entry]or newfp!=fp[entry]:gp[entry]=newgp;fp[entry]=newfp;changed=True
        print(json.dumps(dict(input_closure_pass=passes,functions=len(cfgs),opaque_boundaries=len(opaque))),flush=True)
    details=[]
    for entry in callbacks:
        indices=[r['index']for r in slots if int(r['target'],0)==entry]
        details.append(dict(entry=hex(entry),indices=indices,function=byaddr.get(entry,{}).get('function'),
          incoming_GP=sorted(gp.get(entry,frontier.get(entry,(unknown_gp,unknown_fp))[0])),incoming_FP=sorted(fp.get(entry,frontier.get(entry,(unknown_gp,unknown_fp))[1])),
          original_words=len(programs[entry])if entry in programs else None,opaque=opaque.get(entry),
          prototype_is_zero_argument=not gp.get(entry,frontier.get(entry,(unknown_gp,unknown_fp))[0])and not fp.get(entry,frontier.get(entry,(unknown_gp,unknown_fp))[1])))
        if entry in programs:(folder/(hex(entry)+'.bin')).write_bytes(struct.pack('>'+str(len(programs[entry]))+'I',*programs[entry]))
    result=dict(passed=True,analysis_only=True,first_callback_region_slots=165,unused_index_zero=True,
      null_indices=[r['index']for r in slots if int(r['target'],0)==0],separate_noop_entrypoints=[hex(p)for p in special],
      byte_area_after_first_region_not_treated_as_same_registered_table=True,callback_code_entries=len(callbacks),
      zero_argument_entries=sum(r['prototype_is_zero_argument']for r in details),callbacks=details,
      closed_root_callback_population_used_in_fixed_point=True,explicit_provider_cuts=qualified['provider_cuts'],nested_dispatch_cut=qualified['nested_dispatch'],remaining_indirect_boundaries={hex(p):[i for i,c in cfg.calls.items()if c['target']is None]for p,cfg in cfgs.items()if p!=ENTRY and any(c['target']is None for c in cfg.calls.values())},qualified_switches=sum(bool(s)for s in switches.values()),prefix_refined_boundaries={hex(p):[sorted(a),sorted(b)]for p,(a,b)in frontier.items()if p in opaque},function_inputs={hex(p):dict(GP=sorted(gp[p]),FP=sorted(fp[p]),calls=[dict(index=i,target=hex(c['target'])if c['target']is not None else None)for i,c in cfg.calls.items()])for p,cfg in cfgs.items()},closure_functions=len(cfgs),opaque_boundaries={hex(p):v for p,v in opaque.items()},fixed_point_passes=passes,
      unknown_boundary_assumption='normal O32 GP4-7 and FP12-15 inputs; all volatile results clobbered',
      no_claim_of_hardware_or_non_O32_custom_helper_contract=True,source_installed=False,candidate_compiles=0,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('callbacks','opaque_boundaries','prefix_refined_boundaries','remaining_indirect_boundaries','function_inputs','explicit_provider_cuts','nested_dispatch_cut')}),flush=True)
    print(json.dumps(dict(nonzero_inputs=[r for r in details if not r['prototype_is_zero_argument']])),flush=True)
if __name__=='__main__':main()
