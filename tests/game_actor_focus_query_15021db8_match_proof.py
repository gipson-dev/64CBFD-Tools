"""Independent expression identities on finite case-bound control paths.

All accessed public float fields and signed height inputs have independent tags.
ADD may commute in the stated finite-intermediate domain. No reassociation,
arbitrary-pointer enumeration, hardware/FCSR or physical fault proof is claimed.
"""
from tools.tests.game_actor_focus_query_15021db8_match_model import *
from collections import Counter
from tools.experiments.game_timed_point_effect_15156b54_block import byte,combine
class DAG:
    def __init__(self):self.nodes=[];self.ids={}
    def node(self,op,*args):
        if all(isinstance(a,int)for a in args):
            if op=='ADD':return fadd(*args)
            if op=='I2F':return bits(float(signed(args[0])))
            if op=='SUB':return sub(*args)
            if op=='MUL':return mul(*args)
            if op=='SQRT':return sqrt(args[0])
            if op=='TRUNC':return math.trunc(floating(args[0]))&0xFFFFFFFF
            if op=='IADD':return U(sum(args))
            if op=='AND':return args[0]&args[1]
            if op=='SLL':return U(args[1]<<args[0])
            if op=='SRA':return U(signed(args[1])>>args[0])
        if op in('ADD','MUL','IADD','AND'):args=tuple(sorted(args,key=repr))
        key=(op,*args)
        if key not in self.ids:self.ids[key]=len(self.nodes);self.nodes.append(key)
        return('E',self.ids[key])
class WrittenMemory(dict):
    def __init__(self,*a):super().__init__(*a);self.written=set()
    def __setitem__(self,p,v):super().__setitem__(p,v);self.written.add(p)
    def update(self,*a,**kw):
        for p,v in dict(*a,**kw).items():self[p]=v
class Shadow(Oracle):
    def __init__(self,words,c,dag):
        super().__init__(words,fixture(c),c);self.memory=WrittenMemory(self.memory);self.dag=dag;self.sm=dict(self.memory);self.sr=self.r[:];self.sf=self.f[:];self.symbolic_calls=[];self.write_epochs=[[]];self.predicates=[]
        for g in range(2):
            for j in range(-128,384):
                for off in(0,4,8,36,40,44):self.sput(record_base(g)+68*j+off,dag.node('INPUT',record_base(g)+68*j+off),4,False)
        for off in(0x2F8,0x2FC,0x300):self.sput(CAMERA+off,dag.node('INPUT',CAMERA+off),4,False)
        for j in range(256):self.sput(KEYS+8*j+6,dag.node('SIGNED_HALF_INPUT',KEYS+8*j+6),2,False)
    def sget(self,p,n):return combine([self.sm[p+j]for j in range(n)])
    def sput(self,p,v,n,record=True):
        for j in range(n):self.sm[p+j]=byte(v,j,n)
        if record and not STACK-256<=p<STACK+512:self.write_epochs[-1].append((p,n,self.sget(p,n)))
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        imm=((w&65535)^32768)-32768;p=U(self.r[rs]+imm);sr,sf=self.sr[:],self.sf[:]
        super().execute(w)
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
            elif rs==2:self.sr[rt]=self.r[rt]
            elif rs==4:self.sf[fs]=sr[rt]
            elif rs==20 and fn==32:self.sf[fd]=self.dag.node('I2F',sf[fs])
            elif rs==16:
                if fn in(0,1,2):self.sf[fd]=self.dag.node({0:'ADD',1:'SUB',2:'MUL'}[fn],sf[fs],sf[rt])
                elif fn==4:self.sf[fd]=self.dag.node('SQRT',sf[fs])
                elif fn==6:self.sf[fd]=sf[fs]
                elif fn in(13,36):self.sf[fd]=self.dag.node('TRUNC',sf[fs])
                elif fn in(50,60,62):
                    a,b=sf[fs],sf[rt]
                    if fn==50:a,b=sorted((a,b),key=repr)
                    self.predicates.append((fn,a,b,bool(self.condition)))
                else:raise AssertionError(('unhandled symbolic FP',hex(w)))
        elif op==0:
            if fn in(33,37)and sr[rt]==0:self.sr[rd]=sr[rs]
            elif fn in(33,37)and sr[rs]==0:self.sr[rd]=sr[rt]
            elif fn==33 and(not isinstance(sr[rs],int)or not isinstance(sr[rt],int)):self.sr[rd]=self.dag.node('IADD',sr[rs],sr[rt])
            elif fn in(0,3)and not isinstance(sr[rt],int):self.sr[rd]=self.dag.node('SLL'if fn==0 else'SRA',sa,sr[rt])
            elif fn==36 and(not isinstance(sr[rs],int)or not isinstance(sr[rt],int)):self.sr[rd]=self.dag.node('AND',sr[rs],sr[rt])
        elif op==9 and not isinstance(sr[rs],int):self.sr[rt]=self.dag.node('IADD',sr[rs],U(imm))
        elif op==12 and not isinstance(sr[rs],int):self.sr[rt]=self.dag.node('AND',sr[rs],w&65535)
        self.sr[0]=0

