"""Independent loop correspondence for raw C and the original leaf.

Public stores remain ordered. Reads commute only over provably disjoint
stores. FP result terms retain rounding/control; sticky flags use OR's
commutative/idempotent law and the final cause/condition stay ordered.
Unpassed private cells are bijected. Raw fault PCs, traps, asynchronous
observers and physical private frame images are outside this relation.
"""
from pathlib import Path
from collections import Counter,deque
import json,struct,sys
from tools.experiments import game_trail_history_update_151b7998_match as p
from tools.tests.game_record_hud_151ec3e8_terms import Symbols,PriorMachine,NeedChoice,U,S16

class Machine(PriorMachine):
    def __init__(self,code,s,choices,phase=0,raw=False):
        super().__init__(code,s,choices,phase);self.raw=raw;self.frame=self.h-(80 if raw else 72);self.r[4]=s.node('OWNER');self.initial_r=self.r[:]
        self.private={j:s.node('PRIVATE-ENTRY-BYTE',j)for j in(*range(8,56),*range(60,68))};self.reads=Counter();self.rm=s.node('ENTRY-RM');self.control=s.node('ENTRY-MASKED-CONTROL');self.sticky=frozenset((s.node('ENTRY-FLAGS'),));self.cause=s.node('ENTRY-CAUSE');self.cc=s.node('ENTRY-CC')
        self.scan=28;self.prune=76;self.after_prune=88;self.fade=113 if raw else 116
    def csr(self):return self.s.node('CSR-WORD',self.rm,self.control,tuple(sorted(self.sticky,key=str)),self.cause,self.cc)
    def setcsr(self,v):
        if isinstance(v,int):self.rm=v&3;self.control=v&~0x83f07f;self.sticky=frozenset(()if not(v&0x7c)else(v&0x7c,));self.cause=v&0x3f000;self.cc=bool(v&0x800000)
        else:
            key=self.s.nodes[v];assert key[0]=='CSR-WORD';self.rm,self.control,flags,self.cause,self.cc=key[1:];self.sticky=frozenset(flags)
    def private_offset(self,a,n):
        if not isinstance(a,int):return None
        off=a-self.frame
        return off if all(j in self.private for j in range(off,off+n))else None
    def byte(self,v,shift):return(v>>shift)&255 if isinstance(v,int)else self.s.node('BYTE',v,shift)
    def nonoverlap(self,a,n,b,k):return all(self.s.equal(self.s.add(a,i),self.s.add(b,j))is False for i in range(n)for j in range(k))
    def view(self,m,a,n):
        while True:
            key=self.s.nodes.get(m)
            if not key or key[0]!='STORE' or not self.nonoverlap(a,n,key[2],key[3]):return m
            m=key[1]
    def load(self,a,n=4):
        off=self.private_offset(a,n)
        if off is not None:
            values=[self.private[off+j]for j in range(n)]
            if all(isinstance(v,int)for v in values):return int.from_bytes(bytes(values),'big')
            keys=[self.s.nodes.get(v)for v in values]
            if n==4 and all(k and k[0]=='BYTE'for k in keys)and len({k[1]for k in keys})==1 and[k[2]for k in keys]==[24,16,8,0]:return keys[0][1]
            return self.s.node('PACK',*values)
        m=self.view(self.memory,a,n);self.reads[(m,a,n)]+=1;key=self.s.nodes.get(m)
        if key and key[0]=='STORE' and key[2]==a and key[3]==n:return key[4]
        return self.s.node('READ',m,a,n)
    def store(self,a,v,n=4):
        off=self.private_offset(a,n)
        if off is not None:
            for j in range(n):self.private[off+j]=self.byte(v,8*(n-1-j))
        else:
            v=self.mask(v,(1<<(8*n))-1);self.trace.append(('WRITE',a,n,v));self.memory=self.s.node('STORE',self.memory,a,n,v)
    def floating(self,fn,a,b=None):
        args=(a,)if b is None else(a,b)
        if fn==50:args=tuple(sorted(args,key=str))
        if fn==50 and all(isinstance(v,int)and v&0x7fffffff==0 for v in args):result=True;flags=0
        else:
            result=self.s.node('F32-PRED'if fn in(50,60)else'F32',fn,args,self.rm,self.control);flags=self.s.node('FP-FLAGS',fn,args,self.rm,self.control)
        if flags:self.sticky=self.sticky|{flags}
        self.cause=flags
        if fn in(50,60):self.cc=result
        return result
    def execute(self,i):
        self.visits.add(i);w=self.code[i];op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==32:
            v=self.load(self.s.add(self.r[rs],S16(w)),1);self.r[rt]=U(((v&255)^128)-128)if isinstance(v,int)else self.s.node('SIGN8',v)
        elif op in(49,53,57,61):
            a=self.s.add(self.r[rs],S16(w))
            if op==49:self.f[rt]=self.load(a)
            elif op==57:self.store(a,self.f[rt])
            elif op==53:self.f[rt+1]=self.load(a);self.f[rt]=self.load(self.s.add(a,4))
            else:self.store(a,self.f[rt+1]);self.store(self.s.add(a,4),self.f[rt])
        elif op==17:
            if rs==0:self.r[rt]=self.f[fs]
            elif rs==2:self.r[rt]=self.csr()
            elif rs==4:self.f[fs]=self.r[rt]
            elif rs==6:self.setcsr(self.r[rt])
            elif rs==16 and fn==6:self.f[fd]=self.f[fs]
            elif rs==16 and fn in(0,1,2,3,36,50,60):
                value=self.floating(fn,self.f[fs],None if fn==36 else self.f[rt])
                if fn not in(50,60):self.f[fd]=value
            else:raise AssertionError(('Unsupported FP',i,hex(w)))
        elif op==0 and fn==25:
            a,b=self.r[rs],self.r[rt];self.lo=U(a*b)if isinstance(a,int)and isinstance(b,int)else self.s.node('MUL-U32',a,b);self.hi=self.s.node('MUL-HI',a,b)
        elif op==0 and fn==18:self.r[fs]=self.lo
        else:super().execute(i)
        self.r[0]=0
    def run_to(self,stops):
        while self.i is not None:
            if self.steps and self.i in stops:return self.i
            self.steps+=1;assert self.steps<240,'Uncut loop';i=self.i;self.visits.add(i);w=self.code[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op in(1,4,5,20,21)or op==17 and rs==8:
                if op==17:pred=self.cc if rt&1 else self.s.inverse(self.cc);likely=bool(rt&2)
                elif op==1:
                    assert rt in(0,1,2,3);pred=self.lt(self.r[rs],0);pred=self.s.inverse(pred)if rt&1 else pred;likely=bool(rt&2)
                else:pred=self.equal(self.r[rs],self.r[rt]);pred=self.s.inverse(pred)if op in(5,21)else pred;likely=op in(20,21)
                take=self.choose(pred)
                if take or not likely:self.execute(i+1)
                self.i=i+1+S16(w)if take else i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(i+1);self.i=None
            else:self.execute(i);self.i=i+1
        return None
    def live(self,where):
        if where==self.fade:
            return(self.r[2],self.r[4],self.r[5 if self.raw else 3],self.r[8]),(self.f[12 if self.raw else 2],self.f[14 if self.raw else 12])
        assert where in(self.scan,self.prune,self.after_prune)
        regs=tuple(self.r[j]for j in(2,4,5,6,8))
        if where==self.scan:regs+=(self.r[3],)
        return regs,tuple(self.f[j]for j in((2,16,12,14)if self.raw else(24,26,28,30)))
    def interface(self):return self.memory,self.private,self.reads,self.trace,self.csr()
    def returned(self):
        assert self.r[2]==1 and self.r[29]==self.h and self.f[20:]==self.initial_f[20:]
        assert all(self.r[j]==self.initial_r[j]for j in(*range(16,24),26,27,28,30,31))
        return self.r[2],self.r[29],tuple(self.f[20:])

def generic(code,s,choices,phase,raw,mode):
    m=Machine(code,s,choices,phase,raw)
    for j in range(7):m.execute(j)
    m.memory=s.node('LOOP-MEMORY',mode);m.reads=Counter();m.trace=[];m.steps=0;m.visits=set()
    m.r[2]=s.node('RECORDS');m.r[4]=s.node('OWNER');m.r[5]=s.node('INDEX');m.r[6]=s.node('TAIL');m.r[8]=20
    total,limit=s.node('TOTAL'),s.node('LIMIT')
    for j,v in zip((2,16,12,14)if raw else(24,26,28,30),(total,limit,0,0x3f800000)):m.f[j]=v
    if mode=='scan':m.i=28;m.r[3]=m.r[5]
    elif mode=='prune':m.i=76;m.f[2 if raw else 24]=limit
    elif mode=='after-prune':m.i=88
    elif mode=='fade':
        m.i=m.fade;m.r[5 if raw else 3]=s.node('FADE-INDEX');m.f[12 if raw else 2]=s.node('REMAINING');m.f[14 if raw else 12]=s.node('OPACITY-SCALE')
        m.store(m.frame+60,s.node('PRIVATE-INVERSE'));m.store(m.frame+64,s.node('PRIVATE-TOTAL'))
    else:raise AssertionError(mode)
    return m

def check(original,raw):
    records=[];coverage=[set(),set()]
    for mode in('prefix','scan','prune','after-prune','fade'):
        for phase in(0,8):
            s=Symbols();pending=deque([{}])
            while pending:
                choices=pending.popleft()
                try:
                    machines=[Machine(w,s,choices,phase,side)if mode=='prefix'else generic(w,s,choices,phase,side,mode)for side,w in enumerate((original,raw))]
                    ends=[]
                    for m in machines:
                        stops={m.scan,m.prune,m.fade}if mode in('prefix','scan','after-prune')else{m.prune,m.after_prune}if mode=='prune'else{m.fade}
                        ends.append(m.run_to(stops))
                except NeedChoice as e:
                    for value in(False,True):pending.append({**choices,e.args[0]:value})
                    continue
                a,b=machines
                if a.interface()!=b.interface():
                    differences=[(j,str(x)[:400],str(y)[:400])for j,(x,y)in enumerate(zip(a.interface(),b.interface()))if x!=y]
                    (p.O/'proof-first-failure.json').write_text(json.dumps(dict(mode=mode,phase=phase,ends=ends,choices=choices,differences=differences,nodes=s.nodes),indent=2)+'\n');raise AssertionError((mode,ends,differences))
                if ends[0]is None or ends[1]is None:assert ends==[None,None]and a.returned()==b.returned()
                else:assert(a.i==a.fade)==(b.i==b.fade)and a.live(a.i)==b.live(b.i),(mode,ends,a.live(a.i),b.live(b.i))
                for side,m in enumerate(machines):coverage[side]|=m.visits
                records.append(dict(mode=mode,phase=phase,ends=ends,choices=len(choices)))
    return records,coverage

def main():
    original=struct.unpack('>168I',(p.O/'original-target.bin').read_bytes());row=json.loads((p.O/'selected-report.json').read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));records,coverage=check(original,raw)
    # The unused inverse-zero duplicate is retained byte-for-byte by the
    # independent normalization/object gate; it is unreachable in either CFG.
    assert set(range(168))-{100}<=coverage[0]and set(range(166))-{100}<=coverage[1],([i for i in range(168)if i not in coverage[0]],[i for i in range(166)if i not in coverage[1]])
    controls=[]
    for name,index,value in(('limit-label',23,(raw[23]&0xffff0000)|((raw[23]+4)&65535)),('distance-accumulator',37,(raw[37]&~63)|1),('cut-X',48,(raw[48]&0xffff0000)|4),('pruned-count-byte',87,(raw[87]&0xffff0000)|45),('reciprocal-numerator',96,(raw[96]&~0xf800)|(12<<11)),('opacity-product',113,raw[113]&~63),('opacity-byte',149,(raw[149]&0xffff0000)|17),('reverse-cursor',156,(raw[156]&0xffff0000)|1)):
        changed=list(raw);assert changed[index]!=value;changed[index]=value
        try:check(original,changed)
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective semantic control',name))
    result=dict(terminal_segments=len(records),modes=['prefix','scan','prune','after-prune','fade'],stack_phases=2,loop_back_edges_inductive=True,arbitrary_public_memory_aliases_with_proved_nonoverlap_read_motion=True,ordered_public_stores=True,ordered_FP_operands_rounding_and_control_preserved=True,sticky_flags_OR_and_final_cause_condition_preserved=True,unpassed_private_cells_bijected=True,raw_frame=80,retail_frame=72,reachable_original_words=167,reachable_raw_words=165,unreachable_word100_byte_qualified_separately=True,effective_controls=controls,raw_fault_PC_or_hardware_traps_or_private_images_claimed=False,source_installed=False,matching_credit=0,segments=records)
    (p.O/'closed-proof.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='segments'}),flush=True)
if __name__=='__main__':main()
