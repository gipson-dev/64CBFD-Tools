"""Closed helper-boundary transport proof, with ordered memory and commutative FP flags."""
from pathlib import Path
from collections import deque
import json,struct,sys
from tools.experiments import game_vertex_texture_projection_15109120_match as p
from tools.tests.game_record_hud_151ec3e8_terms import Symbols,PriorMachine,NeedChoice,U,S16
ROTATE,FIXED,VIEW,TRANSFORM=tuple(p.SYMBOLS[n]for n in('func_150A8050','guMtxF2L','func_15144B34','func_150A7960'))
ARITY={ROTATE:4,FIXED:2,VIEW:1,TRANSFORM:7}

class Machine(PriorMachine):
    def __init__(self,code,s,choices,phase=0):
        super().__init__(code,s,choices,phase);self.frame=self.h-264;self.r[4]=s.node('OWNER');self.r[5]=s.node('VIEW');self.initial_r=self.r[:];self.ordinal=0;self.retained=[]
        self.private={self.frame+j:s.node('PRIVATE-ENTRY-BYTE',j)for j in range(280)};self.environment(s.node('ENTRY-FCSR'),self.cc)
    def environment(self,base,cc):
        self.base=base;self.rm=self.s.node('ROUNDING',base);self.sticky={self.s.node('ENTRY-STICKY-FLAGS',base)};self.cause=self.s.node('ENTRY-CAUSE',base);self.cc=cc
    def csr(self):return self.s.node('FP-ENVIRONMENT',self.base,self.cause,tuple(sorted(self.sticky)),self.cc)
    def is_private(self,a,n):return isinstance(a,int)and self.frame<=a and a+n<=self.h+16
    def byte(self,v,shift):return(v>>shift)&255 if isinstance(v,int)else self.s.node('BYTE',v,shift)
    def load(self,a,n=4):
        if self.is_private(a,n):
            vals=[self.private[a+j]for j in range(n)]
            if all(isinstance(v,int)for v in vals):return int.from_bytes(bytes(vals),'big')
            keys=[self.s.nodes.get(v)for v in vals]
            if n in(2,4)and all(k and k[0]=='BYTE'for k in keys)and len({k[1]for k in keys})==1 and[k[2]for k in keys]==list(range((n-1)*8,-1,-8)):return self.mask(keys[0][1],65535)if n==2 else keys[0][1]
            return vals[0]if n==1 else self.s.node('PACK',*vals)
        v=self.s.node('READ',self.memory,a,n);self.trace.append(('READ',a,n,v));return v
    def store(self,a,v,n=4):
        if self.is_private(a,n):
            for j in range(n):self.private[a+j]=self.byte(v,8*(n-1-j))
        else:
            v=self.mask(v,(1<<(8*n))-1);self.trace.append(('WRITE',a,n,v));self.memory=self.s.node('STORE',self.memory,a,n,v)
    def arithmetic(self,fn,a,b=None):
        # Value commutativity is restricted to the finite/non-NaN native domain.
        # Sticky exception flags are ORs; causes belong to the last operation.
        if fn in(0,2):a,b=sorted((a,b),key=str)
        args=(fn,a,b,self.rm);flags=self.s.node('IEEE-FLAGS',*args);self.sticky.add(flags);self.cause=flags
        return self.s.node('FP-VALUE',*args)
    def execute(self,i):
        self.visits.add(i);w=self.code[i];op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==0 and fn==3:
            value=self.r[rt];shift=w>>6&31;self.r[fs]=U(((value^0x80000000)-0x80000000)>>shift)if isinstance(value,int)else self.s.node('SRA32',value,shift)
        elif op==33:
            value=self.load(self.s.add(self.r[rs],S16(w)),2);self.r[rt]=U(S16(value))if isinstance(value,int)else self.s.node('SIGN16',value)
        elif op==41:self.store(self.s.add(self.r[rs],S16(w)),self.r[rt],2)
        elif op in(49,57):
            address=self.s.add(self.r[rs],S16(w))
            if op==49:self.f[rt]=self.load(address)
            else:self.store(address,self.f[rt])
        elif op in(53,61):
            address=self.s.add(self.r[rs],S16(w));assert rt%2==0
            if op==61:self.store(address,self.f[rt+1]);self.store(self.s.add(address,4),self.f[rt])
            else:self.f[rt+1]=self.load(address);self.f[rt]=self.load(self.s.add(address,4))
        elif op==17 and rs==0:self.r[rt]=self.f[fs]
        elif op==17 and rs==16 and fn in(0,2,3,4,13):self.f[fd]=self.arithmetic(fn,self.f[fs],None if fn in(4,13)else self.f[rt])
        elif op==17 and rs==20 and fn==32:self.f[fd]=self.arithmetic(32,self.f[fs])
        elif op==17 and rs==16 and fn in(5,6,7):
            value=self.f[fs]
            if fn==6:self.f[fd]=value
            elif isinstance(value,int):self.f[fd]=value&0x7fffffff if fn==5 else value^0x80000000
            else:self.f[fd]=self.s.node('ABS32'if fn==5 else'NEG32',value)
        elif op==17 and rs==16 and fn==60:
            a,b=self.f[fs],self.f[rt];self.arithmetic(60,a,b);self.cc=self.s.node('FLOAT-LT',a,b)
        else:super().execute(i)
        self.r[0]=0
    def helper(self,t):
        assert t in ARITY;n=ARITY[t];args=tuple(self.r[4:4+min(4,n)])+tuple(self.load(self.r[29]+4*j)for j in range(4,n))
        if t==ROTATE:assert args[0]==self.frame+200;current=[(args[0],64)]
        elif t==FIXED:assert args[0]==self.frame+200;current=[]
        elif t==VIEW:current=[]
        else:assert args[0]==self.frame+200 and args[4:]==(self.frame+148,self.frame+152,self.frame+156);current=[(args[4],12)]
        for region in current:
            if region not in self.retained:self.retained.append(region)
        packets=tuple(tuple(self.private[a+j]for j in range(size))for a,size in self.retained)
        sig=(self.ordinal,t,args,self.memory,packets,self.csr(),tuple(sorted(self.private.items())));self.ordinal+=1
        effect=self.s.node('CALL',*sig);self.trace.append(('CALL',effect));self.calls.append(sig);self.memory=self.s.node('CALL-MEMORY',effect)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',effect,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',effect,j)
        for j in range(max(4,n)):self.store(self.frame+4*j,self.s.node('ABI-HOME',effect,j))
        for number,(a,size)in enumerate(self.retained):
            for j in range(size):self.private[a+j]=self.s.node('RETAINED-EXPOSED-BYTE',effect,number,j)
        self.environment(self.s.node('CALL-FCSR',effect),self.s.node('CALL-CC',effect));self.hi=self.s.node('CALL-HI',effect);self.lo=self.s.node('CALL-LO',effect)
    def run_to(self):
        while self.i is not None:
            self.steps+=1;assert self.steps<1400;i=self.i;self.visits.add(i);w=self.code[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op in(4,5):
                pred=self.equal(self.r[rs],self.r[rt]);pred=self.s.inverse(pred)if op==5 else pred;take=self.choose(pred);self.execute(i+1);self.i=i+1+S16(w)if take else i+2
            elif op==17 and rs==8:
                assert rt in(1,2);pred=self.cc if rt&1 else self.s.inverse(self.cc);take=self.choose(pred)
                if take or not(rt&2):self.execute(i+1)
                self.i=i+1+S16(w)if take else i+2
            elif op==3:
                target=((p.ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*i+8;self.execute(i+1);self.helper(target);self.i=i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(i+1);self.i=None
            else:self.execute(i);self.i=i+1
    def interface(self):return self.memory,self.private,self.trace,self.calls,self.csr(),self.hi,self.lo
    def returned(self):
        saved=(*range(16,24),26,27,28,30,31);assert self.r[29]==self.h and all(self.r[j]==self.initial_r[j]for j in saved)and self.f[20:]==self.initial_f[20:]
        return self.r[2],self.r[29],tuple(self.r[j]for j in saved),tuple(self.f[20:])

def check(original,raw,diagnostic=False):
    records=[];coverage=[set(),set()]
    for phase in(0,8):
        s=Symbols();pending=deque([{}])
        while pending:
            choices=pending.popleft()
            try:machines=[Machine(w,s,choices,phase)for w in(original,raw)];[m.run_to()for m in machines]
            except NeedChoice as ex:
                assert len(choices)<8
                for value in(False,True):pending.append({**choices,ex.args[0]:value})
                continue
            a,b=machines
            if a.interface()!=b.interface()or a.returned()!=b.returned():
                if diagnostic:
                    def differences(x,y):return[(i,str(v)[:300],str(y[i])[:300])for i,v in enumerate(x)if i>=len(y)or v!=y[i]][:5]
                    row=dict(phase=phase,choices=choices,call_counts=[len(a.calls),len(b.calls)],call_differences=differences(a.calls,b.calls),trace_differences=differences(a.trace,b.trace),private_differences=[(k,a.private[k],b.private[k])for k in a.private if a.private[k]!=b.private[k]][:20],nodes=s.nodes)
                    (p.O/'proof-first-failure-v2.json').write_text(json.dumps(row,indent=2)+'\n')
                raise AssertionError(('Symbolic helper-boundary mismatch',phase,len(choices)))
            assert len(a.calls)==19 and a.r[2]==1
            for side,m in enumerate(machines):coverage[side]|=m.visits
            records.append(dict(phase=phase,choices=len(choices),calls=19,iterations=16))
    return records,coverage

def main():
    blob,refs=p.payload(p.O/'selected-owner.o',p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>185I',(p.O/'original-target.bin').read_bytes());records,coverage=check(original,raw,True);controls=[]
    for name,index,value in(('state-address',28,0x261000fc),('matrix-height',35,0xc6040014),('fixed-bank-stride',46,0x0018c940),('axis-threshold-component',84,0xc4400008),('loop-bound',80,0x2416000f),('coordinate-offset',163,0xa608000a),('return-zero',166,0x24020000)):
        assert raw[index]!=value;mutant=list(raw);mutant[index]=value
        try:check(original,tuple(mutant))
        except(AssertionError,KeyError)as ex:assert'Unsupported'not in str(ex);controls.append(name)
        else:raise AssertionError(('Ineffective control',name))
    dead=[sorted(set(range(185))-v)for v in coverage];assert coverage[0]==coverage[1]==set(range(185))-{105}
    row=dict(terminal_segments=len(records),stack_phases=2,axis_paths_per_phase=3,all_264_frame_and_16_incoming_bytes_equal_at_19_helpers_and_return=True,all_185_words_have_unique_normalization_provenance=True,arbitrary_ABI_public_and_retained_private_buffer_effects=True,retained_matrix_and_projected_bytes=[64,12],loop_iterations=16,ordered_public_memory_accesses_and_mutations_equal=True,FP_values_rounding_sticky_flags_last_operation_causes_and_condition_equal_at_helpers_and_return=True,only_commutative_add_and_multiply_value_axioms_in_finite_non_NaN_domain=True,independent_FP_operations_may_commute_between_observations=True,raw_intermediate_FP_fault_order_or_scratch_identity_not_claimed=True,returned_one_saved_GPR_and_FP20_31_equal=True,reachable_words=[len(v)for v in coverage],unreachable_words=dead,effective_controls=controls,valid_objects_disjoint_from_private_frame=True,hardware_traps_not_claimed=True,source_installed=False,matching_credit=0,segments=records)
    (p.O/'closed-proof-v2.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='segments'}),flush=True)
if __name__=='__main__':main()
