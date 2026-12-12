"""Symbolic FP expression comparison for ordinary disjoint caller storage.

Coordinates at the proved child's twelve private output words are independent
finite signed-key floats in [-32768,32767]. ADD/MUL commute their two operands;
association is never changed. FCSR/traps and private/public aliases are outside
this proof. The zero-distance diamond is merged with an explicit ITE, so each
sample may independently have zero or nonzero distance. Pointer/control cases
are bounded; the FP values themselves are symbolic and never fixture numbers.
"""
from tools.tests.game_path_lengths_15020388_match_model import *
from collections import Counter
from tools.experiments.game_timed_point_effect_15156b54_block import byte,combine
class DAG:
    def __init__(self):self.nodes=[];self.ids={}
    def node(self,op,*args):
        if op in('ADD','MUL','EQ'):args=tuple(sorted(args,key=repr))
        key=(op,*args)
        if key not in self.ids:self.ids[key]=len(self.nodes);self.nodes.append(key)
        return('E',self.ids[key])
    def floating(self,op,a,b=None):
        if isinstance(a,int)and(b is None or isinstance(b,int)):
            x=floating(a)
            if op=='SQRT':return bits(math.sqrt(x))
            return fp(a,b,{'ADD':'+','SUB':'-','MUL':'*'}[op])
        return self.node(op,a)if b is None else self.node(op,a,b)
    def ite(self,c,a,b):return a if a==b else self.node('ITE',c,a,b)
