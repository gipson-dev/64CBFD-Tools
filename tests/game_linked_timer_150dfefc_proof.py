"""Inductive complete timer/packet correspondence with arbitrary typed helper effects."""
from pathlib import Path
from collections import deque
import json,struct,sys
from tools.experiments import game_linked_timer_150dfefc_match as p
from tools.tests.game_record_hud_151ec3e8_terms import Symbols,PriorMachine,NeedChoice,U,S16,S32
RNG,FRNG,HEADER,BURST,LAST=tuple(p.SYMBOLS[n] for n in ('func_150ADA20','func_150ADA68','func_151602C0','func_15107700','func_15107B78'))
ARITY={RNG:0,FRNG:0,HEADER:11,BURST:12,LAST:5};LOOP=121
class Machine(PriorMachine):
    def __init__(self,code,s,choices,phase=0,raw=False):
        super().__init__(code,s,choices,phase);self.raw=raw;self.frame=self.h-176;self.r[4]=s.node('OWNER');self.initial_r=self.r[:];self.ordinal=0
        self.private={self.frame+j:s.node('PRIVATE-ENTRY-BYTE',j) for j in range(176)}
    def is_private(self,a,n):return isinstance(a,int) and self.frame<=a and a+n<=self.h
    def byte(self,v,shift):return (v>>shift)&255 if isinstance(v,int) else self.s.node('BYTE',v,shift)
    def load(self,a,n=4):
        if self.is_private(a,n):
            vals=[self.private[a+j] for j in range(n)]
            if all(isinstance(v,int) for v in vals):return int.from_bytes(bytes(vals),'big')
            keys=[self.s.nodes.get(v) for v in vals]
            if n in (2,4) and all(k and k[0]=='BYTE' for k in keys) and len({k[1] for k in keys})==1 and [k[2] for k in keys]==list(range((n-1)*8,-1,-8)):return self.mask(keys[0][1],(1<<(8*n))-1) if n==2 else keys[0][1]
            return vals[0] if n==1 else self.s.node('PACK',*vals)
        value=self.s.node('READ',self.memory,a,n);self.trace.append(('READ',a,n,value));return value
    def store(self,a,v,n=4):
        if self.is_private(a,n):
            for j in range(n):self.private[a+j]=self.byte(v,8*(n-1-j))
        else:
            v=self.mask(v,(1<<(8*n))-1);self.trace.append(('WRITE',a,n,v));self.memory=self.s.node('STORE',self.memory,a,n,v)
    def execute(self,i):
        self.visits.add(i);w=self.code[i];op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op in (32,33):
            n=1 if op==32 else 2;v=self.load(self.s.add(self.r[rs],S16(w)),n);bits=n*8
            self.r[rt]=U(((v&((1<<bits)-1))^(1<<(bits-1)))-(1<<(bits-1))) if isinstance(v,int) else self.s.node('SIGN'+str(bits),v)
        elif op==41:self.store(self.s.add(self.r[rs],S16(w)),self.r[rt],2)
        elif op in (49,53,57,61):
            a=self.s.add(self.r[rs],S16(w))
            if op==49:self.f[rt]=self.load(a)
            elif op==57:self.store(a,self.f[rt])
            elif op==53:self.f[rt+1]=self.load(a);self.f[rt]=self.load(self.s.add(a,4))
            else:self.store(a,self.f[rt+1]);self.store(self.s.add(a,4),self.f[rt])
        elif op==0 and fn in (2,3):
            v=self.r[rt];shift=w>>6&31;self.r[rd]=U((v if fn==2 else S32(v))>>shift) if isinstance(v,int) else self.s.node('SRL32' if fn==2 else 'SRA32',v,shift)
        elif op==0 and fn==27:
            a,b=self.r[rs],self.r[rt];assert isinstance(b,int) and b>0
            self.hi=a%b if isinstance(a,int) else self.s.node('REM-U32',a,b);self.lo=a//b if isinstance(a,int) else self.s.node('DIV-U32',a,b)
        elif op==0 and fn==16:self.r[rd]=self.hi
        elif op==17 and rs==0:self.r[rt]=self.f[rd]
        elif op==17 and rs==16 and fn in (0,2,13):
            a,b=self.f[rd],self.f[rt] if fn!=13 else None;csr=self.fcsr
            self.f[fd]=self.s.node('FP-VALUE',fn,a,b,csr);self.fcsr=self.s.node('FP-STATUS',fn,a,b,csr);self.trace.append(('FP',fn,a,b,csr,self.f[fd],self.fcsr))
        else:super().execute(i)
        self.r[0]=0
    def helper(self,t):
        assert t in ARITY;n=ARITY[t];args=tuple(self.r[4:4+min(4,n)])+tuple(self.load(self.r[29]+4*j) for j in range(4,n))
        exposed=[]
        if t==HEADER:
            assert args[:2]==(self.frame+160,self.frame+148)
            exposed=[(args[0],6),(args[1],12)]
        elif t==BURST:
            assert args[9]==self.frame+140;exposed=[(args[9],4)]
        packets=tuple(tuple(self.private[a+j] for j in range(n)) for a,n in exposed)
        sig=(self.ordinal,t,args,self.memory,packets,self.fcsr,self.cc,tuple(sorted(self.private.items())))
        self.ordinal+=1;effect=self.s.node('CALL',*sig);self.trace.append(('CALL',effect));self.calls.append(sig);self.memory=self.s.node('CALL-MEMORY',effect)
        for j in (1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',effect,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',effect,j)
        for j in range(max(4,n)):self.store(self.frame+4*j,self.s.node('ABI-HOME',effect,j))
        for number,(a,n) in enumerate(exposed):
            for j in range(n):self.private[a+j]=self.s.node('EXPOSED-BYTE',effect,number,j)
        self.fcsr=self.s.node('CALL-FCSR',effect);self.cc=self.s.node('CALL-CC',effect);self.hi=self.s.node('CALL-HI',effect);self.lo=self.s.node('CALL-LO',effect)
    def run_to(self):
        while self.i is not None:
            if self.steps and self.i==LOOP:return LOOP
            self.steps+=1;assert self.steps<260,'Uncut loop';i=self.i;self.visits.add(i);w=self.code[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op in (1,4,5,6,7,20,21,22,23):
                if op==1:
                    assert rt in (1,3);pred=self.s.inverse(self.lt(self.r[rs],0));likely=bool(rt&2)
                elif op in (7,23):pred=self.lt(0,self.r[rs]);likely=op==23
                elif op in (6,22):pred=self.s.inverse(self.lt(0,self.r[rs]));likely=op==22
                else:pred=self.equal(self.r[rs],self.r[rt]);pred=self.s.inverse(pred) if op in (5,21) else pred;likely=op in (20,21)
                take=self.choose(pred)
                if take or not likely:self.execute(i+1)
                self.i=i+1+S16(w) if take else i+2
            elif op==3:
                t=((p.ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*i+8;self.execute(i+1);self.helper(t);self.i=i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(i+1);self.i=None
            else:self.execute(i);self.i=i+1
        return None
    def live(self):return tuple(self.r[j] for j in (9,17,20,21,22,23,30)),tuple(self.f[j] for j in (20,22,24))
    def interface(self):return self.memory,self.private,self.trace,self.calls,self.fcsr,self.cc
    def returned(self):
        assert self.r[29]==self.h and all(self.r[j]==self.initial_r[j] for j in (*range(16,24),26,27,28,30,31)) and self.f[20:]==self.initial_f[20:]
        return self.r[29],tuple(self.r[j] for j in (*range(16,24),26,27,28,30,31)),tuple(self.f[20:])
def generic(code,s,choices,phase,raw):
    m=Machine(code,s,choices,phase,raw)
    for i in range(15):m.execute(i)
    m.memory=s.node('LOOP-PUBLIC-MEMORY');m.trace=[];m.steps=0;m.visits=set();m.r[9]=174;m.r[17]=s.node('SIGNED-LOOP-COUNT');m.r[20]=m.r[4]
    m.r[21],m.r[22],m.r[23],m.r[30]=61,129,21,m.frame+140
    m.f[20],m.f[22],m.f[24]=0x42200000,0x41a00000,0x41c80000
    m.store(m.frame+120,s.add(m.r[20],40));m.store(m.frame+168,s.node('CACHED-ACTOR'))
    m.i=LOOP;return m
def check(original,raw):
    records=[];coverage=[set(),set()]
    for mode in ('prefix','loop'):
        for phase in (0,8):
            s=Symbols();pending=deque([{}])
            while pending:
                choices=pending.popleft()
                try:
                    machines=[Machine(w,s,choices,phase,bool(side)) if mode=='prefix' else generic(w,s,choices,phase,bool(side)) for side,w in enumerate((original,raw))];ends=[m.run_to() for m in machines]
                except NeedChoice as e:
                    for value in (False,True):pending.append({**choices,e.args[0]:value})
                    continue
                a,b=machines
                if a.interface()!=b.interface() or ends[0]!=ends[1] or ends[0] is not None and a.live()!=b.live():
                    diffs=[(j,str(x)[:600],str(y)[:600]) for j,(x,y) in enumerate(zip(a.interface(),b.interface())) if x!=y]
                    (p.O/'proof-first-failure.json').write_text(json.dumps(dict(mode=mode,phase=phase,ends=ends,choices=choices,differences=diffs,nodes=s.nodes),indent=2)+'\n');raise AssertionError((mode,ends,diffs))
                if ends[0] is None:assert a.returned()==b.returned()
                for side,m in enumerate(machines):coverage[side]|=m.visits
                records.append(dict(mode=mode,phase=phase,end=ends[0],choices=len(choices)))
    return records,coverage
def main():
    row=json.loads((p.O/'selected-report.json').read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>241I',(p.O/'original-target.bin').read_bytes());records,coverage=check(original,raw)
    assert coverage[0]==set(range(241))-{29,132,173,177} and coverage[1]==set(range(240))-{29,132,173,177},([i for i in range(241) if i not in coverage[0]],[i for i in range(240) if i not in coverage[1]])
    controls=[]
    for label,index,value in (('actor-pointer',15,raw[15]^4),('selector-byte',22,raw[22]^1),('first-timer',33,raw[33]^2),('first-RNG-modulus',58,raw[58]^1),('header-position-pointer',81,raw[81]^4),('loop-RNG-modulus',119,raw[119]^1),('color-red',120,raw[120]^1),('burst-duration',163,raw[163]^1),('last-timer',219,raw[219]^1)):
        mutant=list(raw);assert mutant[index]!=value;mutant[index]=value
        try:check(original,tuple(mutant))
        except (AssertionError,KeyError) as e:
            assert 'Unsupported' not in str(e),('Unsupported control',label,e);controls.append(label)
        else:raise AssertionError(('Ineffective control',label,index))
    row=dict(terminal_segments=len(records),cutpoint=LOOP,stack_phases=2,loop_back_edge_inductive=True,arbitrary_ABI_public_and_exposed_packet_effects=True,all_176_private_bytes_equal_at_every_call_and_return=True,header_packet_bytes=6,coordinate_packet_bytes=12,color_packet_bytes=4,uninitialized_header_byte5_retained=True,ordered_FP_values_and_complete_status=True,reachable_original_words=237,reachable_raw_words=236,unreachable_original_words=[29,132,173,177],unreachable_duplicate_load_and_nonzero_divisor_traps_byte_qualified=True,coalesced_pointer_reload_copy_and_closed_RNG_register_cycle=True,void_return_ignored=True,effective_controls=controls,raw_fault_PCs_or_hardware_traps_claimed=False,source_installed=False,matching_credit=0,segments=records)
    (p.O/'closed-proof.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items() if k!='segments'}),flush=True)
if __name__=='__main__':main()
