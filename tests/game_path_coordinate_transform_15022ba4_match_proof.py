"""Independent expression, call-snapshot and byte-write proof on qualified paths.

Coordinates, angle records, origin and actor/link positions have independent
tags. Only finite two-operand ADD/MUL commute; association and NEG placement
remain observable. Pointer/control paths are concrete. No all-input, trapping
FCSR, asynchronous memory, hardware or gameplay proof is claimed.
"""
from tools.tests.game_path_coordinate_transform_15022ba4_match_model import *
from collections import Counter
from tools.experiments.game_timed_point_effect_15156b54_block import byte,combine
class DAG:
    def __init__(self):self.nodes=[];self.ids={}
    def node(self,op,*args):
        if all(isinstance(a,int)for a in args):
            if op=='ADD':return add(*args)
            if op=='SUB':return sub(*args)
            if op=='MUL':return mul(*args)
            if op=='NEG':return neg(args[0])
            if op=='I2F':return F(signed(args[0]))
            if op=='TRUNC':return cvt(args[0])
            if op=='LOW':return args[1]&((1<<args[0])-1)
            if op=='SX':return U(((args[1]&((1<<args[0])-1))^(1<<(args[0]-1)))-(1<<(args[0]-1)))
            if op=='SLL':return U(args[1]<<args[0])
            if op=='SRA':return U(signed(args[1])>>args[0])
            if op=='IADD':return U(sum(args))
            if op=='AND':return args[0]&args[1]
        if op in('SX','LOW'):
            n,v=args
            if isinstance(v,tuple)and v[0]=='LOW'and v[1]==n:v=v[2];args=(n,v)
            if isinstance(v,tuple)and v[0]=='E':
                inner=self.nodes[v[1]]
                if inner[0]in('SX','LOW')and inner[1]==n:
                    if op==inner[0]:return v
                    return self.node(op,n,inner[2])
        if op=='SRA'and args[0]==16 and isinstance(args[1],tuple)and args[1][0]=='E':
            inner=self.nodes[args[1][1]]
            if inner[:2]==('SLL',16):return self.node('SX',16,inner[2])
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
        super().__init__(words,c);self.memory=WrittenMemory(self.memory);self.dag=dag;self.sm=dict(self.memory);self.sr=self.r[:];self.sf=self.f[:];self.symbolic_calls=[];self.write_epochs=[[]];self.predicates=[]
        for g in range(2):
            for j in range(30):
                for k in range(8):
                    p=POINTS+2048*g+64*j+8*k
                    for off in(0,2,4):self.sput(p+off,dag.node('HALF_INPUT',p+off),2,False)
                    p=EVENTS+2048*g+64*j+8*k;self.sput(p,dag.node('FLOAT_INPUT',p),4,False)
        for off in(20,24,28):self.sput(ACTOR+off,dag.node('FLOAT_INPUT',ACTOR+off),4,False)
        for p in(0x800C358C,0x800C358E,0x800C3590,LINKED+16,LINKED+18,LINKED+20):self.sput(p,dag.node('HALF_INPUT',p),2,False)
        self.sput(0x800C3594,dag.node('FLOAT_INPUT',0x800C3594),4,False)
    def sget(self,p,n):
        v=combine([self.sm[p+j]for j in range(n)])
        return self.dag.node('LOW',v[1],v[2])if isinstance(v,tuple)and v[0]=='LOW'else v
    def sput(self,p,v,n,record=True):
        for j in range(n):self.sm[p+j]=byte(v,j,n)
        if record and not STACK-512<=p<STACK+512:self.write_epochs[-1].append((p,n,self.sget(p,n)))
    def record_call(self,t):
        super().record_call(t)
        a=(self.sf[12],)if t in(COS,SIN)else tuple(self.sr[4+j]for j in range(4 if t==SET else 1))
        self.symbolic_calls.append((t,a));self.write_epochs.append([])
    def hook(self,t):
        self.memory.written.clear();super().hook(t)
        for p in self.memory.written:self.sm[p]=self.memory[p]
        for reg in(1,2,3,*range(4,16),24,25):self.sr[reg]=self.r[reg]
        self.sf[:20]=self.f[:20]
        if t in(COS,SIN):self.sf[0]=self.dag.node('OPAQUE_MATH_RETURN',t,*self.symbolic_calls[-1][1])
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        imm=((w&65535)^32768)-32768;p=U(self.r[rs]+imm);sr,sf=self.sr[:],self.sf[:];super().execute(w)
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
                elif fn==6:self.sf[fd]=sf[fs]
                elif fn==7:self.sf[fd]=self.dag.node('NEG',sf[fs])
                elif fn in(13,36):self.sf[fd]=self.dag.node('TRUNC',sf[fs])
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
    assert a.calls==b.calls and a.symbolic_calls==b.symbolic_calls,(c,'symbolic calls',a.symbolic_calls,b.symbolic_calls)
    aa,bb=public(a.sm),public(b.sm);assert aa==bb,(c,'symbolic public',[(hex(p),aa.get(p),bb.get(p))for p in sorted(aa.keys()|bb.keys())if aa.get(p)!=bb.get(p)][:8])
    def orders(epoch):
        out={}
        for p,n,v in epoch:
            for j in range(n):out.setdefault(p+j,[]).append(byte(v,j,n))
        return out
    assert [orders(e)for e in a.write_epochs]==[orders(e)for e in b.write_epochs],(c,'per-byte own-write order between opaque calls')
    return len(dag.nodes)
def main():
    dest=O/'proof-v24.json';assert not dest.exists()and json.loads((O/'model-v23.json').read_bytes())['passed'];truth=struct.unpack('>432I',(O/'original-target.bin').read_bytes());raw=bound_blob(*payload(O/'candidate-final-v23-owner.o',FN),dict(SYMBOLS,**{'.rodata':0x800969E0}))
    allrows=[Case(**c)for c in json.loads((O/'cases-v23.json').read_bytes())];rows=[c for c in allrows if c.seed%5==0 or(c.mutation and c.kind==7 and c.origin==0)];checked=[]
    for j,c in enumerate(rows):
        checked.append(dict(case=c.__dict__,nodes=compare_expressions(raw,truth,c)))
        if j%25==0:print('SYMBOLIC',j,flush=True)
    row=dict(passed=True,scope=__doc__,cases=checked,independent_signed_half_and_float_inputs=True,opaque_math_arguments_and_result_tags=True,actual_origin_setter_connected=True,FP_association_NEG_and_per_byte_write_epochs_equal=True,finite_case_bound_pointer_control_paths_only=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='cases'}),flush=True)
if __name__=='__main__':main()
