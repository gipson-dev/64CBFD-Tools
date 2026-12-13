"""Shadow FP/integer-cast expressions along concrete bounded control paths.

Each initialized public float word is independent. Expressions preserve IEEE
operation association; only the two operands of finite ADD/MUL commute. Casts
and call arguments remain symbolic too. Branch outcomes are case-bound, so
this is not arbitrary-pointer/FCSR or all-control enumeration.
"""
from tools.tests.game_sequence_apply_15020ec4_match_model import *
from tools.experiments.game_timed_point_effect_15156b54_block import byte,combine
class DAG:
    def __init__(self):self.nodes=[];self.ids={}
    def node(self,op,*args):
        if all(isinstance(a,int)for a in args):
            if op=='ADD':return add(*args)
            if op=='MUL':return mul(*args)
            if op=='NEG':return args[0]^0x80000000
            if op=='TRUNC':return trunc(args[0])&0xFFFFFFFF
            if op=='TO_FLOAT':return F(signed(args[0]))
            if op=='SLL':return(args[1]<<args[0])&0xFFFFFFFF
            if op=='SRA':return(signed(args[1])>>args[0])&0xFFFFFFFF
            if op=='AND':return args[0]&args[1]
        if op in('ADD','MUL'):args=tuple(sorted(args,key=repr))
        if op=='SRA' and isinstance(args[1],tuple)and args[1][0]=='E':
            q=self.nodes[args[1][1]]
            if q[:2]==('SLL',args[0]):op,args='SX',(32-args[0],q[2])
        key=(op,*args)
        if key not in self.ids:self.ids[key]=len(self.nodes);self.nodes.append(key)
        return('E',self.ids[key])
class Shadow(Oracle):
    def __init__(self,words,c,dag):
        super().__init__(words,fixture(c),c);self.dag=dag;self.sm=dict(self.memory);self.sr=self.r[:];self.sf=self.f[:];self.symbolic_calls=[];self.shadow_writes=[];self.write_epochs=[[]];self.predicates=[]
        for g in range(2):
            for j in range(-128,384):
                for off in(0,4,8,12,16,20,24,28,32,52,56,60,64):self.sput(value_base(g)+68*j+off,dag.node('INPUT',value_base(g)+68*j+off),4,False)
        for off in(20,24,28):self.sput(ACTOR+off,dag.node('INPUT',ACTOR+off),4,False)
        for off in(8,20,24,28,32,36,40,44,48,52):self.sput(0x800C3600+off,dag.node('INPUT',0x800C3600+off),4,False)
    def sget(self,p,n):return combine([self.sm[p+j]for j in range(n)])
    def sput(self,p,v,n,record=True):
        for j in range(n):self.sm[p+j]=byte(v,j,n)
        if record and not STACK-1024<=p<STACK+512:
            row=(p,n,self.sget(p,n));self.shadow_writes.append(row);self.write_epochs[-1].append(row)
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        imm=((w&65535)^32768)-32768;p=(self.r[rs]+imm)&0xFFFFFFFF;sr,sf=self.sr[:],self.sf[:]
        super().execute(w)
        # Concrete instructions reset their destination tag; symbolic transfers
        # and arithmetic below then restore the independently derived expression.
        if op in(8,9,10,11,12,13,14,15,32,33,35,36,37):self.sr[rt]=self.r[rt]
        if op==0 and fn in(0,2,3,4,6,7,16,18,32,33,34,35,36,37,38,39,42,43):self.sr[rd]=self.r[rd]
        if op in(32,33,35,36,37,49):
            n=1 if op in(32,36)else 2 if op in(33,37)else 4;v=self.sget(p,n)
            if op==49:self.sf[rt]=v
            elif not isinstance(v,int):self.sr[rt]=v if op in(35,36,37)else self.dag.node('SX',n*8,v)
        elif op in(40,41,43,57):self.sput(p,sf[rt]if op==57 else sr[rt],{40:1,41:2,43:4,57:4}[op])
        elif op in(53,61):
            if op==61:self.sput(p,sf[rt+1],4);self.sput(p+4,sf[rt],4)
            else:self.sf[rt+1]=self.sget(p,4);self.sf[rt]=self.sget(p+4,4)
        elif op==17:
            fs,fd=rd,sa
            if rs==0:self.sr[rt]=sf[fs]
            elif rs==4:self.sf[fs]=sr[rt]
            elif rs==16:
                if fn in(0,2):self.sf[fd]=self.dag.node('ADD'if fn==0 else'MUL',sf[fs],sf[rt])
                elif fn==6:self.sf[fd]=sf[fs]
                elif fn==7:self.sf[fd]=self.dag.node('NEG',sf[fs])
                elif fn==13:self.sf[fd]=self.dag.node('TRUNC',sf[fs])
                elif fn in(50,60,62):
                    a,b=sf[fs],sf[rt]
                    if fn==50:a,b=sorted((a,b),key=repr)
                    self.predicates.append((fn,a,b,bool(self.condition)))
                else:raise AssertionError(('unhandled FP',hex(w)))
            elif rs==20 and fn==32:self.sf[fd]=self.dag.node('TO_FLOAT',sf[fs])
        elif op==0:
            if fn in(33,37)and sr[rt]==0:self.sr[rd]=sr[rs]
            elif fn in(33,37)and sr[rs]==0:self.sr[rd]=sr[rt]
            elif fn in(0,3)and not isinstance(sr[rt],int):self.sr[rd]=self.dag.node('SLL'if fn==0 else'SRA',sa,sr[rt])
            elif fn==36 and(not isinstance(sr[rs],int)or not isinstance(sr[rt],int)):self.sr[rd]=self.dag.node('AND',sr[rs],sr[rt])
        elif op==12 and not isinstance(sr[rs],int):self.sr[rt]=self.dag.node('AND',sr[rs],w&65535)
        self.sr[0]=0
    def record_call(self,t):
        super().record_call(t);n=SIGNATURES[t];args=tuple(self.sr[4+i]if i<4 else self.sget(self.r[29]+4*i,4)for i in range(n))
        packet=tuple(self.sget(0x800C3600+4*i,4)for i in range(14))if t==COMMAND and self.calls[-1][1][1]==7 else()
        self.symbolic_calls.append((t,args,packet));self.write_epochs.append([])
    def hook(self,t):
        before=dict(self.memory);super().hook(t)
        for p,v in self.memory.items():
            if v!=before.get(p):self.sm[p]=v
        for j in(1,2,3,*range(4,16),24,25):self.sr[j]=self.r[j]
        self.sf[:20]=self.f[:20]