def compare_expressions(raw,truth,c):
    dag=DAG();a,b=Shadow(truth,c,dag),Shadow(raw,c,dag);a.run();b.run()
    assert a.calls==b.calls and a.symbolic_calls==b.symbolic_calls,(c,'symbolic calls',[(j,x[0:2],y[0:2])for j,(x,y)in enumerate(zip(a.symbolic_calls,b.symbolic_calls))if x!=y][:2])
    aa,bb=public(a.sm),public(b.sm);assert aa==bb,(c,'symbolic public',[(hex(p),aa.get(p),bb.get(p))for p in sorted(aa.keys()|bb.keys())if aa.get(p)!=bb.get(p)][:4])
    def orders(epoch):
        out={}
        for p,n,v in epoch:
            for j in range(n):out.setdefault(p+j,[]).append(byte(v,j,n))
        return out
    assert [orders(e)for e in a.write_epochs]==[orders(e)for e in b.write_epochs],(c,'per-byte own-write order between calls')
    assert Counter(a.predicates)==Counter(b.predicates),(c,'FP predicates',Counter(a.predicates)-Counter(b.predicates),Counter(b.predicates)-Counter(a.predicates))
    return len(dag.nodes)

def proof_cases():
    rows=[Case(enabled=0),Case(count=0),Case(gates=1),Case(kind=65535),Case(identity=0)]
    rows += [Case(count=30,selected=29,group=g,primary=sel,reference=ref,height=height,alias=a)for g,sel,ref,height,a in itertools.product((0,1),(0,254),(-128,127),(-32768,32767),range(7))if (g+sel+ref+height+a)%11==0]
    rows += [Case(count=30,selected=29,group=g,fallback=sel,reference=ref,height=height,alias=a)for g,sel,ref,height,a in itertools.product((0,1),(0,254),(0,-128),(-32768,32767),range(7))if (g+sel+ref+height+a)%7==0]
    rows += [Case(group=g,alias=a)for g,a in itertools.product((0,1),range(7))]
    return [replace(c,seed=j)for j,c in enumerate(rows)]
def main():
    dest=O/'proof-v15.json';assert not dest.exists()and json.loads((O/'model-v14.json').read_bytes())['passed']
    truth,raw=roots();rows=[]
    for c in proof_cases():rows.append(dict(case=c.__dict__,nodes=compare_expressions(raw,truth,c)))
    row=dict(passed=True,scope=__doc__,cases=rows,independent_public_float_and_signed_height_inputs=True,signed_half_to_float_conversion_symbolic=True,FP_association_and_per_byte_write_order_equal=True,bounded_concrete_pointer_control_paths_only=True,all_pointer_control_FCSR_and_hardware_not_claimed=True,raw_words=155,retail_words=155,frame=8,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='cases'}),flush=True)
if __name__=='__main__':main()
