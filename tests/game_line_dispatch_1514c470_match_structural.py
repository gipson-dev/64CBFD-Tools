"""Symbolic prefix and single-iteration proof with a parameterized loop invariant."""
from tools.experiments.game_line_dispatch_1514c470_match import *
from collections import Counter
from copy import deepcopy
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,fields
ENTRY=0x1514c470;SP=0x40000;HEADER=('i',75)
def bad(x):return isinstance(x,tuple)and(x[0]=='UNSPECIFIED'or any(bad(v)for v in x))
def calc(op,a,b):
    assert not bad(a)and not bad(b),(op,a,b)
    if isinstance(a,int)and isinstance(b,int):
        if op=='add':return(a+b)&0xffffffff
        if op=='or':return a|b
        if op=='and':return a&b
        if op=='shl':return(a<<b)&0xffffffff
        if op=='sra':return(((a^0x80000000)-0x80000000)>>b)&0xffffffff
    if op in('add','or')and b==0:return a
    if op in('add','or')and a==0:return b
    return(op,a,b)
def initial():
    gp=[('ENTRY_GP',i)for i in range(32)];gp[0]=0;gp[29]=SP;gp[6]=('ARG',2);gp[7]=('ARG',3)
    fp=[('ENTRY_FP',i)for i in range(32)];fp[12]=('ARG',0);fp[14]=('ARG',1)
    mem={SP+4*i:('ARG',i)for i in range(4,12)}
    return dict(gp=gp,fp=fp,mem=mem,cc=None,conditions=[],calls=[],fp_events=[],visited=[],epoch=0)
