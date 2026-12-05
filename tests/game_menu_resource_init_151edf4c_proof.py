"""Compositional equality at the resource loop and DF-command loop.

Private slots correspond by logical role; callees may affect public RAM and
their own argument homes, never inspect the caller's unexposed private slots.
The fixed KSEG0 address components are part of the MIPS execution contract.
"""
from pathlib import Path
from collections import deque
import json,struct,sys
from tools.experiments import game_menu_resource_init_151edf4c_match as p
from tools.tests.game_menu_resource_init_151edf4c_normalize import LABEL,FIXED_ALIASES
from tools.tests.game_record_hud_151ec3e8_terms import PriorMachine,Symbols,NeedChoice,U,S16,S32
ARITY={p.SYMBOLS['allocate_memory']:4,p.SYMBOLS['func_1502B6BC']:6,p.SYMBOLS['func_1510CE60']:5}
class Machine(PriorMachine):
    def __init__(self,code,s,choices,phase,root,raw):
        super().__init__(code,s,choices,phase);self.raw=raw;self.headers={39:'resources',79:'commands'}if raw else{38:'resources',79:'commands'};self.i=0 if root=='entry'else next(i for i,label in self.headers.items()if label==root);self.cut=None;self.private={self.h+j:s.node('PRIVATE-ENTRY',j)for j in range(-112,0,4)};self.initial_r=self.r[:]
        if root!='entry':
            for j in(1,2,3,*range(4,16),24,25):self.r[j]=s.node('DEAD',raw,j)
            self.r[29]=self.h-112
            for j in(*range(16,24),30,31):self.private[self.h-112+(32+4*(j-16)if j<24 else 64 if j==30 else 68)]=self.initial_r[j]
            I=s.node('LOGICAL','index');K=s.add(453,I);O=s.add(0,I,12);self.r[10]=s.add(O,5436 if raw else 0);self.r[11]=K
            for j,v in{16:255,18:1,19:0x80000000,20:252,21:0xfc127e05,22:0xfffff3f8,23:239,30:0x0f0a4000 if raw else 0x100000}.items():self.r[j]=v
            if root=='commands':
                self.r[3]=s.node('LOGICAL','command');self.r[17]=s.node('LOGICAL','resource');self.r[8]=0x100000 if raw else 0x0f0a4000;self.r[9]=223;self.private[self.h-112+72]=self.r[10];self.private[self.h-112+(80 if raw else 108)]=K
    def is_private(self,a):return isinstance(a,int)and self.h-112<=a<self.h
    def load(self,a,n=4):
        if self.is_private(a):assert n==4;return self.private[a]
        v=self.s.node('READ',self.memory,a,n);self.trace.append(('READ',a,n,v));return v
    def store(self,a,v,n=4):
        v=self.mask(v,(1<<(8*n))-1)if n!=4 else v
        if self.is_private(a):assert n==4;self.private[a]=v
        else:self.trace.append(('WRITE',a,n,v));self.memory=self.s.node('WRITE',self.memory,a,n,v)
    def execute(self,i):
        w=self.code[i];op,rt,rd,fn=w>>26,w>>16&31,w>>11&31,w&63
        if op==0 and fn==2:
            self.visits.add(i);v=self.r[rt];n=w>>6&31;self.r[rd]=v>>n if isinstance(v,int)else self.s.node('SRL',v,n);self.r[0]=0
        else:super().execute(i)
    def helper(self,t):
        assert t in ARITY;count=ARITY[t];args=tuple(self.r[4:4+min(count,4)])+tuple(self.load(self.r[29]+4*j)for j in range(4,count));homes=tuple(self.private[self.r[29]+4*j]for j in range(max(4,count)));sig=(t,args,self.memory,homes,self.fcsr,self.cc);effect=self.s.node('CALL',*sig);self.trace.append(('CALL',effect));self.calls.append(sig);self.memory=self.s.node('CALL-MEMORY',effect)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',effect,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',effect,j)
        for j in range(max(4,count)):self.private[self.r[29]+4*j]=self.s.node('ABI-HOME',effect,j)
        self.fcsr=self.s.node('CALL-FCSR',effect);self.cc=self.s.node('CALL-CC',effect);self.hi=self.s.node('CALL-HI',effect);self.lo=self.s.node('CALL-LO',effect)
    def run(self):
        while self.i is not None:
            if self.steps and self.i in self.headers:self.cut=self.headers[self.i];return self
            self.steps+=1;assert self.steps<160;at=self.i;w=self.code[at];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(at)
            if op in(4,5):
                pred=self.equal(self.r[rs],self.r[rt]);pred=self.s.inverse(pred)if op==5 else pred;take=self.choose(pred);self.execute(at+1);self.i=at+1+S16(w)if take else at+2
            elif op==3:
                target=((p.ENTRY+4*at+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*at+8;self.execute(at+1);self.helper(target);self.i=at+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(at+1);self.i=None
            else:self.execute(at);self.i=at+1
        assert all(self.r[j]==self.initial_r[j]for j in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.initial_f[20:];return self
    def logical(self):
        if self.cut is None:return dict(void_return=True,SP=self.r[29])
        K=self.r[11];O=self.s.add(self.r[10],-5436 if self.raw else 0);assert O==self.s.add(-5436,K,12)
        constants=[self.r[j]for j in(16,18,19,20,21,22,23,30)];assert constants==[255,1,0x80000000,252,0xfc127e05,0xfffff3f8,239,0x0f0a4000 if self.raw else 0x100000]
        result=dict(resourceId=K,byteOffset=O,SP=self.r[29])
        if self.cut=='commands':
            assert self.r[8]==(0x100000 if self.raw else 0x0f0a4000)and self.r[9]==223;assert self.private[self.h-112+72]==self.r[10]and self.private[self.h-112+(80 if self.raw else 108)]==K;result.update(command=self.r[3],resource=self.r[17])
        return result
    def observation(self):
        saved=tuple(self.private[self.h-112+j]for j in range(32,72,4));return self.cut,self.logical(),self.memory,saved,self.trace,self.calls,self.fcsr,self.cc,self.hi,self.lo

def check(original,raw):
    records=[];coverage=[set(),set()]
    for root in('entry','resources','commands'):
        for phase in(0,8):
            pending=deque([{}]);s=Symbols()
            while pending:
                choices=pending.popleft();a,b=Machine(original,s,choices,phase,root,False),Machine(raw,s,choices,phase,root,True)
                try:a.run();b.run()
                except NeedChoice as ex:
                    for v in(False,True):pending.append({**choices,ex.args[0]:v})
                    continue
                assert a.observation()==b.observation(),('Correspondence',root,phase,[j for j,(x,y)in enumerate(zip(a.observation(),b.observation()))if x!=y]);coverage[0]|=a.visits;coverage[1]|=b.visits;records.append(dict(root=root,phase=phase,end=a.cut,predicates=len(choices),calls=[hex(sig[0])for sig in a.calls]))
    assert coverage[0]==coverage[1]==set(range(142)),[sorted(set(range(142))-v)for v in coverage];return records

def main():
    for name,value in FIXED_ALIASES.items():assert p.SYMBOLS[name]==value
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>142I',(p.O/'original-target.bin').read_bytes());records=check(original,raw);controls=[]
    for name,word,replacement in(('allocation-size',0x240401a8,0x240401a4),('path-component',0x240f0009,0x240f0008),('resource-id',0x240b01c5,0x240b01c4),('affine-offset',0x240a153c,0x240a1538),('retain',0x02403025,0x00003025),('terminator',0x240900df,0x240900de),('vertex-alpha',0xa050000f,0xa040000f),('combine-mode',0x36b57e05,0x36b57e04),('render-mode',0x37de4000,0x37de4001),('record-count',0x240101e3,0x240101e2)):
        bad=list(raw);bad[bad.index(word)]=replacement
        try:check(original,tuple(bad))
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective control',name))
    result=dict(candidate=LABEL,terminal_segments=len(records),segments=records,inductive_headers={'resources':[38,39],'commands':[79,79]},both_back_edges_closed_without_iteration_bound=True,all_142_original_and_raw_words_reached=True,all_word32_values_and_arbitrary_public_aliases=True,arbitrary_ABI_public_and_own_home_effects=True,private_112_byte_frame_saved_registers_and_logical_slot_correspondence=True,affine_cursor_bias_and_constant_role_lifetimes_qualified=True,void_result_no_unpromised_volatile_return_word_claimed=True,fixed_KSEG0_components=FIXED_ALIASES,raw_fault_PC_private_alias_or_hardware_timing_claimed=False,effective_controls=controls,source_installed=False,matching_credit=0);(p.O/'closed-proof.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='segments'}),flush=True)
if __name__=='__main__':main()
