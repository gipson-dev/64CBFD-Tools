"""Qualify complete original root/caller interfaces and the typed query wrapper."""
from pathlib import Path
import csv,hashlib,json,re,struct,subprocess,sys
from tools.experiments.game_player_position_setup_15005818_match import *;
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,SAVED,fields
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
VOLATILE={1,2,3,*range(4,16),24,25,31};FPVOL=set(range(20))
def words(path):
    data=path.read_bytes();return struct.unpack('>'+str(len(data)//4)+'I',data)
def analyze(cfg,args,fpinputs=None):
    fpinputs=fpinputs or {}
    gp={t:dict(reads=sorted(SAVED|set(a)|{31}),writes=sorted(VOLATILE))for t,a in args.items()}
    summary=cfg.incoming_summary(gp)
    fp,passes=fp_liveness(cfg,{t:(set(fpinputs.get(t,())),FPVOL)for t in args})
    return dict(incoming_GP=sorted(set(summary['reads'])-set(SAVED)-{31}),
        incoming_FP=sorted(fp[cfg.start]&FPVOL),states=len(cfg.edges),
        reachable_words=len(summary['reachable_words']),GP_fixed_point_passes=summary['fixed_point_passes'],
        FP_fixed_point_passes=passes),gp
def main():
    dest=O/'interfaces-v6.json';assert not dest.exists()
    pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];rom=(R/'conker/conker.us.bin').read_bytes()
    assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    rows=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));byaddr={int(row['address'],0):row for row in rows}
    folder=O/'interfaces-v6';assert not folder.exists();folder.mkdir();captures={};cfgs={}
    def capture(address,analyze_body=True):
        row=byaddr[address];path=folder/(row['function']+'.bin')
        if row['function'] not in captures:
            end=int(row['end'],0);delta=0x10000000 if row['section']=='init'else 0x15000000-0x2D4B0
            blob=rom[address-delta:end-delta];assert len(blob)==end-address
            path.write_bytes(blob)
            (folder/(row['function']+'.disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump',
                '-D','-b','binary','-m','mips:4000','-EB','--adjust-vma='+hex(address),str(path)],text=True))
            captures[row['function']]=dict(entry=hex(address),words=len(blob)//4,SHA256=hashlib.sha256(blob).hexdigest())
        if not analyze_body:return None
        if address not in cfgs:cfgs[address]=CFG(words(path),address)
        return cfgs[address]
    root_args={0x1510E7A4:{4,5,6,7},0x15124B18:{4},0x15125330:{4},0x1512523C:{4},0x15123070:{4},0x1512D560:{4,5,6}}
    nested={0x1510E950:{4,5,6,7},0x15048F90:{4,5,6},0x15048FC8:{4},0x150484A0:set(),0x15048C30:set(),0x15048360:set(),0x10026530:set(),
        0x1510F800:{4},0x150A6568:{4,5,6,7},0x150A44F0:{4,5,6},0x150A43E0:{4,5,6,7},
        0x150A4FA0:{4,5},0x150A3A70:{4,5},0x1510E670:{4},
        0x15084D70:{4,5,6,7},0x1506AD30:{4,5,6},0x1507C3E0:{4,5,6,7},0x1505D6F0:{4,5},0x15169040:{4,5}}
    fps={0x150484A0:{12,14},0x15048C30:{12},0x15048360:{12},0x10026530:{12}}
    results={}
    # Named nested calls are opaque ordinary-ABI boundaries. Their original full
    # windows and actual call sites are retained; full provider semantics is later.
    for address in list(root_args)+[0x1510E950,0x15048F90,0x15048FC8,0x150484A0,0x15085430]:
        cfg=capture(address);used={}
        for call in cfg.calls.values():
            target=call['target'];assert target is not None
            if target==0x15005818:used[target]={4,5,6}
            else:assert target in nested,(hex(address),hex(target));used[target]=nested[target];capture(target,False)
        result,_=analyze(cfg,used,fps)
        expected=root_args.get(address,{4,5,6,7}if address==0x1510E950 else
            {4,5,6}if address in(0x15048F90,0x15085430)else {4}if address==0x15048FC8 else set())
        assert set(result['incoming_GP'])==expected,(hex(address),result)
        assert set(result['incoming_FP'])==fps.get(address,set()),(hex(address),result)
        results[byaddr[address]['function']]=dict(result,nested_boundary_GP={hex(t):sorted(v)for t,v in used.items()},
            nested_boundary_FP={hex(t):sorted(fps.get(t,set()))for t in used})
    root=CFG(words(O/'original-target.bin'),0x15005818);summary,_=analyze(root,root_args)
    assert summary['incoming_GP']==[4,5,6]and not summary['incoming_FP']
    assert root.words[4:6]==(0xAFA50054,0xAFA60058)
    parent=cfgs[0x15085430];site=next(i for i,c in parent.calls.items()if c['target']==0x15005818)
    assert site==171 and parent.words[site+1]==0x27A6006C
    args={c['target']:(root_args.get(c['target'])or nested.get(c['target'])or {4,5,6})for c in parent.calls.values()}
    args[0x15005818]={4,5,6};_,gp=analyze(parent,args)
    live,passes=parent.liveness(gp);fp,fpp=fp_liveness(parent,{t:(set(),FPVOL)for t in args})
    post=('i',site+2);assert not live[post]&(VOLATILE-{31})and not fp[post]&FPVOL
    wrapper=cfgs[0x1510E7A4]
    assert len(wrapper.words)==34 and wrapper.words[12]==0x97B90072
    stack=[]
    for i,w in enumerate(wrapper.words):
        op,rs,rt,rd,sa,f,imm=fields(w)
        if rs==29 and op in(35,37,49)and imm>=88:
            stack.append(dict(index=i,entry_SP_offset=imm-72,width=2 if op==37 else 4,kind='u16'if op==37 else'f32'if op==49 else's32'))
    assert [r['entry_SP_offset']for r in stack]==[16,20,24,28,32,36,42,44,48,52]
    source=(B/'conker/src/game/generated_13BB20.c').read_text()
    match=re.search(r'void func_1510E7A4\((.*?)\)\s*\{',source,re.S);assert match
    params=[v.strip().split()[0]for v in match[1].split(',')]
    assert params==['s32']*6+['f32']*4+['u16','s32','f32','f32']
    output=dict(passed=True,function='func_15005818',API='void(struct108 *,struct127 *,PlayerSetupVector *)',
        root=summary,original_words=145,slot_words=146,frame=80,root_argument_homes={'actor':'entrySP+4','vector':'entrySP+8'},
        original_parent=dict(function='func_15085430',words=184,frame=128,states=len(parent.edges),site_index=site,
            call_VA=hex(0x15085430+4*site),A0='actor.camera at +0x318',A1='actor',A2='parent SP+0x6C in delay slot',
            return_and_volatile_GP_FP_dead=True,post_live_GP=sorted(live[post]),post_live_FP=sorted(fp[post]),
            liveness_passes=passes,FP_liveness_passes=fpp,complete_execution_pending=True),
        query_wrapper=dict(words=34,frame=72,arity=14,C_parameter_types=params,incoming_stack_reads=stack,
            nested_arity=16,nested_target='func_1510E950',argument10_is_u16=True,unused_wrapper_return=True),
        providers=results,nested_captures=captures,ordinary_opaque_nested_ABI_boundaries_explicit=True,
        full_nested_provider_semantics_not_claimed=True,shared_tail_geometry_helpers_retained_as_opaque_boundaries=True,memory_extents_and_domain_pending=True,native_layout_pending=True,
        symbolic_guest_native_and_complete_parent_execution_pending=True,source_installed=False,
        candidate_compiles=0,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(output,indent=2)+'\n');print(json.dumps({k:v for k,v in output.items()if k not in('providers','nested_captures')}),flush=True)
if __name__=='__main__':main()