def load(st,p):return st['mem'].get(p,('MEMORY',p,st['epoch']))
def ins(st,w,i):
    op,rs,rt,rd,sa,fn,imm=fields(w);g,f,m=st['gp'],st['fp'],st['mem'];st['visited'].append(i)
    if op==0:
        if fn==0:g[rd]=calc('shl',g[rt],sa)
        elif fn==3:g[rd]=calc('sra',g[rt],sa)
        elif fn in(33,37):g[rd]=calc('add'if fn==33 else'or',g[rs],g[rt])
        elif fn==9:g[rd]=ENTRY+4*i+8
        else:assert fn==8,hex(w)
    elif op==9:g[rt]=calc('add',g[rs],imm)
    elif op==12:g[rt]=calc('and',g[rs],w&65535)
    elif op==15:g[rt]=(w&65535)<<16
    elif op in(35,36,43,49,53,57,61):
        p=calc('add',g[rs],imm)
        if op==35:g[rt]=load(st,p)
        elif op==36:
            assert isinstance(p,int)and p in(SP+31,SP+47)
            g[rt]=('LOW_U8',('ARG',(p-SP)//4))
        elif op==43:m[p]=g[rt]
        elif op in(49,53):
            f[rt]=load(st,p)
            if op==53:f[rt+1]=load(st,calc('add',p,4))
        else:
            assert not bad(f[rt]);m[p]=f[rt]
            if op==61:m[calc('add',p,4)]=f[rt+1]
    elif op==17:
        if rs==4:f[rd]=g[rt]
        elif rs==0:g[rt]=f[rd]
        elif rs==8:pass
        else:
            assert rs==16 and fn in(0,1,2,3,6,13,60),hex(w)
            args=(f[rd],)if fn in(6,13)else(f[rd],f[rt]);assert not bad(args),(i,args)
            value=args[0]if fn==6 else('FP',fn,*args)
            if fn==60:st['cc']=value
            else:f[sa]=value
            if fn!=6:st['fp_events'].append(value)
    else:assert op in(4,20),hex(w)
    g[0]=0
def pred(st,w):
    op,rs,rt,rd,sa,fn,imm=fields(w)
    return st['cc']if op==17 else('EQ',st['gp'][rs],st['gp'][rt])
def call(st):
    g,f,m=st['gp'],st['fp'],st['mem'];args=tuple(g[4:8])+tuple(load(st,g[29]+4*i)for i in range(4,15))
    assert not bad(args);st['calls'].append((g[2],args));st['epoch']+=1
    for r in(1,2,3,*range(4,16),24,25):g[r]=('UNSPECIFIED',st['epoch'],r)
    for r in range(20):f[r]=('UNSPECIFIED',st['epoch'],r)
    for r in range(4):m[g[29]+4*r]=('CALLEE_HOME',st['epoch'],r)
    g[2]=('CALL_RETURN',st['epoch']);st['cc']=('UNSPECIFIED',st['epoch'],'CC')
def run(cfg,state,start,cut):
    todo=[(start,deepcopy(state),0)];ends=[]
    while todo:
        n,st,steps=todo.pop();assert steps<160,(n,steps)
        if n==HEADER and cut and steps:ends.append(('loop',st));continue
        k,i,*_=n
        if k=='r':ends.append(('return',st));continue
        if k in('i','d'):ins(st,cfg.words[i],i)
        elif k=='c':call(st)
        else:raise AssertionError(n)
        outs=cfg.edges[n]
        for j,dest in enumerate(outs):
            s=deepcopy(st)
            if len(outs)>1:s['conditions'].append((i,pred(st,cfg.words[i]),j==0))
            todo.append((dest,s,steps+1))
    return ends
def projection(st,raw,kind):
    g,f,m=st['gp'],st['fp'],st['mem']
    public=tuple(sorted(((p,v)for p,v in m.items()if not(isinstance(p,int)and SP-168<=p<SP)),key=repr))
    if kind=='return':
        assert g[29]==SP and g[31]==('ENTRY_GP',31)
        assert all(g[r]==('ENTRY_GP',r)for r in(*range(16,24),28,30))
        assert f[20:]==[('ENTRY_FP',r)for r in range(20,32)]
        body=('restored',)
    else:
        regs=(24,26,20,22,2,12,14,28,30,16)if raw else(20,22,24,26,2,12,14,28,30,16)
        body=(tuple(g[r]for r in(16,17,18,19,20,29)),tuple(f[r]for r in regs),tuple(load(st,SP+4*i)for i in range(3)))
    return(kind,tuple(st['conditions']),tuple(st['calls']),tuple(sorted(Counter(map(repr,st['fp_events'])).items())),public,body)
def main():
    assert not(O/'structural-v8.json').exists()
    truth=tuple(struct.unpack('>130I',(O/'original-target.bin').read_bytes()));raw=tuple(bound_blob(*payload(O/'selected-v10-owner.o',FN),SYMBOLS))
    a,b=CFG(truth,ENTRY),CFG(raw,ENTRY);assert a.edges==b.edges and a.calls==b.calls
    assert truth[0]==raw[0]==0x27bdff58
    prefixes=[run(cfg,initial(),cfg.start,True)for cfg in(a,b)]
    assert [sorted(map(repr,[projection(st,j==1,k)for k,st in ends]))for j,ends in enumerate(prefixes)][0]==[sorted(map(repr,[projection(st,j==1,k)for k,st in ends]))for j,ends in enumerate(prefixes)][1]
    # The loop invariant contains arbitrary count/points/deltas/ordinal/table,
    # stable start homes, extras and context. Prefix expressions parameterize
    # every such input. The one-iteration transition reads no other live state.
    ends=[]
    for j,cfg in enumerate((a,b)):
        found=[]
        for kind,st in prefixes[j]:
            if kind=='return':found.append((kind,st));continue
            # Begin at the header, then stop at the very next backedge.
            found.extend(run(cfg,st,HEADER,True))
        ends.append(found)
    left=sorted(map(repr,[projection(st,False,k)for k,st in ends[0]]));right=sorted(map(repr,[projection(st,True,k)for k,st in ends[1]]));assert left==right
    visited=set(i for _,st in ends[0]for i in st['visited']);assert visited==set(range(130))-{52},sorted(set(range(130))-visited)
    assert len(ends[0])==11 and sum(k=='loop'for k,_ in ends[0])==4
    assert same_functions(O/'baseline-v5-owner.o',O/'selected-v10-owner.o',(FN,))==35
    assert normalized_pools(O/'baseline-v5-owner.o')==normalized_pools(O/'selected-v10-owner.o')
    q=dict(passed=True,retail_and_raw_words=130,frame=168,same_CFG_and_calls=True,prefix_paths=3,single_iteration_outcomes=11,inductive_backedge_cases=4,
           executable_words=129,unreachable_retained_word=52,all_35_other_raw_functions_and_pools_fixed=True,
           ordered_operands_each_FP_operation_equal=True,independent_FP_scheduling_compared_as_multiset=True,all_branch_predicates_and_callback_arguments_equal=True,
           all_saved_GP_FP_and_SP_RA_restored_on_every_return=True,private_step_spill_bijection=[[0x98,0x90],[0x94,0x94],[0x90,0x98]],
           stable_unpassed_start_homes_and_loop_invariant_equal=True,opaque_callback_clobbers_and_outgoing_homes_modeled=True,
           hardware_FCSR_trap_order_not_claimed=True,source_installed=False,matching_credit=0)
    (O/'structural-v8.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
