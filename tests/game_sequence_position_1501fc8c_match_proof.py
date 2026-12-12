"""Path-complete ordinary-object proof for the sequence-position candidate.

The index/group tables and six-float provider output are valid typed objects.
The provider writes the supplied frame and six points, may mutate public
memory arbitrarily, and may clobber every volatile register. Its two private
output objects are disjoint from public memory. Private addresses are roles
here; the fitted binary is checked separately for literal frame/access parity.
Public reads within each provider epoch are stable and may commute. Stores
and calls remain ordered. Float add/multiply commute on finite operands with
the ordinary rounding mode; subtraction/division preserve expression order.
No MMIO, asynchronous mutation, FCSR/traps or NaN-payload guarantee is made.
The API returns void, as established by the sole retail caller's continuation.
"""
from tools.experiments.game_sequence_position_1501fc8c_match import *
from tools.experiments.game_timed_point_effect_15156b54_block import Symbolic,add,mask,eq
from collections import Counter
import math

class NeedBranch(Exception):pass
def fvalue(w):return struct.unpack('>f',struct.pack('>I',w))[0]
def fp(op,a,b):
    return ('FP32',op,*sorted((a,b),key=repr))if op in(0,2)else('FP32',op,a,b)
def compare_fp(op,a,b):
    if isinstance(a,int)and isinstance(b,int):return fvalue(a)==fvalue(b)if op==50 else fvalue(a)<fvalue(b)
    return ('EQ_S',tuple(sorted((a,b),key=repr)))if op==50 else('LT_S',a,b)

class Position(Symbolic):
    def __init__(self,words,decisions):
        super().__init__(words,());self.decisions=decisions;self.visits=set();self.reads=[];self.before_f=self.f[:]
        self.r[4:8]=[('INDEX',),('PERCENTAGE',),('OUT_X',),('OUT_Y',)]
        self.put(('S',16),('OUT_Z',),4,False);self.put(('S',20),('GROUP',),4,False)
        self.initial=self.r[:];self.private=[]
    def get(self,p,n,record=True):
        value=super().get(p,n,False)
        if record and not(isinstance(p,tuple)and p[0]=='S'):self.reads.append((self.epoch,p,n,value))
        return value
    def instruction(self,w):
        op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==37:self.r[rt]=mask(self.get(add(self.r[rs],((w&65535)^32768)-32768),2),16)
        elif op==10:
            a=self.r[rs];imm=((w&65535)^32768)-32768
            self.r[rt]=int(((a^0x80000000)-0x80000000)<imm)if isinstance(a,int)else('LT_I32',a,imm)
        elif op==57:self.put(add(self.r[rs],((w&65535)^32768)-32768),self.f[rt],4)
        elif op==17 and rs==16 and fn in(0,1,2,3,6):self.f[sh]=self.f[rd]if fn==6 else fp(fn,self.f[rd],self.f[rt])
        elif op==17 and rs==16 and fn in(50,60):self.condition=compare_fp(fn,self.f[rd],self.f[rt])
        else:super().instruction(w)
        self.r[0]=0
    def call(self,target):
        assert target==SYMBOLS['func_1501F72C'],hex(target)
        args=(*self.r[4:8],self.get(add(self.r[29],16),4,False))
        points,frame=args[2],args[4];assert points[0]==frame[0]=='S'
        assert points[1]+24<=frame[1]or frame[1]+4<=points[1]
        self.private.append((points,frame))
        self.events.append(('CALL',target,(args[0],args[1],('POINTS',),args[3],('FRAME',))))
        for i in range(6):self.put(add(points,4*i),('POINT',i),4,False)
        self.put(frame,('FRAME',),4,False)
        self.epoch+=1;self.public={};self.calls+=1
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=('CLOBBER',self.calls,i)
        self.f[:20]=[('CLOBBER_F',self.calls,i)for i in range(20)]
        self.hi=self.lo=('CLOBBER_HILO',self.calls);self.r[2]=('INTERVAL',)
        for i in range(4):self.put(add(self.r[29],4*i),('HOME',self.calls,i),4,False)
    def decision(self,pred):
        if isinstance(pred,bool):return pred
        if pred not in self.decisions:raise NeedBranch(pred)
        answer=self.decisions[pred];self.path.append((pred,answer));return answer
    def run(self):
        i=0;steps=0
        while i<len(self.words):
            steps+=1;assert steps<400
            w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
            def delay():self.visits.add(i+1);self.instruction(self.words[i+1])
            if op==3:
                delay();self.r[31]=('LINK',self.calls+1);self.call(((w&0x3FFFFFF)<<2)|0x10000000);i+=2
            elif op==0 and w&63==8:
                target=self.r[rs];delay();assert target==self.initial[31]
                assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
                return(tuple(self.path),tuple(self.events),Counter(self.reads))
            elif op in(4,5)or(op==17 and rs==8):
                if op in(4,5):
                    a,b=self.r[rs],self.r[rt];pred=(a==b)if isinstance(a,int)and isinstance(b,int)else True if a==b else eq(a,b)
                    positive=op==4;likely=False
                else:pred=self.condition;positive=bool(rt&1);likely=bool(rt&2)
                truth=self.decision(pred);taken=truth==positive
                if taken or not likely:delay()
                i=i+1+(((w&65535)^32768)-32768)if taken else i+2
            else:self.instruction(w);i+=1
        raise AssertionError('No complete return')

def paths(words):
    pending=[{}];results={};visits=set();privates=set()
    while pending:
        decisions=pending.pop();machine=Position(words,decisions)
        try:row=machine.run()
        except NeedBranch as error:
            pred=error.args[0];assert pred not in decisions
            pending.extend((dict(decisions,**{})|{pred:False},dict(decisions,**{})|{pred:True}))
        else:
            key=tuple(sorted(row[0],key=repr));assert key not in results
            results[key]=row[1:];visits.update(machine.visits);privates.update(machine.private)
    return results,visits,privates

def streams(syms=SYMBOLS):
    a,ar=payload(O/'candidate-v8-owner.o',FN);b,br=payload(O/'original-reference-v11.o',FN)
    return tuple(bound_blob(a,ar,syms)),tuple(bound_blob(b,br,syms))

def compare(raw,truth):
    a,av,ap=paths(raw);b,bv,bp=paths(truth)
    assert a.keys()==b.keys(),('Path conditions',set(a)-set(b),set(b)-set(a))
    for key in a:assert a[key]==b[key],('Public dataflow mismatch',key,a[key],b[key])
    return a,av,bv,ap,bp

def main():
    dest=O/'proof-v11.json';assert not dest.exists()
    asm=O/'original-reference-v11.s';asm.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN))
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(O/'original-reference-v11.o'),str(asm)],cwd=C,capture_output=True,text=True)
    (O/'original-reference-v11.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    raw,truth=streams();assert len(raw)==118 and len(truth)==119 and struct.pack('>119I',*truth)==(O/'original-target.bin').read_bytes()
    a,av,bv,ap,bp=compare(raw,truth)
    report=dict(passed=True,function=FN,paths=len(a),raw_words=118,retail_words=119,raw_reachable_words=len(av),retail_reachable_words=len(bv),raw_unreachable_words=sorted(set(range(118))-av),retail_unreachable_words=sorted(set(range(119))-bv),raw_private_roles=sorted(ap,key=repr),retail_private_roles=sorted(bp,key=repr),all_public_read_multisets_and_ordered_calls_stores_equal=True,all_saved_ABI_state_preserved=True,scope=__doc__,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
