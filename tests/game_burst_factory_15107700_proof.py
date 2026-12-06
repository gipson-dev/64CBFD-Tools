"""Closed complete factory/packet correspondence with arbitrary typed helper effects."""
from pathlib import Path
from collections import deque
import json,struct,sys
from tools.experiments import game_burst_factory_15107700_match as p
from tools.tests.game_record_hud_151ec3e8_terms import Symbols,PriorMachine,NeedChoice,U,S16,S32
DIRECTION,TRACE,FRACTION,ALLOC,COPY=tuple(p.SYMBOLS[n] for n in ('func_15107A20','func_15081690','func_15107AE0','func_15105CE0','memcpy'))
ARITY={DIRECTION:5,TRACE:15,FRACTION:4,ALLOC:4,COPY:3};LOOP=None
class Machine(PriorMachine):
    def __init__(self,code,s,choices,phase=0,raw=False):
        super().__init__(code,s,choices,phase);self.raw=raw;self.frame=self.h-288;self.r[4]=s.node('ACTOR');self.initial_r=self.r[:];self.ordinal=0
        self.private={self.frame+j:s.node('PRIVATE-ENTRY-BYTE',j) for j in range(336)}
        self.pending_load=self.pending_store=None
        for j in range(4,12):self.store(self.h+4*j,s.node('INCOMING-ARG',j))
    def is_private(self,a,n):return isinstance(a,int) and self.frame<=a and a+n<=self.h+48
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
        if op==34:
            nxt=self.code[i+1];assert nxt>>26==38 and nxt>>16&31==rt and nxt>>21&31==rs and S16(nxt)==S16(w)+3
            address=self.s.add(self.r[rs],S16(w));value=self.s.node('READ-UNALIGNED4',self.memory,address);self.trace.append(('READ-UNALIGNED4',self.memory,address,value));self.pending_load=(i,address,rt,value);self.r[rt]=value
        elif op==38:
            prior,address,reg,value=self.pending_load;assert prior==i-1 and reg==rt and self.s.add(address,3)==self.s.add(self.r[rs],S16(w));self.r[rt]=value;self.pending_load=None
        elif op==42:
            address=self.s.add(self.r[rs],S16(w));nxt=self.code[i+1];assert nxt>>26==46 and nxt>>16&31==rt and nxt>>21&31==rs and S16(nxt)==S16(w)+3 and isinstance(address,int) and address%4==0
            self.store(address,self.r[rt]);self.pending_store=(i,address,rt,self.r[rt])
        elif op==46:
            prior,address,reg,value=self.pending_store;assert prior==i-1 and reg==rt and self.s.add(address,3)==self.s.add(self.r[rs],S16(w));self.store(address,value);self.pending_store=None
        elif op in (32,33):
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
        elif op==17 and rs==16 and fn in (0,1,2,13):
            a,b=self.f[rd],self.f[rt] if fn!=13 else None;csr=self.fcsr
            self.f[fd]=self.s.node('FP-VALUE',fn,a,b,csr);self.fcsr=self.s.node('FP-STATUS',fn,a,b,csr);self.trace.append(('FP',fn,a,b,csr,self.f[fd],self.fcsr))
        else:super().execute(i)
        self.r[0]=0
    def helper(self,t):
        assert t in ARITY;n=ARITY[t];args=tuple(self.r[4:4+min(4,n)])+tuple(self.load(self.r[29]+4*j) for j in range(4,n));exposed=[]
        if t==DIRECTION:
            assert args[3:]==(self.frame+196,self.frame+80);exposed=[(args[3],12),(args[4],12)]
        elif t==TRACE:
            assert args[7]==self.frame+92;exposed=[(args[7],100)]
        elif t==FRACTION:
            assert args==(self.frame+196,self.frame+232,self.frame+208,self.frame+220);exposed=[(a,12) for a in args]
        elif t==ALLOC:
            assert args[0]==self.frame+192;exposed=[(args[0],80)]
        else:
            assert args[1:]==(self.frame+276,12);exposed=[(args[1],12)]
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
        return self.r[2],self.r[29],tuple(self.r[j] for j in (*range(16,24),26,27,28,30,31)),tuple(self.f[20:])
def check(original,raw):
    records=[];coverage=[set(),set()]
    for phase in (0,8):
        symbols=Symbols();pending=deque([{}])
        while pending:
            choices=pending.popleft()
            try:
                machines=[Machine(w,symbols,choices,phase,bool(side)) for side,w in enumerate((original,raw))];ends=[m.run_to() for m in machines]
            except NeedChoice as e:
                for value in (False,True):pending.append({**choices,e.args[0]:value})
                continue
            a,b=machines
            if a.interface()!=b.interface() or ends[0]!=ends[1] or a.returned()!=b.returned():
                diffs=[(j,str(x)[:800],str(y)[:800]) for j,(x,y) in enumerate(zip(a.interface(),b.interface())) if x!=y]
                (p.O/'proof-first-failure.json').write_text(json.dumps(dict(phase=phase,ends=ends,choices=choices,differences=diffs,nodes=symbols.nodes),indent=2)+'\n');raise AssertionError((ends,diffs))
            for side,m in enumerate(machines):coverage[side]|=m.visits
            records.append(dict(phase=phase,choices=len(choices),calls=len(a.calls)))
    return records,coverage
def main():
    row=json.loads((p.O/'selected-report.json').read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>121I',(p.O/'original-target.bin').read_bytes());records,coverage=check(original,raw)
    controls=[]
    for label,word,value in (('actor-binding',0x8c8a01d4,0x8c8a01d8),('infinite-duration',0x240c012c,0x240c012d),('enabled-byte',0x24020001,0x24020002),('pieces-input',0x8fad0130,0x8fad0134),('color-pointer',0x8fb90144,0x8fb90148),('allocation-extra',0x2405000c,0x2405000d),('extra-output',0x8c440060,0x8c440064)):
        assert raw.count(word)==1;mutant=list(raw);mutant[raw.index(word)]=value
        try:check(original,tuple(mutant))
        except (AssertionError,KeyError) as e:
            assert 'Unsupported' not in str(e);controls.append(label)
        else:raise AssertionError(('Ineffective control',label))
    dead=[sorted(set(range(121))-c) for c in coverage]
    row=dict(terminal_segments=len(records),stack_phases=2,finite_all_paths=True,all_288_frame_and_48_incoming_bytes_equal_at_helpers_and_return=True,arbitrary_ABI_public_and_exposed_packet_effects=True,unaligned_four_byte_read_pair_explicitly_qualified=True,aligned_private_SWL_SWR_pair_qualified=True,packet_bytes=80,link_bytes=12,trace_bytes=100,all_unwritten_packet_and_link_bytes_retained=True,ordered_FP_subtraction_values_and_complete_status=True,returned_pointer_and_saved_registers_equal=True,reachable_words=[len(c) for c in coverage],unreachable_words=dead,closed_initialization_and_argument_schedule_permutation=True,effective_controls=controls,raw_fault_PCs_or_hardware_traps_claimed=False,source_installed=False,matching_credit=0,segments=records)
    (p.O/'closed-proof.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items() if k!='segments'}),flush=True)
if __name__=='__main__':main()