class Symbolic(Oracle):
    def __init__(self,words,c,dag):
        self.dag=dag;self.proof_reads=[];self.proof_stores=[];self.private_writes=[];self.zero_merges=0;self.symbolic_calls=0
        super().__init__(words,fixture(c),c);self.c=c
        for p in list(self.code):
            if CHILD<=p<CHILD+928:del self.code[p]
    def private(self,p):return STACK-768<=p<STACK+512
    def get(self,p,n):
        values=[self.memory[p+i]for i in range(n)];v=combine(values)
        if not self.private(p):self.proof_reads.append((p,n,v))
        return v
    def put(self,p,v,n):
        for i in range(n):self.memory[p+i]=byte(v,i,n)
        if self.private(p):self.private_writes.append((p,n,v))
        else:self.proof_stores.append((p,n,v))
    def execute(self,w):
        op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        imm=((w&65535)^32768)-32768
        if op in(53,61):
            p=(self.r[rs]+imm)&0xFFFFFFFF;assert not(rt&1)and not(p&7)
            if op==61:self.put(p,self.f[rt+1],4);self.put(p+4,self.f[rt],4)
            else:self.f[rt+1]=self.get(p,4);self.f[rt]=self.get(p+4,4)
        elif op==17 and rs==16:
            a,b=self.f[fs],self.f[rt]
            if fn in(0,1,2,4):self.f[fd]=self.dag.floating({0:'ADD',1:'SUB',2:'MUL',4:'SQRT'}[fn],a,None if fn==4 else b)
            elif fn==50:self.condition=(floating(a)==floating(b))if isinstance(a,int)and isinstance(b,int)else self.dag.node('EQ',a,b)
            elif fn==62:assert isinstance(a,int)and isinstance(b,int);self.condition=floating(a)<=floating(b)
            elif fn==6:self.f[fd]=a
            else:raise AssertionError(('unsupported FP',hex(w)))
        else:super().execute(w)
    def hook(self,t):
        assert t==CHILD;args=self.calls[-1][1];assert args[0]==STACK+self.c.phase-56
        for j in range(12):self.put(args[0]+4*j,self.dag.node('KEY',args[2],j),4)
        self.symbolic_calls+=1
        for j in range(4):self.put(self.r[29]+4*j,0xB5000000+self.symbolic_calls*4+j,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+self.symbolic_calls*32+reg
        self.f[:20]=[0xA5000000+self.symbolic_calls*32+j for j in range(20)]
        self.hi,self.lo=0xA5000010,0xA5000011
    def merge_zero(self,pc,w):
        # Only an FP zero-test diamond may be merged. Its fallthrough is a
        # sqrt, private-total reload/add/store; no public writes/calls/branches.
        assert w>>26==17 and(w>>21&31)==8 and(w>>16&31)==1
        target=pc+4+4*(((w&65535)^32768)-32768);assert target==pc+24
        self.execute(self.code[pc+4]);old_f=self.f[:];old_mem=dict(self.memory);old_w=len(self.proof_stores);old_p=len(self.private_writes);cond=self.condition
        for p in range(pc+8,target,4):
            v=self.code[p];assert v>>26 not in(0,1,2,3,4,5,6,7,20,21,22,23)
            self.visits.add(p);self.execute(v)
        changes=self.private_writes[old_p:];assert len(changes)==1 and changes[0][1]==4
        p,n,new=changes[0];assert p==STACK+self.c.phase-352+0xD8
        old=combine([old_mem[p+j]for j in range(4)])
        self.put(p,self.dag.ite(cond,old,new),4)
        self.f[:]=[self.dag.ite(cond,a,b)for a,b in zip(old_f,self.f)]
        assert len(self.proof_stores)==old_w,('unexpected public writes in zero diamond',old_w,self.proof_stores[old_w:],hex(p),hex(STACK),hex(self.entry));self.zero_merges+=1;return target
    def run(self):
        pc=self.entry
        for steps in range(100000):
            self.visits.add(pc);w=self.code[pc];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op==17 and rs==8 and not isinstance(self.condition,bool):pc=self.merge_zero(pc,w);continue
            if op==17 and rs==8:take,likely=self.condition==bool(rt&1),bool(rt&2)
            elif op in(1,4,5,6,7,20,21,22,23):
                if op==1:take,likely=((self.r[rs]^0x80000000)-0x80000000)>=0 if rt&1 else((self.r[rs]^0x80000000)-0x80000000)<0,bool(rt&2)
                else:
                    sv=((self.r[rs]&0xFFFFFFFF)^0x80000000)-0x80000000
                    take=sv<=0 if op in(6,22)else sv>0 if op in(7,23)else self.r[rs]==self.r[rt]
                    if op in(5,21):take=not take
                    likely=op in(20,21,22,23)
            else:take=None
            if take is not None:
                if take or not likely:self.visits.add(pc+4);self.execute(self.code[pc+4])
                pc=pc+4+4*(((w&65535)^32768)-32768)if take else pc+8
            elif op==3:
                target=(pc+4&0xF0000000)|((w&0x3FFFFFF)<<2);self.r[31]=pc+8;self.execute(self.code[pc+4]);self.record_call(target);self.hook(target);pc+=8
            elif op==0 and w&63==8:
                assert self.r[rs]==self.before[31];self.execute(self.code[pc+4]);self.visits.add(pc+4)
                assert all(self.r[i]==self.before[i]for i in(*range(16,24),28,29,30,31))and self.f[20:]==self.before_f[20:]
                return
            else:self.execute(w);pc+=4
        raise AssertionError('symbolic budget exhausted')
def compare(raw,truth,c):
    dag=DAG();a=Symbolic(truth,c,dag);b=Symbolic(raw,c,dag);a.run();b.run()
    assert a.calls==b.calls,(c,'calls')
    assert a.proof_stores==b.proof_stores,(c,'writes',a.proof_stores,b.proof_stores)
    assert public(a.memory)==public(b.memory),(c,'public bytes')
    assert Counter(a.proof_reads)==Counter(b.proof_reads),(c,'public read multiset',Counter(a.proof_reads)-Counter(b.proof_reads),Counter(b.proof_reads)-Counter(a.proof_reads))
    assert a.zero_merges==b.zero_merges and a.hi==b.hi and a.lo==b.lo,(c,'iteration count/HILO')
    if c.count>=2:
        for offset,size in((0xD8,4),(0xDC,48),(0x110,24),(0x128,48)):
            # Unused local data on all-linear paths remain their seeded bytes.
            p=STACK+c.phase-352+offset
            assert [a.memory[p+i]for i in range(size)]==[b.memory[p+i]for i in range(size)],(c,'named private payload',hex(offset))
    return a,b,dag
def main():
    dest=O/'proof-v27.json';assert not dest.exists();truth,raw=roots();rows=[];visits=set()
    for c in [Case(0,0),Case(1,1),Case(2,2,0,0),Case(3,3,0,0,1,2,8),Case(4,3,0,1),Case(5,5,0,2)]:
        a,b,d=compare(raw,truth,c);visits.update(a.visits)
        rows.append(dict(case=c.__dict__,symbolic_nodes=len(d.nodes),independent_coordinate_words=12*a.symbolic_calls,zero_diamonds_merged=a.zero_merges))
    row=dict(passed=True,scope=__doc__,cases=rows,original_words_visited=len([p for p in visits if ENTRY<=p<ENTRY+1264]),complete_bounded_symbolic_FP_no_numeric_coordinate_fixture=True,all_saved_ABI_and_public_write_order_read_multisets_equal=True,coefficient_sample_and_point_private_payloads_equal=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
