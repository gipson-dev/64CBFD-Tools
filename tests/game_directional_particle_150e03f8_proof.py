"""Independent straight-line terms for all ten calls, FP order and private lifetimes."""
from pathlib import Path
import json, struct, sys
from tools.experiments import game_directional_particle_150e03f8_match as p
from tools.tests.game_record_hud_151ec3e8_terms import PriorMachine,Symbols,U,S16,S32

RNG=p.SYMBOLS['func_150ADA20'];FRNG=p.SYMBOLS['func_150ADA68']
VECTOR=p.SYMBOLS['func_15143794'];SUBMIT=p.SYMBOLS['func_151A26EC']
ARITY={RNG:0,FRNG:0,VECTOR:4,SUBMIT:17}

class Machine(PriorMachine):
    def __init__(self,code,s,phase,raw):
        super().__init__(code,s,{},phase)
        self.raw=raw;self.frame=self.h-144;self.ordinal=0
        self.private={self.frame+j:s.node('PRIVATE-ENTRY-BYTE',j)for j in range(172)}
        self.f[12]=s.node('ARGUMENT',0);self.f[14]=s.node('ARGUMENT',1)
        self.r[6]=s.node('ARGUMENT',2);self.r[7]=s.node('ARGUMENT',3)
        for j in range(4,7):self.store(self.h+4*j,s.node('ARGUMENT',j))
        self.initial_r=self.r[:];self.initial_f=self.f[:]
    def address(self,a):
        # Independent five-cell permutation. None is exposed to a provider or
        # overlaps outgoing homes, saved RA, vectors or incoming arguments.
        if self.raw and isinstance(a,int):
            off=a-self.frame;cell=off&~3
            pairs={84:96,96:104,104:88,88:92,92:84}
            if cell in pairs:return self.frame+pairs[cell]+(off&3)
        return a
    def is_private(self,a,n):return isinstance(a,int)and self.frame<=a and a+n<=self.h+28
    def byte(self,v,shift):return(v>>shift)&255 if isinstance(v,int)else self.s.node('BYTE',v,shift)
    def pack(self,values):
        if all(isinstance(v,int)for v in values):return int.from_bytes(bytes(values),'big')
        keys=[self.s.nodes.get(v)for v in values]
        if len(values)==4 and all(k and k[0]=='BYTE'for k in keys)and len({k[1]for k in keys})==1 and[k[2]for k in keys]==[24,16,8,0]:return keys[0][1]
        return values[0]if len(values)==1 else self.s.node('PACK',*values)
    def load(self,a,n=4):
        if self.is_private(a,n):return self.pack([self.private[self.address(a+j)]for j in range(n)])
        value=self.s.node('READ',self.memory,a,n);self.trace.append(('READ',a,n,value));return value
    def store(self,a,v,n=4):
        if self.is_private(a,n):
            for j in range(n):self.private[self.address(a+j)]=self.byte(v,8*(n-1-j))
        else:self.trace.append(('WRITE',a,n,v));self.memory=self.s.node('WRITE',self.memory,a,n,v)
    def execute(self,i):
        w=self.code[i];op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==49:self.visits.add(i);self.f[rt]=self.load(self.s.add(self.r[rs],S16(w)))
        elif op==0 and fn==3:
            self.visits.add(i);v=self.r[rt];self.r[rd]=U(S32(v)>>(w>>6&31))if isinstance(v,int)else self.s.node('SRA32',v,w>>6&31)
        elif op==0 and fn==27:
            self.visits.add(i);a,b=self.r[rs],self.r[rt];assert isinstance(b,int)and b>0
            self.hi=a%b if isinstance(a,int)else self.s.node('REM-U32',a,b);self.lo=a//b if isinstance(a,int)else self.s.node('DIV-U32',a,b)
        elif op==0 and fn==16:self.visits.add(i);self.r[rd]=self.hi
        elif op==17 and rs==0:self.visits.add(i);self.r[rt]=self.f[rd]
        elif op==17 and rs==16 and fn==6:self.visits.add(i);self.f[fd]=self.f[rd]
        elif op==17 and rs==16 and fn in(0,2,7):
            self.visits.add(i);a,b,csr=self.f[rd],self.f[rt]if fn!=7 else None,self.fcsr
            value=self.s.node('FP-VALUE',fn,a,b,csr);self.f[fd]=value
            self.fcsr=self.s.node('FP-STATUS',fn,a,b,csr);self.trace.append(('FP',fn,a,b,csr,value,self.fcsr))
        else:super().execute(i)
        self.r[0]=0
    def helper(self,t):
        assert t in ARITY
        argc=ARITY[t];args=tuple(self.r[4:4+min(4,argc)])+tuple(self.load(self.r[29]+4*j)for j in range(4,argc))
        exposed=tuple(tuple(self.private[args[k]+j]for j in range(12))for k in range(3))if t==SUBMIT else None
        if t==VECTOR:assert args[3]==self.frame+120
        if t==SUBMIT:assert args[:3]==(self.frame+132,self.frame+108,self.frame+120)
        sig=(self.ordinal,t,args,self.memory,exposed,self.fcsr,self.cc,tuple(sorted(self.private.items())))
        self.ordinal+=1;effect=self.s.node('CALL',*sig);self.trace.append(('CALL',effect));self.calls.append(sig)
        self.memory=self.s.node('CALL-MEMORY',effect)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',effect,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',effect,j)
        for j in range(max(4,argc)):self.store(self.frame+4*j,self.s.node('ABI-HOME',effect,j))
        if t in(VECTOR,SUBMIT):
            pointers=(args[3],)if t==VECTOR else args[:3]
            for number,ptr in enumerate(pointers):
                for j in range(12):self.private[ptr+j]=self.s.node('EXPOSED-VECTOR-BYTE',effect,number,j)
        self.fcsr=self.s.node('CALL-FCSR',effect);self.cc=self.s.node('CALL-CC',effect)
        self.hi=self.s.node('CALL-HI',effect);self.lo=self.s.node('CALL-LO',effect)
    def run(self):
        while self.i is not None:
            i=self.i;w=self.code[i];op,rs=w>>26,w>>21&31;self.steps+=1;assert self.steps<130
            self.visits.add(i)
            if op==3:
                t=((p.ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2)
                self.r[31]=p.ENTRY+4*i+8;self.execute(i+1);self.helper(t);self.i=i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(i+1);self.i=None
            else:self.execute(i);self.i=i+1
        assert self.ordinal==10
        assert all(self.r[j]==self.initial_r[j]for j in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.initial_f[20:]
        return self
    def observation(self):return self.memory,self.private,self.trace,self.calls,self.r[2],self.fcsr,self.cc,self.hi,self.lo

def check(original,raw):
    records=[]
    for phase in(0,8):
        s=Symbols();a=Machine(original,s,phase,False).run();b=Machine(raw,s,phase,True).run()
        if a.observation()!=b.observation():
            (p.O/'proof-first-failure.json').write_text(json.dumps(dict(phase=phase,original_calls=a.calls,raw_calls=b.calls,nodes=s.nodes),indent=2)+'\n')
            raise AssertionError(('Correspondence',phase,[j for j,(x,y)in enumerate(zip(a.observation(),b.observation()))if x!=y]))
        assert a.visits==b.visits==set(range(128))
        records.append(dict(phase=phase,calls=len(a.calls),original_words=len(a.visits),raw_words=len(b.visits)))
    return records

def main():
    report=json.loads((p.O/'direction-vectors-01-report.json').read_bytes());blob,refs=p.payload(p.R/report['raw_object'],p.FN)
    raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>128I',(p.O/'original-target.bin').read_bytes());records=check(original,raw)
    controls=[]
    changes=[('angle-modulus',13,raw[13]^1),('vector-output-home',16,raw[16]^4),
             ('live-speed-global',34,raw[34]^4),('velocity-negation',40,raw[40]^1),
             ('first-sample-home',68,raw[68]^4),('final-vector-pointer',121,raw[121]^4),
             ('owner-channel-byte',114,raw[114]^1),('coefficient',116,raw[116]^1)]
    for label,i,value in changes:
        mutant=list(raw);mutant[i]=value
        try:check(original,tuple(mutant))
        except(AssertionError,KeyError)as error:
            assert 'Unsupported'not in str(error),('Unsupported control',label,error)
            controls.append(label)
        else:raise AssertionError(('Ineffective control',label,i))
    row=dict(terminal_segments=len(records),segments=records,all_128_original_and_raw_words_reached=True,
             all_ten_ordered_calls_and_seven_incoming_words=True,all_17_submission_words_and_36_vector_bytes=True,
             full_private_frame_and_incoming_homes_bijected_at_every_call=True,
             five_unpassed_private_cells_bijected=True,ordered_FP_operands_values_and_status_parametric=True,
             arbitrary_ABI_public_and_exposed_vector_effects=True,integer_RNG_unsigned_modulo_and_float_RNG_bits_arbitrary=True,
             constant_unsigned_divisors_nonzero=True,void_callback_result_unused=True,effective_controls=controls,
             raw_physical_private_fault_order_or_hardware_FP_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'closed-proof.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
