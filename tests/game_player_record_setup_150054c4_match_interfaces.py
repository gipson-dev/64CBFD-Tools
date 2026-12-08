"""Qualify complete original GP/FP interfaces under explicit ordinary ABI boundaries."""
from pathlib import Path
import csv,hashlib,json,struct,subprocess,sys
from tools.experiments.game_player_record_setup_150054c4_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,SAVED
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
VOLATILE={1,2,3,*range(4,16),24,25,31};FPVOL=set(range(20))
def words(path):
    data=path.read_bytes();return struct.unpack('>'+str(len(data)//4)+'I',data)
def main():
    dest=O/'interfaces-v7.json';assert not dest.exists()
    inventory=json.loads((O/'inventory-v1.json').read_bytes())
    callbacks=json.loads((O/'callbacks-v5.json').read_bytes())
    assert inventory['passed']and callbacks['passed']
    rows=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()))
    byaddr={int(r['address'],0):r for r in rows}
    folder=O/'interfaces-v7';assert not folder.exists();folder.mkdir()
    rom=(R/'conker/conker.us.bin').read_bytes()
    pins=json.loads((B/'fingerprints.json').read_bytes())['inputs']
    assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    captures={}
    def capture(address):
        row=byaddr[address];end=int(row['end'],0)
        delta=0x10000000 if row['section']=='init'else 0x15000000-0x2D4B0
        blob=rom[address-delta:end-delta];assert len(blob)==end-address
        path=folder/(row['function']+'.bin');path.write_bytes(blob)
        captured_words=words(path)
        (folder/(row['function']+'.disasm.txt')).write_text(subprocess.check_output(
            ['mips-linux-gnu-objdump','-D','-b','binary','-m','mips:4000','-EB',
             '--adjust-vma='+hex(address),str(path)],text=True))
        captures[row['function']]=dict(address=hex(address),words=len(captured_words),SHA256=hashlib.sha256(blob).hexdigest())
        return captured_words
    def analyze(cfg,gpargs,fpinputs=None):
        fpinputs=fpinputs or {}
        gp={t:dict(reads=sorted(SAVED|set(a)|{31}),writes=sorted(VOLATILE))for t,a in gpargs.items()}
        summary=cfg.incoming_summary(gp)
        fp,passes=fp_liveness(cfg,{t:(set(fpinputs.get(t,())),FPVOL)for t in gpargs})
        return dict(incoming_GP=sorted(set(summary['reads'])-set(SAVED)-{31}),
            incoming_FP=sorted(fp[cfg.start]&FPVOL),states=len(cfg.edges),
            reachable_words=len(summary['reachable_words']),GP_fixed_point_passes=summary['fixed_point_passes'],
            FP_fixed_point_passes=passes),gp
    # These are complete original leaf windows, not guesses from caller live registers.
    provider_results={}
    for address in (0x15124B18,0x15125394,0x1512D66C,0x151298C0,0x1512D6F0,0x15181DC8):
        cfg=CFG(words(O/'inventory-v1'/(byaddr[address]['function']+'.bin')),address)
        assert not cfg.calls
        result,_=analyze(cfg,{})
        expected=[4,5]if address==0x151298C0 else [4]
        assert result['incoming_GP']==expected and not result['incoming_FP'],(hex(address),result)
        provider_results[byaddr[address]['function']]=result
    # Callback closure: four named provider boundaries, all GP-only.
    # Sound leaf is invoked only with num=0, so its variadic tail is empty.
    callback_args={0x15124B18:{4},0x151239CC:{4,5},0x15123934:{4,5,6,7},0x1509BFB0:{4,5,6}}
    for address in (0x15123934,0x1509BFB0,0x15125490):
        capture(address)
    callback_results=[]
    for row in callbacks['callbacks']:
        address=int(row['entry'],0);cfg=CFG(words(O/'callbacks-v5'/(row['function']+'.bin')),address)
        used={v['target']:callback_args[v['target']]for v in cfg.calls.values()}
        result,_=analyze(cfg,used)
        assert set(result['incoming_GP'])<={4}and not result['incoming_FP'],(row['function'],result)
        callback_results.append(dict(function=row['function'],index=row['index'],**result))
    dispatch=CFG(words(O/'inventory-v1/func_15005A60.bin'),0x15005A60)
    assert len(dispatch.calls)==1 and dispatch.calls[11]['target']is None
    result,_=analyze(dispatch,{None:{4}})
    assert result['incoming_GP']==[4,5]and not result['incoming_FP'],result
    provider_results['func_15005A60']=dict(result,callback_input_GP=[4],callbacks_qualified=26,
        selector_domain='0 or1..26; null27/sentinel28 are invalid dispatch selectors')
    provider_args={
        0x100226F0:{4,5},0x151239CC:{4,5},0x15124B18:{4},0x15124AB4:{4},
        0x15125394:{4},0x1512D66C:{4},0x151298C0:{4,5},0x1512D6F0:{4},
        0x15125924:{4},0x15085430:{4,5,6},0x15005A60:{4,5}}
    nested_args={0x15124B18:{4},0x151239CC:{4,5},0x15123934:{4,5,6,7},0x15125490:{4},
        0x15047C00:set(),0x15047D60:set()}
    for address in (0x100226F0,0x151239CC,0x15124AB4,0x15125924,0x15085430):
        cfg=CFG(words(O/'inventory-v1'/(byaddr[address]['function']+'.bin')),address)
        used={}
        for call in cfg.calls.values():
            target=call['target'];assert target is not None
            used[target]=nested_args.get(target,{4,5,6,7})
            if target not in (0x15124B18,0x151239CC,0x15123934,0x15125490):
                capture(target)
        fpinputs={t:{12}for t in used if t in (0x15047C00,0x15047D60)}
        result,_=analyze(cfg,used,fpinputs)
        assert set(result['incoming_GP'])==provider_args[address]and not result['incoming_FP'],(hex(address),result)
        provider_results[byaddr[address]['function']]=dict(result,nested_boundary_GP_inputs={hex(t):sorted(a)for t,a in used.items()},
            explicit_FP_inputs={hex(t):sorted(a)for t,a in fpinputs.items()})
    root=CFG(words(O/'original-target.bin'),0x150054C4)
    result,_=analyze(root,provider_args)
    assert result['incoming_GP']==[4,5,6,7]and not result['incoming_FP'],result
    assert root.words[8:10]==(0xAFA60030,0xAFA70034)
    assert root.words[133]==0x87A50032 and root.words[157]==0x8FA50034 and root.words[160]==0x87A50032
    parents=[]
    for row in inventory['direct_call_sites']:
        name=row['function'];entry=int(inventory['captured_windows'][name]['entry'],0)
        cfg=CFG(words(O/'inventory-v1'/(name+'.bin')),entry)
        sites=[i for i,v in cfg.calls.items()if v['target']==0x150054C4];assert len(sites)==1
        site=sites[0]
        args={v['target']:{4,5,6,7}for v in cfg.calls.values()}
        if name=='func_15005290':
            args.update({0x1512ABF8:set(),0x1512D238:set()})
        else:args[0x15181DC8]={4}
        _,gp=analyze(cfg,args)
        live,passes=cfg.liveness(gp)
        fp,fpp=fp_liveness(cfg,{t:(set(),FPVOL)for t in args})
        post=('i',site+2)
        assert not live[post]&(VOLATILE-{31})and not fp[post]&FPVOL,(name,live[post],fp[post])
        parents.append(dict(function=name,words=len(cfg.words),frame=65536-(cfg.words[0]&65535),
            states=len(cfg.edges),site_index=site,call_VA=hex(entry+site*4),
            post_live_GP=sorted(live[post]),post_live_FP=sorted(fp[post]),
            ordinary_ABI_return_and_volatile_GP_FP_dead=True,GP_liveness_passes=passes,FP_liveness_passes=fpp,
            complete_execution_pending=True))
    output=dict(passed=True,function='func_150054C4',API='void(struct108 *record,u32 index,s16 resourceKey,s32 setupMode)',
        root=result,original_words=213,frame=40,original_argument_homes={'resourceKey':'full A2 stored SP+48; LH at SP+50','setupMode':'A3 stored/reloaded SP+52'},
        providers=provider_results,callback_results=callback_results,callbacks=26,parents=parents,
        nested_captures=captures,ordinary_C_ABI=True,opaque_nested_boundaries_explicit=True,
        exact_provider_memory_contract_and_native_layout_pending=True,hardware_or_arbitrary_callback_tables_not_claimed=True,
        float_and_bit_copy_representation_pending=True,compiler_profile_pending=True,
        source_installed=False,candidate_compiles=0,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items()if k not in('providers','callback_results','nested_captures')}),flush=True)
if __name__=='__main__':main()
