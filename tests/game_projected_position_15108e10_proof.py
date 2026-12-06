"""Complete symbolic correspondence, including hard-float args and retained private buffers."""
from pathlib import Path
from collections import deque
import json,struct,sys
from tools.experiments import game_projected_position_15108e10_match as p
from tools.tests.game_record_hud_151ec3e8_terms import Symbols,PriorMachine,NeedChoice,U,S16
ROTATE,TRANSFORM,RAY=tuple(p.SYMBOLS[n]for n in('func_150A8050','func_150A7960','func_150AC9C0'))
ARITY={ROTATE:4,TRANSFORM:7,RAY:15}
class Machine(PriorMachine):
    def __init__(self,code,s,choices,phase=0):
        super().__init__(code,s,choices,phase);self.frame=self.h-200;self.r[4]=s.node('OWNER');self.initial_r=self.r[:];self.ordinal=0;self.retained=[]
        self.private={self.frame+j:s.node('PRIVATE-ENTRY-BYTE',j)for j in range(216)}
    def is_private(self,a,n):return isinstance(a,int)and self.frame<=a and a+n<=self.h+16
    def byte(self,v,shift):return(v>>shift)&255 if isinstance(v,int)else self.s.node('BYTE',v,shift)
    def load(self,a,n=4):
        if self.is_private(a,n):
            vals=[self.private[a+j]for j in range(n)]
            if all(isinstance(v,int)for v in vals):return int.from_bytes(bytes(vals),'big')
            keys=[self.s.nodes.get(v)for v in vals]
            if n in(2,4)and all(k and k[0]=='BYTE'for k in keys)and len({k[1]for k in keys})==1 and[k[2]for k in keys]==list(range((n-1)*8,-1,-8)):return self.mask(keys[0][1],(1<<(8*n))-1)if n==2 else keys[0][1]
            return vals[0]if n==1 else self.s.node('PACK',*vals)
        v=self.s.node('READ',self.memory,a,n);self.trace.append(('READ',a,n,v));return v
    def store(self,a,v,n=4):
        if self.is_private(a,n):
            for j in range(n):self.private[a+j]=self.byte(v,8*(n-1-j))
        else:
            v=self.mask(v,(1<<(8*n))-1);self.trace.append(('WRITE',a,n,v));self.memory=self.s.node('STORE',self.memory,a,n,v)
    def execute(self,i):
        self.visits.add(i);w=self.code[i];op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==41:self.store(self.s.add(self.r[fmt],S16(w)),self.r[ft],2)
        elif op in(49,57):
            address=self.s.add(self.r[fmt],S16(w))
            if op==49:self.f[ft]=self.load(address)
            else:self.store(address,self.f[ft])
        elif op==17 and fmt==0:self.r[ft]=self.f[fs]
        elif op==17 and fmt==16 and fn in(1,2,13):
            a,b=self.f[fs],None if fn==13 else self.f[ft];csr=self.fcsr
            self.f[fd]=self.s.node('FP-VALUE',fn,a,b,csr);self.fcsr=self.s.node('FP-STATUS',fn,a,b,csr);self.trace.append(('FP',fn,a,b,csr,self.f[fd],self.fcsr))
        else:super().execute(i)
        self.r[0]=0
    def helper(self,t):
        assert t in ARITY;n=ARITY[t]
        if t==RAY:args=(self.f[12],self.f[14],self.r[6],self.r[7])+tuple(self.load(self.r[29]+4*j)for j in range(4,15))
        else:args=tuple(self.r[4:4+min(4,n)])+tuple(self.load(self.r[29]+4*j)for j in range(4,n))
        if t==ROTATE:assert args[0]==self.frame+112;current=[(args[0],64)]
        elif t==TRANSFORM:assert args[0]==self.frame+112 and args[4:]==(self.frame+176,self.frame+180,self.frame+184);current=[(args[0],64),(args[4],12)]
        else:assert args[8:11]==(self.frame+88,self.frame+92,self.frame+96);current=[(args[8],12)]
        for region in current:
            if region not in self.retained:self.retained.append(region)
        packets=tuple(tuple(self.private[a+j]for j in range(size))for a,size in self.retained)
        sig=(self.ordinal,t,args,self.memory,packets,self.fcsr,self.cc,tuple(sorted(self.private.items())));self.ordinal+=1
        effect=self.s.node('CALL',*sig);self.trace.append(('CALL',effect));self.calls.append(sig);self.memory=self.s.node('CALL-MEMORY',effect)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',effect,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',effect,j)
        for j in range(max(4,n)):self.store(self.frame+4*j,self.s.node('ABI-HOME',effect,j))
        for number,(a,size)in enumerate(self.retained):
            for j in range(size):self.private[a+j]=self.s.node('RETAINED-EXPOSED-BYTE',effect,number,j)
        self.fcsr=self.s.node('CALL-FCSR',effect);self.cc=self.s.node('CALL-CC',effect);self.hi=self.s.node('CALL-HI',effect);self.lo=self.s.node('CALL-LO',effect)
    def run_to(self):
        while self.i is not None:
            self.steps+=1;assert self.steps<200;i=self.i;self.visits.add(i);w=self.code[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op in(4,5,20,21):
                pred=self.equal(self.r[rs],self.r[rt]);pred=self.s.inverse(pred)if op in(5,21)else pred;take=self.choose(pred)
                if take or op in(4,5):self.execute(i+1)
                self.i=i+1+S16(w)if take else i+2
            elif op==3:
                t=((p.ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*i+8;self.execute(i+1);self.helper(t);self.i=i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(i+1);self.i=None
            else:self.execute(i);self.i=i+1
    def interface(self):return self.memory,self.private,self.trace,self.calls,self.fcsr,self.cc,self.hi,self.lo
    def returned(self):
        saved=(*range(16,24),26,27,28,30,31);assert self.r[29]==self.h and all(self.r[j]==self.initial_r[j]for j in saved)and self.f[20:]==self.initial_f[20:]
        return self.r[2],self.r[29],tuple(self.r[j]for j in saved),tuple(self.f[20:])

def check(original,raw,record_failure=False):
    records=[];coverage=[set(),set()]
    for phase in(0,8):
        s=Symbols();pending=deque([{}])
        while pending:
            choices=pending.popleft()
            try:machines=[Machine(w,s,choices,phase)for w in(original,raw)];[m.run_to()for m in machines]
            except NeedChoice as e:
                for value in(False,True):pending.append({**choices,e.args[0]:value})
                continue
            a,b=machines
            if a.interface()!=b.interface()or a.returned()!=b.returned():
                if record_failure:(p.O/'proof-first-failure-v2.json').write_text(json.dumps(dict(phase=phase,choices=choices,nodes=s.nodes),indent=2)+'\n')
                raise AssertionError(('Symbolic interface mismatch',phase,len(choices)))
            for side,m in enumerate(machines):coverage[side]|=m.visits
            records.append(dict(phase=phase,choices=len(choices),calls=len(a.calls)))
    return records,coverage

def main():
    blob,refs=p.payload(p.O/'selected-owner.o',p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>123I',(p.O/'original-target.bin').read_bytes());records,coverage=check(original,raw,True);controls=[]
    for name,index,value in(('state-address',11,0x263100fc),('matrix-height',22,0xc6240014),('subtraction-order',63,0x46064201),('ray-output',68,0xafaa0024),('coordinate-offset',96,0xa7380010),('mode-offset',108,0x922e0021)):
        assert raw[index]!=value;mutant=list(raw);mutant[index]=value
        try:check(original,tuple(mutant))
        except(AssertionError,KeyError)as ex:assert'Unsupported'not in str(ex);controls.append(name)
        else:raise AssertionError(('Ineffective control',name))
    dead=[sorted(set(range(123))-v)for v in coverage]
    row=dict(terminal_segments=len(records),stack_phases=2,finite_all_paths=True,all_200_frame_and_16_incoming_bytes_equal_at_helpers_and_return=True,all_123_words_have_unique_normalization_provenance=True,arbitrary_ABI_public_and_retained_private_buffer_effects=True,retained_matrix_projected_and_output_bytes=[64,12,12],hard_float_ray_F12_F14_arguments_checked=True,ordered_FP_multiplications_subtraction_truncations_and_full_status=True,returned_one_saved_registers_and_callee_saved_FP_equal=True,raw_caller_saved_FP_scratch_register_identity_not_claimed=True,reachable_words=[len(v)for v in coverage],unreachable_words=dead,effective_controls=controls,raw_fault_PCs_and_hardware_traps_not_claimed=True,disjoint_valid_public_objects_and_private_frame_domain=True,source_installed=False,matching_credit=0,segments=records)
    (p.O/'closed-proof.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='segments'}),flush=True)
if __name__=='__main__':main()
