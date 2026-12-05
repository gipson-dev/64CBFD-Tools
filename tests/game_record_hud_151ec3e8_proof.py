"""Acyclic all-input instruction correspondence, with exact FP operation order.

The abstract FP result/status functions are shared, without commutation or
reassociation. Portable C qualification excludes invalid float-to-int casts;
literal normalized code and its fault states are checked separately.
"""
from pathlib import Path
from collections import deque
import json,struct,sys
from tools.experiments import game_record_hud_151ec3e8_match as p
from tools.tests.game_record_hud_151ec3e8_normalize import LABEL
from tools.tests.game_record_hud_151ec3e8_terms import PriorMachine,Symbols,NeedChoice,U,S16,S32
ALTERNATE=0x151ec648;STATUS=0x151ee184;DRAW=0x151ed430;ICON=0x151eebe8
class Machine(PriorMachine):
    def __init__(self,code,s,choices,phase=0):
        super().__init__(code,s,choices,phase);self.private={self.h+j:s.node('PRIVATE-ENTRY',j)for j in range(-48,0,4)};self.fp_events=[]
    def load(self,a,n=4):
        if isinstance(a,int)and self.h-48<=a<self.h:assert n==4;return self.private[a]
        value=self.s.node('READ',self.memory,a,n);self.trace.append(('READ',a,n,value));return value
    def store(self,a,v,n=4):
        v=self.mask(v,(1<<(8*n))-1)if n!=4 else v
        if isinstance(a,int)and self.h-48<=a<self.h:assert n==4;self.private[a]=v
        else:self.trace.append(('WRITE',a,n,v));self.memory=self.s.node('WRITE',self.memory,a,n,v)
    def execute(self,i):
        self.visits.add(i);w=self.code[i];op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==32:
            v=self.load(self.s.add(self.r[rs],S16(w)),1);self.r[rt]=U(((v&255)^128)-128)if isinstance(v,int)else self.s.node('SIGN-EXTEND8',v)
        elif op==0 and fn==42:self.r[rd]=self.bool32(self.lt(self.r[rs],self.r[rt]))
        elif op==0 and fn==3:
            v=self.r[rt];n=w>>6&31;self.r[rd]=U(S32(v)>>n)if isinstance(v,int)else self.s.node('SRA',v,n)
        elif op==0 and fn==25:
            a,b=self.r[rs],self.r[rt]
            if isinstance(a,int)and isinstance(b,int):self.lo=U(a*b);self.hi=U((a*b)>>32)
            else:self.lo=self.s.node('MULTU-LO',a,b);self.hi=self.s.node('MULTU-HI',a,b)
        elif op==0 and fn==18:self.r[rd]=self.lo
        elif op==49:self.f[rt]=self.load(self.s.add(self.r[rs],S16(w)))
        elif op==17 and rs==0:self.r[rt]=self.f[rd]
        elif op==17 and rs==16 and fn in(1,2,13,62):
            args=(self.f[rd],)if fn==13 else(self.f[rd],self.f[rt]);self.fp_events.append((fn,args,self.fcsr));result=self.s.node('FP-RESULT',fn,args,self.fcsr)
            if fn==62:self.cc=result
            else:self.f[fd]=result
            self.fcsr=self.s.node('FP-STATUS',fn,args,self.fcsr)
        else:return super().execute(i)
        self.r[0]=0
    def helper(self,t):
        assert t in(ALTERNATE,STATUS,DRAW,ICON);n=8 if t==DRAW else 2 if t==ICON else 1;args=tuple(self.r[4:4+min(n,4)])+tuple(self.load(self.r[29]+4*j)for j in range(4,n));sig=(t,args,self.memory,tuple(sorted(self.private.items())),self.fcsr,self.cc);effect=self.s.node('CALL',*sig);self.trace.append(('CALL',effect));self.calls.append(sig);self.memory=self.s.node('CALL-MEMORY',effect)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',effect,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',effect,j)
        for j in range(max(4,n)):self.private[self.r[29]+4*j]=self.s.node('ABI-HOME',effect,j)
        self.fcsr=self.s.node('CALL-FCSR',effect);self.cc=self.s.node('CALL-CC',effect);self.hi=self.s.node('CALL-HI',effect);self.lo=self.s.node('CALL-LO',effect)
    def run(self):
        while self.i is not None:
            self.steps+=1;assert self.steps<200;i=self.i;w=self.code[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
            if op in(1,4,5,20,21)or(op==17 and rs==8):
                likely=op in(20,21)or(op==1 and rt in(2,3))or(op==17 and rt&2)
                if op==1:
                    assert rt in(1,3);predicate=self.s.inverse(self.lt(self.r[rs],0))
                elif op==17:predicate=self.cc if rt&1 else self.s.inverse(self.cc)
                else:predicate=self.equal(self.r[rs],self.r[rt]);predicate=self.s.inverse(predicate)if op in(5,21)else predicate
                take=self.choose(predicate)
                if take or not likely:self.execute(i+1)
                self.i=i+1+S16(w)if take else i+2
            elif op==3:
                target=((p.ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*i+8;self.execute(i+1);self.helper(target);self.i=i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(i+1);self.i=None
            else:self.execute(i);self.i=i+1
        assert all(self.r[j]==self.initial_r[j]for j in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.initial_f[20:];return self
    def observation(self):return super().observation()+(self.fp_events,)
def check(original,raw):
    paths=[];seen=[set(),set()]
    for phase in(0,8):
        pending=deque([{}]);s=Symbols()
        while pending:
            choices=pending.popleft();a,b=Machine(original,s,choices,phase),Machine(raw,s,choices,phase)
            try:a.run();b.run()
            except NeedChoice as ex:
                for value in(False,True):pending.append({**choices,ex.args[0]:value})
                continue
            assert a.observation()==b.observation(),('Correspondence',phase,[j for j,(x,y)in enumerate(zip(a.observation(),b.observation()))if x!=y]);seen[0]|=a.visits;seen[1]|=b.visits;paths.append(dict(phase=phase,predicates=len(choices),calls=[hex(sig[0])for sig in a.calls]))
    assert seen[0]==set(range(152))and seen[1]==set(range(153)),[sorted(set(range(len(code)))-v)for code,v in zip((original,raw),seen)];return paths
def main():
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>152I',(p.O/'original-target.bin').read_bytes());paths=check(original,raw);controls=[]
    for name,word,replacement in(('wrong-mode',0x24060001,0x24060002),('wrong-ramp-step',0x0018c880,0x0018c840),('wrong-state-offset',0x8085003e,0x8085003d),('wrong-half',0x3c013f00,0x3c013e80),('wrong-scale',0x3c014400,0x3c014380),('wrong-product-shift',0x0002c203,0x0002c243),('wrong-saturation',0x2b0100fe,0x2b0100ff),('wrong-menu-index',0x8c4dffd8,0x8c4dffdc)):
        bad=list(raw);bad[bad.index(word)]=replacement
        try:check(original,tuple(bad))
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective control',name))
    result=dict(candidate=LABEL,terminal_paths=len(paths),paths=paths,all_152_original_and_153_raw_words_reached=True,all_word32_integer_and_abstract_FP_values=True,FP_result_and_status_functions_arbitrary_but_identically_ordered=True,arbitrary_public_aliases_and_ABI_effects=True,complete_private_frame_at_call_boundaries_equal=True,call_arguments_result_preserved_registers_and_status_equal=True,portable_C_invalid_float_to_integer_conversion_claimed=False,FP_commutation_or_reassociation=False,raw_fault_PC_or_hardware_traps_claimed=False,effective_controls=controls,source_installed=False,matching_credit=0)
    (p.O/'closed-proof.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='paths'}),flush=True)
if __name__=='__main__':main()
