"""All-word32 acyclic correspondence with arbitrary public aliases/ABI effects.

The two bodies share their complete private frame at each helper boundary.
Scratch registers, raw return-PCs and raw instruction faults are outside this
source-level contract. Literal normalized code is qualified independently.
"""
from pathlib import Path
from collections import deque
import importlib.util,json,struct,sys
from tools.experiments import game_timed_hud_151ec1f0_match as p
from tools.tests.game_timed_hud_151ec1f0_normalize import LABEL,normalize
from tools.tests.game_linked_emitter_150faaec_proof import Symbols,NeedChoice
U=lambda v:v&0xffffffff
S16=lambda v:((v&65535)^32768)-32768
S32=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
DRAW=0x151ed430;FINISH=0x15096934
class Machine:
    def __init__(self,code,s,choices,phase=0):
        self.code=code;self.s=s;self.choices=choices;self.i=0;self.h=0x1000000+phase;self.steps=0;self.visits=set()
        self.r=[s.node('GPR-ENTRY',j)for j in range(32)];self.r[0]=0;self.r[4]=s.node('commands');self.r[29]=self.h;self.r[31]=s.node('ROOT-RETURN');self.initial_r=self.r[:]
        self.f=[s.node('FPR-ENTRY',j)for j in range(32)];self.initial_f=self.f[:];self.fcsr=s.node('ENTRY-FCSR');self.cc=s.node('ENTRY-CC');self.hi=s.node('ENTRY-HI');self.lo=s.node('ENTRY-LO')
        self.private={self.h+j:s.node('PRIVATE-ENTRY',j)for j in range(-40,0,4)};self.memory=s.node('PUBLIC-ENTRY');self.trace=[];self.calls=[]
    def lt(self,a,b):return S32(a)<S32(b)if isinstance(a,int)and isinstance(b,int)else self.s.node('SLT',a,b)
    def bool32(self,v):return int(v)if isinstance(v,bool)else self.s.node('BOOL32',v)
    def equal(self,a,b):
        for x,y in((a,b),(b,a)):
            key=self.s.nodes.get(x)
            if key and key[0]=='BOOL32'and isinstance(y,int)and y in(0,1):return key[1]if y else self.s.inverse(key[1])
        return self.s.equal(a,b)
    def choose(self,pred):
        if isinstance(pred,bool):return pred
        key=self.s.nodes.get(pred)
        if key and key[0]=='NOT':return not self.choose(key[1])
        if pred not in self.choices:raise NeedChoice(pred)
        return self.choices[pred]
    def mask(self,v,n):return v&n if isinstance(v,int)else self.s.node('AND',v,n)
    def load(self,a,n=4):
        if isinstance(a,int)and self.h-40<=a<self.h:assert n==4;return self.private[a]
        value=self.s.node('READ',self.memory,a,n);self.trace.append(('READ',a,n,value));return value
    def store(self,a,value,n=4):
        value=self.mask(value,(1<<(8*n))-1)if n!=4 else value
        if isinstance(a,int)and self.h-40<=a<self.h:assert n==4;self.private[a]=value
        else:self.trace.append(('WRITE',a,n,value));self.memory=self.s.node('WRITE',self.memory,a,n,value)
    def execute(self,i):
        self.visits.add(i);w=self.code[i];op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63;imm=S16(w)
        if not w:pass
        elif op==9:self.r[rt]=self.s.add(self.r[rs],imm)
        elif op==15:self.r[rt]=(w&65535)<<16
        elif op==10:self.r[rt]=self.bool32(self.lt(self.r[rs],imm))
        elif op==12:self.r[rt]=self.mask(self.r[rs],w&65535)
        elif op==13:self.r[rt]=U(self.r[rs]|(w&65535))if isinstance(self.r[rs],int)else self.s.node('OR',self.r[rs],w&65535)
        elif op==0 and fn==0:self.r[rd]=self.s.add(0,self.r[rt],1<<(w>>6&31))
        elif op==0 and fn in(33,35):self.r[rd]=self.s.add(self.r[rs],self.r[rt],1 if fn==33 else-1)
        elif op==0 and fn==37:
            a,b=self.r[rs],self.r[rt]
            if a==0:self.r[rd]=b
            elif b==0:self.r[rd]=a
            elif isinstance(a,int)and isinstance(b,int):self.r[rd]=U(a|b)
            else:self.r[rd]=self.s.node('OR',*sorted((a,b),key=str))
        elif op in(35,36):self.r[rt]=self.load(self.s.add(self.r[rs],imm),4 if op==35 else 1)
        elif op in(40,43):self.store(self.s.add(self.r[rs],imm),self.r[rt],1 if op==40 else 4)
        elif op==17 and rs==4:self.f[rd]=self.r[rt]
        elif op==57:self.store(self.s.add(self.r[rs],imm),self.f[rt])
        else:raise AssertionError(('Unsupported',i,hex(w)))
        self.r[0]=0
    def helper(self,t):
        assert t in(DRAW,FINISH);n=8 if t==DRAW else 1;args=tuple(self.r[4:4+min(n,4)])+tuple(self.load(self.r[29]+4*j)for j in range(4,n))
        if t==DRAW:assert args[6:]==(0x3f800000,0)
        sig=(t,args,self.memory,tuple(sorted(self.private.items())),self.fcsr,self.cc);effect=self.s.node('CALL',*sig);self.trace.append(('CALL',effect));self.calls.append(sig);self.memory=self.s.node('CALL-MEMORY',effect)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',effect,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',effect,j)
        for j in range(max(4,n)):self.private[self.r[29]+4*j]=self.s.node('ABI-HOME',effect,j)
        self.fcsr=self.s.node('CALL-FCSR',effect);self.cc=self.s.node('CALL-CC',effect);self.hi=self.s.node('CALL-HI',effect);self.lo=self.s.node('CALL-LO',effect)
    def run(self):
        while self.i is not None:
            self.steps+=1;assert self.steps<150;i=self.i;w=self.code[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
            if op in(1,4,5):
                if op==1:assert rt==1;predicate=self.s.inverse(self.lt(self.r[rs],0))
                else:predicate=self.equal(self.r[rs],self.r[rt]);predicate=self.s.inverse(predicate)if op==5 else predicate
                take=self.choose(predicate);self.execute(i+1);self.i=i+1+S16(w)if take else i+2
            elif op==3:
                target=((p.ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*i+8;self.execute(i+1);self.helper(target);self.i=i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(i+1);self.i=None
            else:self.execute(i);self.i=i+1
        assert all(self.r[j]==self.initial_r[j]for j in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.initial_f[20:]
        return self
    def observation(self):return self.memory,self.private,self.trace,self.calls,self.r[2],self.fcsr,self.cc,self.hi,self.lo
def check(original,raw):
    coverage=[set(),set()];paths=[]
    for phase in(0,8):
        pending=deque([{}]);s=Symbols()
        while pending:
            choices=pending.popleft();a,b=Machine(original,s,choices,phase),Machine(raw,s,choices,phase)
            try:a.run();b.run()
            except NeedChoice as ex:
                for v in(False,True):pending.append({**choices,ex.args[0]:v})
                continue
            if a.observation()!=b.observation():
                different=[j for j,(x,y)in enumerate(zip(a.observation(),b.observation()))if x!=y];raise AssertionError(('Correspondence',phase,different))
            coverage[0]|=a.visits;coverage[1]|=b.visits;paths.append(dict(phase=phase,predicates=len(choices),draw_calls=sum(sig[0]==DRAW for sig in a.calls),skipped=not a.calls))
    assert coverage[0]==set(range(126))and coverage[1]==set(range(125)),[sorted(set(range(len(code)))-seen)for code,seen in zip((original,raw),coverage)]
    return paths
def main():
    report=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/report['raw_object'],p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>126I',(p.O/'original-target.bin').read_bytes());paths=check(original,raw);controls=[]
    changes=[('wrong-scene',0x24010021,0x24010022),('wrong-first-boundary',0x28a1012d,0x28a1012c),('wrong-first-shift',0x000518c0,0x00051880),('wrong-reverse-origin',0x241901ac,0x241901ad),('wrong-final-origin',0x241901ea,0x241901eb),('wrong-green',0x3c0120ff,0x3c0121ff),('wrong-image-width',0x240c0005,0x240c0004)]
    for name,oldword,newword in changes:
        bad=list(raw);at=bad.index(oldword);bad[at]=newword
        try:check(original,tuple(bad))
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective control',name))
    at=next(i for i,w in enumerate(raw)if w>>26==3 and((w&0x3ffffff)<<2)==FINISH&0xfffffff);bad=list(raw);assert bad[at+1]==0x00402025;bad[at:at+4]=raw[at+2:at+4]+raw[at:at+2]
    try:check(original,tuple(bad))
    except AssertionError:controls.append('final-global-read-before-finish')
    else:raise AssertionError('Ineffective post-call reload control')
    row=dict(candidate=LABEL,terminal_paths=len(paths),paths=paths,all_126_original_and_125_raw_words_reached=True,all_word32_timer_values_and_modular_arithmetic=True,arbitrary_public_aliases=True,arbitrary_ABI_public_and_home_mutations=True,complete_private_frame_at_call_boundaries_equal=True,call_arguments_result_preserved_registers_and_status_equal=True,FP_arithmetic_or_commutation_used=False,raw_scratch_register_return_PC_fault_identity_claimed=False,effective_controls=controls,source_sha256=report['source_sha256'],source_installed=False,matching_credit=0)
    (p.O/'closed-proof.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='paths'}),flush=True)
if __name__=='__main__':main()
