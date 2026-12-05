"""Parametric complete constructor with exposed local records and callback effects."""
from pathlib import Path
from collections import deque
import json,struct,sys
from tools.experiments import game_callback_particle_151b7328_match as p
from tools.tests.game_callback_particle_151b7328_normalize import LABEL
from tools.tests.game_record_hud_151ec3e8_terms import PriorMachine,Symbols,NeedChoice,U,S16
RNG=p.SYMBOLS['func_150ADA20'];FRNG=p.SYMBOLS['func_150ADA68'];FACTORY=p.SYMBOLS['func_15147A80'];COPY=p.SYMBOLS['memcpy'];FREE=p.SYMBOLS['func_1516972C'];SUBMIT=p.SYMBOLS['func_15130280']
ARITY={RNG:0,FRNG:0,FACTORY:11,COPY:3,FREE:1,SUBMIT:6}
class Machine(PriorMachine):
    def __init__(self,code,s,choices,phase,raw):
        super().__init__(code,s,choices,phase);self.raw=raw;self.frame=self.h-256;self.ordinal=0;self.exposed={}
        self.private={self.frame+j:s.node('PRIVATE-BYTE',j)for j in range(276)}
        for j in range(4):self.r[4+j]=s.node('ARGUMENT',j)
        for j in range(4):self.private[self.h+16+j]=self.byte(s.node('ARGUMENT',4),24-8*j)
        self.initial_r=self.r[:]
    def address(self,a):
        if self.raw and isinstance(a,int)and self.frame+72<=a<self.frame+80:return a+4 if a<self.frame+76 else a-4
        return a
    def is_private(self,a,n):return isinstance(a,int)and self.frame<=a and a+n<=self.h+20
    def byte(self,v,shift):return(v>>shift)&255 if isinstance(v,int)else self.s.node('BYTE',v,shift)
    def pack(self,values):
        if all(isinstance(v,int)for v in values):return int.from_bytes(bytes(values),'big')
        keys=[self.s.nodes.get(v)for v in values]
        if len(values)==4 and all(k and k[0]=='BYTE'for k in keys)and len({k[1]for k in keys})==1 and[k[2]for k in keys]==[24,16,8,0]:return keys[0][1]
        return values[0]if len(values)==1 else self.s.node('PACK',*values)
    def load(self,a,n=4):
        if self.is_private(a,n):return self.pack([self.private[self.address(a+j)]for j in range(n)])
        terms,offset=self.s.parts(a)
        if len(terms)==1 and list(terms.values())==[4]:
            key=next(iter(terms));atom=self.s.nodes.get(key)
            if atom and atom[0]=='AND'and atom[2]==3 and n==4:
                assert offset==self.frame+80,('Palette base',offset-self.frame)
                return self.s.node('PALETTE-SELECT',key,*[self.load(offset+4*j)for j in range(4)])
        value=self.s.node('READ',self.memory,a,n);self.trace.append(('READ',a,n,value));return value
    def store(self,a,v,n=4):
        if self.is_private(a,n):
            for j in range(n):self.private[self.address(a+j)]=self.byte(v,8*(n-1-j))
        else:self.trace.append(('WRITE',a,n,self.s.node('LOW',v,8*n)if not isinstance(v,int)and n<4 else v&((1<<(8*n))-1)if isinstance(v,int)else v));self.memory=self.s.node('WRITE',self.memory,a,n,v)
    def execute(self,i):
        w=self.code[i];op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==41:self.visits.add(i);self.store(self.s.add(self.r[rs],S16(w)),self.r[rt],2)
        elif op==49:self.visits.add(i);self.f[rt]=self.load(self.s.add(self.r[rs],S16(w)))
        elif op==17 and rs==16 and fn in(0,2):
            self.visits.add(i);a,b,csr=self.f[rd],self.f[rt],self.fcsr;value=self.s.node('FP-VALUE',fn,a,b,csr);self.f[fd]=value;self.fcsr=self.s.node('FP-STATUS',fn,a,b,csr);self.trace.append(('FP',fn,a,b,csr,value,self.fcsr))
        else:super().execute(i)
        self.r[0]=0
    def helper(self,t,indirect=False):
        arity=2 if indirect else ARITY[t];args=tuple(self.r[4:4+min(4,arity)])+tuple(self.load(self.r[29]+4*j)for j in range(4,arity));snap=None
        if t==FACTORY and not indirect:assert args[0]==self.frame+228;self.exposed[228]=28;snap=tuple(self.private[self.frame+228+j]for j in range(28))
        if t==COPY and not indirect and args[1]==self.frame+212:self.exposed[212]=12;snap=tuple(self.private[self.frame+212+j]for j in range(12))
        if t==SUBMIT and not indirect:assert args[0]==self.frame+96;self.exposed[96]=112;snap=tuple(self.private[self.frame+96+j]for j in range(112))
        prior=tuple((at,tuple(self.private[self.frame+at+j]for j in range(n)))for at,n in sorted(self.exposed.items()))
        sig=(self.ordinal,t,args,self.memory,snap,prior,self.fcsr,self.cc);self.ordinal+=1;effect=self.s.node('CALL',*sig);self.trace.append(('CALL',effect));self.calls.append(sig);self.memory=self.s.node('CALL-MEMORY',effect)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',effect,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',effect,j)
        for j in range(max(4,arity)):self.store(self.r[29]+4*j,self.s.node('ABI-HOME',effect,j))
        for at,n in self.exposed.items():
            for j in range(n):self.private[self.frame+at+j]=self.s.node('EXPOSED-BYTE',effect,at,j)
        self.fcsr=self.s.node('CALL-FCSR',effect);self.cc=self.s.node('CALL-CC',effect);self.hi=self.s.node('CALL-HI',effect);self.lo=self.s.node('CALL-LO',effect)
    def run(self):
        while self.i is not None:
            self.steps+=1;assert self.steps<230;i=self.i;w=self.code[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
            if op in(4,5):
                pred=self.equal(self.r[rs],self.r[rt]);pred=self.s.inverse(pred)if op==5 else pred;take=self.choose(pred);self.execute(i+1);self.i=i+1+S16(w)if take else i+2
            elif op==3:
                t=((p.ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*i+8;self.execute(i+1);self.helper(t);self.i=i+2
            elif op==0 and w&63==9:
                t=self.r[rs];self.r[31]=p.ENTRY+4*i+8;self.execute(i+1);self.helper(t,True);self.i=i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(i+1);self.i=None
            else:self.execute(i);self.i=i+1
        assert all(self.r[j]==self.initial_r[j]for j in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.initial_f[20:];return self
    def observation(self):
        private={a:v for a,v in self.private.items()if not self.frame+72<=a<self.frame+80}
        return self.memory,private,self.trace,self.calls,self.r[2],self.fcsr,self.cc,self.hi,self.lo,self.r[29]
def check(original,raw):
    records=[];seen=[set(),set()]
    for phase in(0,8):
        pending=deque([{}]);s=Symbols()
        while pending:
            choices=pending.popleft();a,b=Machine(original,s,choices,phase,False),Machine(raw,s,choices,phase,True)
            try:a.run();b.run()
            except NeedChoice as ex:
                for value in(False,True):pending.append({**choices,ex.args[0]:value})
                continue
            assert a.observation()==b.observation(),('Correspondence',phase,[j for j,(x,y)in enumerate(zip(a.observation(),b.observation()))if x!=y]);seen[0]|=a.visits;seen[1]|=b.visits;records.append(dict(phase=phase,branches=len(choices),calls=len(a.calls)))
    assert seen[0]==seen[1]==set(range(212));return records
def main():
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>212I',(p.O/'original-target.bin').read_bytes());records=check(original,raw);controls=[]
    for label,i,xor in(('payload-size',45,1),('initial-header',48,4),('callback-index',59,4),('palette-mask',85,1),('extent-scale',119,1),('particle-color',113,1),('flag-home',172,4),('particle-tail',196,1)):
        bad=list(raw);bad[i]^=xor
        try:check(original,tuple(bad))
        except (AssertionError,KeyError):controls.append(label)
        else:raise AssertionError(('Ineffective control',label))
    result=dict(terminal_segments=len(records),segments=records,all_212_original_and_raw_words_reached=True,all_five_o32_argument_words=True,full_28_byte_request_12_byte_initial_header_112_byte_particle_observed=True,private_flag_cells_72_and_76_bijected=True,arbitrary_ABI_and_exposed_local_and_public_callback_effects=True,integer_RNG_and_palette_selection_parametric=True,FP_multiply_then_add_outcomes_and_status_parametric=True,return_and_saved_register_lifetime_equal=True,raw_physical_fault_order_or_hardware_FP_acceptance_claimed=False,effective_controls=controls,source_installed=False,matching_credit=0)
    (p.O/'closed-proof.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='segments'}),flush=True)
if __name__=='__main__':main()
