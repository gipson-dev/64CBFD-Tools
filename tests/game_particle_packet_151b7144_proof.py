"""Whole-function terms: full packet exposure, hidden flag-slot bijection and FP order."""
from pathlib import Path
from collections import deque
import json,struct,sys
from tools.experiments import game_particle_packet_151b7144_match as p
from tools.tests.game_particle_packet_151b7144_normalize import LABEL
from tools.tests.game_record_hud_151ec3e8_terms import PriorMachine,Symbols,NeedChoice,U,S16
RANDOM=p.SYMBOLS['func_150ADA20'];FLOAT=p.SYMBOLS['func_150ADA68'];SUBMIT=p.SYMBOLS['func_15130280'];ARITY={RANDOM:0,FLOAT:0,SUBMIT:6}
class Machine(PriorMachine):
    def __init__(self,code,s,choices,phase,raw):
        super().__init__(code,s,choices,phase);self.raw=raw;self.frame=self.h-152;self.ordinal=0;self.packet_exposed=False
        self.private={self.frame+j:s.node('PRIVATE-BYTE',j)for j in range(164)}
        for j in range(3):self.r[4+j]=s.node('ARGUMENT',j)
        self.initial_r=self.r[:]
    def address(self,a):
        # A bijection on two hidden four-byte cells; neither is in the packet,
        # saved registers, incoming homes or any helper's outgoing argument area.
        if self.raw and isinstance(a,int)and self.frame+32<=a<self.frame+40:return a+4 if a<self.frame+36 else a-4
        return a
    def is_private(self,a,n):return isinstance(a,int)and self.frame<=a and a+n<=self.h+12
    def byte(self,v,shift):
        if isinstance(v,int):return(v>>shift)&255
        return self.s.node('BYTE',v,shift)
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
        else:self.trace.append(('WRITE',a,n,self.s.node('LOW',v,8*n)if not isinstance(v,int)and n<4 else v&((1<<(8*n))-1)if isinstance(v,int)else v));self.memory=self.s.node('WRITE',self.memory,a,n,v)
    def execute(self,i):
        w=self.code[i];op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==41:self.visits.add(i);self.store(self.s.add(self.r[rs],S16(w)),self.r[rt],2)
        elif op==49:self.visits.add(i);self.f[rt]=self.load(self.s.add(self.r[rs],S16(w)))
        elif op==0 and fn==27:
            self.visits.add(i);a,b=self.r[rs],self.r[rt];assert isinstance(b,int)and b>0;self.hi=a%b if isinstance(a,int)else self.s.node('REM-U32',a,b);self.lo=a//b if isinstance(a,int)else self.s.node('DIV-U32',a,b)
        elif op==0 and fn==16:self.visits.add(i);self.r[rd]=self.hi
        elif op==17 and rs==16 and fn in(0,2):
            self.visits.add(i);a,b,csr=self.f[rd],self.f[rt],self.fcsr;value=self.s.node('FP-VALUE',fn,a,b,csr);self.f[fd]=value;self.fcsr=self.s.node('FP-STATUS',fn,a,b,csr);self.trace.append(('FP',fn,a,b,csr,value,self.fcsr))
        else:super().execute(i)
        self.r[0]=0
    def helper(self,t):
        assert t in ARITY;args=tuple(self.r[4:4+min(4,ARITY[t])])+tuple(self.load(self.r[29]+4*j)for j in range(4,ARITY[t]));packet=tuple(self.private[self.frame+40+j]for j in range(112))if t==SUBMIT else None
        if t==SUBMIT:assert args[0]==self.frame+40;self.packet_exposed=True
        sig=(self.ordinal,t,args,self.memory,packet,self.fcsr,self.cc);self.ordinal+=1;effect=self.s.node('CALL',*sig);self.trace.append(('CALL',effect));self.calls.append(sig);self.memory=self.s.node('CALL-MEMORY',effect)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',effect,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',effect,j)
        for j in range(max(4,ARITY[t])):self.store(self.r[29]+4*j,self.s.node('ABI-HOME',effect,j))
        if packet is not None:
            for j in range(112):self.private[self.frame+40+j]=self.s.node('EXPOSED-PACKET-BYTE',effect,j)
        self.fcsr=self.s.node('CALL-FCSR',effect);self.cc=self.s.node('CALL-CC',effect);self.hi=self.s.node('CALL-HI',effect);self.lo=self.s.node('CALL-LO',effect)
    def run(self):
        while self.i is not None:
            self.steps+=1;assert self.steps<130;i=self.i;w=self.code[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
            if op in(4,5):
                pred=self.equal(self.r[rs],self.r[rt]);pred=self.s.inverse(pred)if op==5 else pred;take=self.choose(pred);self.execute(i+1);self.i=i+1+S16(w)if take else i+2
            elif op==3:
                t=((p.ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*i+8;self.execute(i+1);self.helper(t);self.i=i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(i+1);self.i=None
            else:self.execute(i);self.i=i+1
        assert self.packet_exposed and self.ordinal==6
        assert all(self.r[j]==self.initial_r[j]for j in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.initial_f[20:];return self
    def observation(self):
        # Hidden local flag cells have no post-return interface. Every packet
        # byte, outgoing/incoming home and saved register remains represented.
        private={a:v for a,v in self.private.items()if not self.frame+32<=a<self.frame+40}
        return self.memory,private,self.trace,self.calls,self.fcsr,self.cc,self.hi,self.lo,self.r[29]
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
    assert seen[0]==seen[1]==set(range(121));return records
def main():
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>121I',(p.O/'original-target.bin').read_bytes());records=check(original,raw);controls=[]
    for label,i,badword in(('private-flag-load',28,raw[28]^4),('flag-constant',36,raw[36]^0x100),('particle-color',53,raw[53]^1),('alpha-divisor',84,raw[84]^1),('lifetime-divisor',90,raw[90]^1),('actor-position',74,raw[74]^4),('extent-constant',96,raw[96]^1),('context-home',103,raw[103]^4)):
        bad=list(raw);bad[i]=badword
        try:check(original,tuple(bad))
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective control',label))
    result=dict(terminal_segments=len(records),segments=records,all_121_original_and_raw_words_reached=True,three_o32_argument_words_and_low_byte_priority=True,all_112_packet_bytes_including_untouched_initial_bytes_observed=True,private_flag_cells_32_and_36_bijected=True,private_frame_bytes=152,packet_start=40,packet_bytes=112,full_saved_register_and_incoming_home_lifetime_equal=True,arbitrary_ABI_public_and_exposed_packet_effects=True,integer_RNG_modulo_values_and_float_RNG_bits_arbitrary=True,FP_multiply_then_add_outcomes_and_status_parametric=True,associative_flag_OR_expression_preserved=True,raw_physical_fault_private_alias_or_hardware_FP_acceptance_claimed=False,effective_controls=controls,source_installed=False,matching_credit=0);(p.O/'closed-proof.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='segments'}),flush=True)
if __name__=='__main__':main()
