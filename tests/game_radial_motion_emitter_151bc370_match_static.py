"""Universal term proof of the only changed, straight-line scheduling block.

FP primitives remain uninterpreted, including their ordered FCSR effects.
The normal completed-execution domain has an O32 private frame, ordinary
public memory, and no intervening calls/volatile accesses in this block.
Precise fault/trap prefixes of the raw compiler schedule are not equated.
"""
from tools.experiments.game_radial_motion_emitter_151bc370_match import *
from collections import Counter
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
from tools.tests.game_radial_motion_emitter_151bc370_match_interfaces import VOL

class ReturnCFG(CFG):
    def node_rw(self,n,summaries):
        if n[0]=='r': return frozenset({2,16,17,18,19,20,21,22,23,28,29,30,31}),frozenset()
        return super().node_rw(n,summaries)

def symbolic(words):
    gp=[('GP',i) for i in range(32)]; gp[0]=0; gp[29]=('SP',0)
    fp=[('FP',i) for i in range(32)]; mem={}; effects=[]; accesses=[]
    for w in words:
        op,rs,rt=w>>26,w>>21&31,w>>16&31
        imm=((w&65535)^32768)-32768
        if op==15: gp[rt]=(w&65535)<<16
        elif op in (49,57):
            addr=('stack',imm) if gp[rs]==('SP',0) else ('public',(gp[rs]+imm)&0xffffffff)
            if op==49: fp[rt]=mem.setdefault(addr,('initial-memory',addr)); accesses.append(('R',addr))
            else: mem[addr]=fp[rt]; accesses.append(('W',addr))
        elif op==17 and rs==4: fp[w>>11&31]=gp[rt]
        else:
            assert op==17 and rs==16,hex(w)
            ft,fs,fd,fn=rt,w>>11&31,w>>6&31,w&63
            assert fn in(0,2,7),hex(w)
            args=(fp[fs],) if fn==7 else (fp[fs],fp[ft])
            token=('FP-primitive',fn,*args);fp[fd]=token;effects.append(token)
    return gp,fp,mem,effects,accesses

def prove(raw,truth,s):
    a=tuple(bound_blob(*raw,s));b=tuple(bound_blob(*truth,s))
    assert len(a)==len(b)==132 and a[:36]==b[:36] and a[57:]==b[57:]
    assert Counter(a[36:57])==Counter(b[36:57])
    x,y=symbolic(a[36:57]),symbolic(b[36:57])
    assert x[0][:1]+x[0][2:]==y[0][:1]+y[0][2:]
    assert x[1:4]==y[1:4]
    assert len(x[3])==5
    writes=[addr for kind,addr in x[4] if kind=='W']
    assert writes==[('stack',108),('stack',112),('stack',116)]
    assert all(addr[0]=='stack' for addr in writes)
    assert not set(writes)&{addr for kind,addr in x[4] if kind=='R'}
    cfg=ReturnCFG(a,0x151BC370)
    contracts={t:dict(reads=([4,5,6,7,29] if t in(0x15143794,0x151A26EC) else []),writes=sorted(VOL)) for t in(0x150ADA20,0x150ADA68,0x15143794,0x151A26EC)}
    live,_=cfg.liveness(contracts)
    assert 1 not in live[('i',57)],live[('i',57)]
    return dict(arithmetic_primitives_in_identical_order=5,all_FP_registers_equal=True,all_touched_memory_equal=True,
        GP_difference_only_dead_AT=True,live_GP_after_block=sorted(live[('i',57)]),private_reads_writes_disjoint=True)

def main():
    dest=O/'schedule-v23.json';assert not dest.exists()
    raw=payload(O/'candidate-v19-owner.o',FN);truth=payload(O/'original-v21.o',FN)
    refs={n for d in(raw[1],truth[1]) for rows in d.values() for _,n in rows}
    layouts=[]
    for k in range(5):
        s=dict(SYMBOLS)
        if k:
            low=(0x7ffc,0x8000,0xfffc,0x8000)[k-1]
            s.update({n:0x81000000+idx*0x20000+low for idx,n in enumerate(sorted(refs)) if n.startswith('D_')})
        if k==4:s['D_800BE9A8']=s['D_800AA838']
        layouts.append(prove(raw,truth,s))
    a=tuple(bound_blob(*raw,SYMBOLS));b=tuple(bound_blob(*truth,SYMBOLS))
    negatives=0
    for i in(40,47,49,50,52,53,54,56):
        changed=list(a);changed[i]^=1
        try: prove((struct.pack('>132I',*changed),{}),(struct.pack('>132I',*b),{}),SYMBOLS)
        except (AssertionError,TypeError): negatives+=1
        else:raise AssertionError(('Ineffective control',i))
    result=dict(passed=True,proof='uninterpreted FP result and ordered FCSR effect terms',binding_layouts=5,
        includes_public_global_alias=True,signed_HI_LO_carries=True,changed_block=[36,56],differences=20,
        instruction_multiset_equal=True,unchanged_exterior_words=111,effective_negative_controls=negatives,
        completed_execution_domain='ordinary memory with private O32 frame and valid incoming homes',
        raw_precise_fault_or_FP_trap_prefix_equivalence_claimed=False,source_installed=False,matching_credit=0,
        details=layouts[0])
    dest.write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result),flush=True)
if __name__=='__main__':main()
