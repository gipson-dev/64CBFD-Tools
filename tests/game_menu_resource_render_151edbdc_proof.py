"""Whole-function parametric FP/ABI proof with an inductive copied-list loop.

The first152 words, including every FP operation and memory access, are
identical. FP values, compare flags and status updates remain arbitrary but
identically ordered functions; no IEEE payload or hardware trap model is used.
"""
from pathlib import Path
from collections import deque
import json,struct,sys
from tools.experiments import game_menu_resource_render_151edbdc_match as p
from tools.tests.game_menu_resource_render_151edbdc_normalize import LABEL,FIXED_IDS
from tools.tests.game_record_hud_151ec3e8_terms import PriorMachine,Symbols,NeedChoice,U,S16,S32
IDENT=p.SYMBOLS['guMtxIdentF'];UPDATE=p.SYMBOLS['func_1503F4B0'];RANDOM=p.SYMBOLS['func_150ADA20'];ACQUIRE=p.SYMBOLS['func_1510D0EC'];ARITY={IDENT:1,UPDATE:1,RANDOM:0,ACQUIRE:4}
class Machine(PriorMachine):
    def __init__(self,code,s,choices,phase,root,raw):
        super().__init__(code,s,choices,phase);self.raw=raw;self.i=root;self.cut=None;self.private={self.h+j:s.node('PRIVATE-ENTRY',j)for j in range(-40,20,4)}
        for j in range(4):self.r[4+j]=s.node('ARGUMENT',j)
        self.private[self.h+16]=s.node('ARGUMENT',4);self.initial_r=self.r[:]
        if root:
            for j in(1,2,3,*range(4,16),24,25):self.r[j]=s.node('DEAD',raw,j)
            self.r[29]=self.h-40
            for j,offset in((16,20),(17,24),(31,28)):self.private[self.h-40+offset]=self.initial_r[j]
            self.private[self.h-8]=s.node('ARGUMENT',0)
            R,I,C=(s.node('LOGICAL',name)for name in('owner','index','commands'));self.r[17]=R;self.r[3]=I;self.r[16]=self.r[2]=C;self.r[4]=s.add(R,I,4);self.r[8]=0xde000000;self.r[13 if raw else 24]=p.SYMBOLS['D_80090128']
    def is_private(self,a):return isinstance(a,int)and self.h-40<=a<self.h+20
    def load(self,a,n=4):
        if self.is_private(a):assert n==4;return self.private[a]
        value=self.s.node('READ',self.memory,a,n);self.trace.append(('READ',a,n,value));return value
    def mask(self,v,n):
        if isinstance(v,int):return v&n
        key=self.s.nodes.get(v)
        if key and key[0]=='AND':return self.mask(key[1],key[2]&n)
        return self.s.node('AND',v,n)
    def store(self,a,v,n=4):
        value=self.mask(v,(1<<(8*n))-1)if n!=4 else v
        if self.is_private(a):assert n==4;self.private[a]=value
        else:self.trace.append(('WRITE',a,n,value));self.memory=self.s.node('WRITE',self.memory,a,n,value)
    def execute(self,i):
        w=self.code[i];op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==49:self.visits.add(i);self.f[rt]=self.load(self.s.add(self.r[rs],S16(w)))
        elif op==33:
            self.visits.add(i);value=self.load(self.s.add(self.r[rs],S16(w)),2);self.r[rt]=U(((value&65535)^32768)-32768)if isinstance(value,int)else self.s.node('SIGN16',value);self.r[0]=0
        elif op==17 and rs==16 and fn in(2,50):
            self.visits.add(i);a,b,csr,cc=self.f[rd],self.f[rt],self.fcsr,self.cc;key=(fn,a,b,csr,cc)
            if fn==50:value=None;self.cc=self.s.node('FP-COMPARE',*key)
            else:value=self.s.node('FP-VALUE',*key);self.f[fd]=value
            self.fcsr=self.s.node('FP-STATUS',*key);self.trace.append(('FP',key,value,self.fcsr,self.cc))
        elif op==0 and fn==42:self.visits.add(i);self.r[rd]=self.bool32(self.lt(self.r[rs],self.r[rt]));self.r[0]=0
        else:super().execute(i)
    def helper(self,t):
        assert t in ARITY;count=ARITY[t];args=tuple(self.r[4:4+count]);sig=(t,args,self.memory,tuple(sorted(self.private.items())),self.fcsr,self.cc);effect=self.s.node('CALL',*sig);self.trace.append(('CALL',effect));self.calls.append(sig);self.memory=self.s.node('CALL-MEMORY',effect)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',effect,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',effect,j)
        for j in range(4):self.private[self.r[29]+4*j]=self.s.node('ABI-HOME',effect,j)
        self.fcsr=self.s.node('CALL-FCSR',effect);self.cc=self.s.node('CALL-CC',effect);self.hi=self.s.node('CALL-HI',effect);self.lo=self.s.node('CALL-LO',effect)
    def run(self):
        while self.i is not None:
            if self.steps and self.i==200:self.cut=200;return self
            self.steps+=1;assert self.steps<260;at=self.i;w=self.code[at];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(at)
            if op in(4,5,6,20,21)or op==17 and rs==8:
                if op==17:pred=self.cc if rt&1 else self.s.inverse(self.cc);likely=bool(rt&2)
                elif op==6:pred=self.s.inverse(self.lt(0,self.r[rs]));likely=False
                else:pred=self.equal(self.r[rs],self.r[rt]);pred=self.s.inverse(pred)if op in(5,21)else pred;likely=op in(20,21)
                take=self.choose(pred)
                if take or not likely:self.execute(at+1)
                self.i=at+1+S16(w)if take else at+2
            elif op==3:
                target=((p.ENTRY+4*at+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*at+8;self.execute(at+1);self.helper(target);self.i=at+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(at+1);self.i=None
            else:self.execute(at);self.i=at+1
        assert all(self.r[j]==self.initial_r[j]for j in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.initial_f[20:];return self
    def logical(self):
        if self.cut is None:return dict(result=self.r[2],SP=self.r[29])
        R,I,C=self.r[17],self.r[3],self.r[16];assert self.r[2]==C and self.r[4]==self.s.add(R,I,4)and self.r[8]==0xde000000 and self.r[13 if self.raw else 24]==p.SYMBOLS['D_80090128'];return dict(owner=R,index=I,commands=C,SP=self.r[29])
    def observation(self):return self.cut,self.logical(),self.memory,self.private,self.trace,self.calls,self.fcsr,self.cc,self.hi,self.lo
def check(original,raw):
    assert original[:152]==raw[:152],('FP/matrix/setup prefix changed',next(i for i,(a,b)in enumerate(zip(original,raw))if a!=b))
    records=[];coverage=[set(),set()]
    for root in(0,200):
        for phase in(0,8):
            pending=deque([{}]);s=Symbols()
            while pending:
                choices=pending.popleft();a,b=Machine(original,s,choices,phase,root,False),Machine(raw,s,choices,phase,root,True)
                try:a.run();b.run()
                except NeedChoice as ex:
                    for value in(False,True):pending.append({**choices,ex.args[0]:value})
                    continue
                assert a.observation()==b.observation(),('Correspondence',root,phase,[j for j,(x,y)in enumerate(zip(a.observation(),b.observation()))if x!=y]);coverage[0]|=a.visits;coverage[1]|=b.visits;records.append(dict(root=root,phase=phase,end=a.cut,predicates=len(choices),calls=[hex(sig[0])for sig in a.calls]))
    assert coverage[0]==coverage[1]==set(range(220)),[sorted(set(range(220))-v)for v in coverage];return records
def main():
    for name,value in FIXED_IDS.items():assert p.SYMBOLS[name]==value
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>220I',(p.O/'original-target.bin').read_bytes());records=check(original,raw);controls=[]
    for name,index,replacement in(('x-multiply',18,raw[18]^1),('alpha-width',120,raw[120]^(1<<26)),('countdown-byte',154,raw[154]^1),('countdown-step',155,raw[155]^1),('countdown-mask',156,raw[156]^1),('random-mask',161,raw[161]^1),('texture-sentinel',176,raw[176]^1),('failure-cursor-home',180,raw[180]^4),('list-pointer',201,raw[201]^4),('list-stride',206,raw[206]^4)):
        bad=list(raw);bad[index]=replacement
        try:check(original,tuple(bad))
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective control',name))
    result=dict(candidate=LABEL,terminal_segments=len(records),segments=records,common_identical_prefix_words=152,FP_operations_and_status_arbitrary_and_identically_ordered=True,inductive_list_loop_header=200,loop_back_edge_closed_without_iteration_bound=True,all_220_original_and_raw_words_reached=True,all_word32_inputs_and_arbitrary_public_aliases=True,arbitrary_ABI_public_and_own_home_effects=True,private_frame_bytes=40,incoming_argument_home_bytes=20,all_private_physical_slots_saved_registers_and_FP_lifetimes_equal=True,failure_original_cursor_and_prior_public_writes_qualified=True,equal_low_byte_store_proved_by_idempotent_mask=True,fixed_texture_ID_aliases=FIXED_IDS,raw_fault_GP_private_alias_or_hardware_FP_acceptance_claimed=False,effective_controls=controls,source_installed=False,matching_credit=0);(p.O/'closed-proof.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='segments'}),flush=True)
if __name__=='__main__':main()