def proof_cases():
    rows=[Case(count=0),Case(gate=0),Case(count=8,kind=-1)]
    rows += [Case(count=3,kind=1,submode=s,pattern=p,reference=r,cached=255 if p&1 else 0,group=p&1)for s,p,r in itertools.product(range(5),(0,1,3,5,6),(-128,1))]
    rows += [Case(count=3,kind=k,pattern=p,mutation=u,reference=255,phase=8 if p&1 else 0)for k,p,u in itertools.product((2,3,4,5),(0,3,7,9),(0,2))]
    return [replace(c,seed=j)for j,c in enumerate(rows)]
def compare_expressions(raw,truth,c):
    dag=DAG();a=Shadow(truth,c,dag);b=Shadow(raw,c,dag);a.run();b.run()
    assert a.calls==b.calls and a.symbolic_calls==b.symbolic_calls,(c,'symbolic calls',[(j,x,y)for j,(x,y)in enumerate(zip(a.symbolic_calls,b.symbolic_calls))if x!=y][:2])
    aa,bb=public(a.sm),public(b.sm);assert aa==bb,(c,'symbolic public',[(hex(p),aa.get(p),bb.get(p))for p in sorted(aa.keys()|bb.keys())if aa.get(p)!=bb.get(p)][:4])
    def byte_orders(epoch):
        orders={}
        for p,n,value in epoch:
            for j in range(n):orders.setdefault(p+j,[]).append(byte(value,j,n))
        return orders
    assert [byte_orders(e)for e in a.write_epochs]==[byte_orders(e)for e in b.write_epochs],(c,'per-byte write sequences between calls')
    assert Counter(a.predicates)==Counter(b.predicates),(c,'symbolic FP predicates',Counter(a.predicates)-Counter(b.predicates),Counter(b.predicates)-Counter(a.predicates))
    return len(dag.nodes)
def main():
    dest=O/'proof-v14.json';assert not dest.exists();truth,raw=roots();rows=[]
    for c in proof_cases():rows.append(dict(case=c.__dict__,nodes=compare_expressions(raw,truth,c)))
    row=dict(passed=True,scope=__doc__,cases=rows,independent_public_float_inputs=True,integer_casts_and_exact_call_arguments_symbolic=True,all_public_float_expression_bytes_and_per_byte_write_sequences_between_calls_equal=True,symbolic_FP_predicates_equal=True,disjoint_public_writes_may_reorder_inside_one_call_epoch=True,raw_fault_or_asynchronous_store_order_not_claimed=True,raw_words=562,retail_words=562,frame=200,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='cases'}),flush=True)
if __name__=='__main__':main()
