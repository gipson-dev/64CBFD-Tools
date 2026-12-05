"""Loop-inductive constructor relation, independent of normalization output.

Quiet public reads commute only within one memory epoch. Every public write
and the distance helper invalidate the whole epoch, so aliases remain live.
Private point/step cells are bijected; the unpassed retail denominator spill
is not an ABI observation. This is normal execution, not raw fault-PC parity.
"""
from pathlib import Path
from collections import Counter,deque
import json,struct,sys
from tools.experiments import game_actor_trail_update_151b65d4_match as p
from tools.tests.game_actor_trail_update_151b65d4_normalize import LABEL
from tools.tests.game_record_hud_151ec3e8_terms import PriorMachine,Symbols,NeedChoice,U,S16
HELPER=p.SYMBOLS['func_15143E64']
class Machine(PriorMachine):
    def __init__(self,code,s,choices,phase=0,raw=False):
        super().__init__(code,s,choices,phase);self.raw=raw;self.frame=self.h-184;self.reads=Counter();self.exposed=False;self.loop=118 if raw else 121;self.inner=139 if raw else 142;self.after_inner=145 if raw else 148;self.pending_register=6 if raw else 10
        self.private={self.frame+j:s.node('PRIVATE-BYTE',j)for j in range(188)};self.r[4]=s.node('OWNER');self.initial_r=self.r[:]
    def canonical(self,a):
        if not self.raw or not isinstance(a,int):return a
        j=a-self.frame
        if 148<=j<160:return a-16
        if 132<=j<144:return a+16
        if 72<=j<80:return a+4 if j<76 else a-4
        if 80<=j<88:return a+4 if j<84 else a-4
        return a
    def is_private(self,a,n):return isinstance(a,int)and self.frame<=a and a+n<=self.h+4
    def byte(self,v,shift):return(v>>shift)&255 if isinstance(v,int)else self.s.node('BYTE',v,shift)
    def pack(self,values):
        if all(isinstance(v,int)for v in values):return int.from_bytes(bytes(values),'big')
        keys=[self.s.nodes.get(v)for v in values]
        if len(values)==4 and all(k and k[0]=='BYTE'for k in keys)and len({k[1]for k in keys})==1 and[k[2]for k in keys]==[24,16,8,0]:return keys[0][1]
        return values[0]if len(values)==1 else self.s.node('PACK',*values)
    def load(self,a,n=4):
        if self.is_private(a,n):return self.pack([self.private[self.canonical(a+j)]for j in range(n)])
        value=self.s.node('READ',self.memory,a,n);self.reads[self.memory,a,n]+=1;return value
    def store(self,a,v,n=4):
        if self.is_private(a,n):
            for j in range(n):self.private[self.canonical(a+j)]=self.byte(v,8*(n-1-j))
        else:
            v=v&((1<<(8*n))-1)if isinstance(v,int)else self.s.node('LOW',v,8*n)if n<4 else v
            self.trace.append(('WRITE',a,n,v));self.memory=self.s.node('WRITE',self.memory,a,n,v)
    def fp(self,fn,a,b=None):
        old=self.fcsr;value=self.s.node('FP-VALUE',fn,a,b,old);self.fcsr=self.s.node('FP-STATUS',fn,a,b,old);self.trace.append(('FP',fn,a,b,old,value,self.fcsr));return value
    def execute(self,i):
        self.visits.add(i);w=self.code[i];op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op in(32,37):
            v=self.load(self.s.add(self.r[rs],S16(w)),1 if op==32 else 2);self.r[rt]=U(((v^128)-128))if isinstance(v,int)and op==32 else self.s.node('SIGN8',v)if op==32 else v
        elif op==41:self.store(self.s.add(self.r[rs],S16(w)),self.r[rt],2)
        elif op==49:self.f[rt]=self.load(self.s.add(self.r[rs],S16(w)))
        elif op==53:
            a=self.s.add(self.r[rs],S16(w));self.f[rt+1]=self.load(a);self.f[rt]=self.load(self.s.add(a,4))
        elif op==61:
            a=self.s.add(self.r[rs],S16(w));self.store(a,self.f[rt+1]);self.store(self.s.add(a,4),self.f[rt])
        elif op==17 and rs==16:
            if fn==6:self.f[fd]=self.f[fs]
            elif fn==60:self.cc=self.fp(fn,self.f[fs],self.f[rt])
            elif fn in(0,1,2,3,7):self.f[fd]=self.fp(fn,self.f[fs],None if fn==7 else self.f[rt])
            else:raise AssertionError(('unsupported FP',i,hex(w)))
        elif op==0 and fn==25:
            a,b=self.r[rs],self.r[rt];self.lo=U(a*b)if isinstance(a,int)and isinstance(b,int)else self.s.node('MUL-U32',a,b);self.hi=self.s.node('MUL-HIGH',a,b)
        elif op==0 and fn==18:self.r[fs]=self.lo
        else:super().execute(i)
        self.r[0]=0
    def helper(self):
        assert self.r[4]==self.frame+160;packet=tuple(self.private[self.frame+160+j]for j in range(12));self.exposed=True
        sig=(HELPER,self.r[4],packet,self.memory,self.fcsr,self.cc);effect=self.s.node('CALL',*sig);self.trace.append(('CALL',sig));self.calls.append(sig);self.memory=self.s.node('CALL-MEMORY',effect)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',effect,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',effect,j)
        for j in range(4):self.store(self.r[29]+4*j,self.s.node('ABI-HOME',effect,j))
        for j in range(12):self.private[self.frame+160+j]=self.s.node('EXPOSED-DELTA',effect,j)
        self.fcsr=self.s.node('CALL-FCSR',effect);self.cc=self.s.node('CALL-CC',effect);self.hi=self.s.node('CALL-HI',effect);self.lo=self.s.node('CALL-LO',effect)
    def summarize_inner(self):
        # The separate inner-step audit proves one common transition and its
        # back edge. This deterministic closure covers one or more stores and
        # comparisons, including identical divergence when no exit is reached.
        sig=(self.memory,self.r[2],self.f[self.pending_register],self.f[12],self.f[14],self.fcsr,self.cc);effect=self.s.node('WRAP-CLOSURE',*sig);self.trace.append(('WRAP-CLOSURE',sig));self.memory=self.s.node('WRAP-MEMORY',effect);self.fcsr=self.s.node('WRAP-FCSR',effect);self.cc=False;self.f[2]=self.s.node('WRAP-FINAL-TEXTURE',effect);self.f[self.pending_register]=self.s.node('WRAP-LAST-SUBTRACTION',effect);self.i=self.after_inner
    def run_to(self,stops=(),summary=False):
        while self.i is not None:
            if self.steps and self.i in stops:return self.i
            if summary and self.i==self.inner:self.summarize_inner();continue
            self.steps+=1;assert self.steps<240;i=self.i;w=self.code[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
            if op in(4,5,20,21)or op==17 and rs==8:
                if op==17:
                    pred=self.cc if w>>16&1 else self.s.inverse(self.cc);likely=bool(w>>17&1)
                else:
                    pred=self.equal(self.r[rs],self.r[rt]);pred=self.s.inverse(pred)if op in(5,21)else pred;likely=op in(20,21)
                take=self.choose(pred)
                if take or not likely:self.execute(i+1)
                self.i=i+1+S16(w)if take else i+2
            elif op==3:
                t=((p.ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);assert t==HELPER;self.r[31]=p.ENTRY+4*i+8;self.execute(i+1);self.helper();self.i=i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(i+1);self.i=None
            else:self.execute(i);self.i=i+1
        return None
    def private_observation(self):return{a:v for a,v in self.private.items()if not self.frame+88<=a<self.frame+92}
    def interface(self):return self.memory,self.private_observation(),self.reads,self.trace,self.calls,self.fcsr,self.cc
    def live(self,inner=False):
        regs=tuple((j,self.canonical(self.r[j])if j==4 else self.r[j])for j in(4,5,6,7,8,9,10,29))
        fp=tuple(self.f[j]for j in(12,14,16,18,20,22,24,26,28,30))
        return regs,fp,(self.r[2],self.f[self.pending_register])if inner else(self.r[14],),self.private_observation()
    def returned(self):
        assert self.r[2]==1 and self.r[29]==self.h and all(self.r[j]==self.initial_r[j]for j in(*range(16,24),26,27,28,30,31))and self.f[20:]==self.initial_f[20:]
        return self.r[2],self.r[29],tuple(self.r[j]for j in(*range(16,24),26,27,28,30,31)),tuple(self.f[20:])
def generic(code,s,choices,phase,raw,inner=False):
    m=Machine(code,s,choices,phase,raw);m.r[29]=m.frame;m.r[31]=p.ENTRY+224
    m.store(m.frame+68,m.initial_r[31])
    for j in range(20,32,2):m.store(m.frame+16+4*(j-20),m.initial_f[j+1]);m.store(m.frame+20+4*(j-20),m.initial_f[j])
    for j in(5,6,9):m.r[j]=s.node('LIVE-GPR',j)
    m.r[4]=m.frame+(148 if raw else 132);m.r[7]=28;m.r[8]=155;m.r[10]=s.add(m.r[6],8);m.r[14]=s.node('SIGN8',s.node('LIVE-HEAD'))
    for j in(16,18,20,24,26,28,30):m.f[j]=s.node('LIVE-FP',j)
    m.f[12]=0x46800000;m.f[14]=0x47000000;m.f[22]=0x3f800000
    for at in(132,136,140,80,72):
        value=s.node('LIVE-PRIVATE',at)
        # Store in the common frame representation directly.
        for j in range(4):m.private[m.frame+at+j]=m.byte(value,24-8*j)
    if inner:m.r[2]=s.node('LIVE-RECORD');m.f[2]=s.node('LIVE-RECORD-TEXTURE');m.f[m.pending_register]=s.node('LIVE-PENDING-WRAP');m.i=m.inner
    else:m.i=m.loop
    return m
def check(original,raw):
    records=[];seen=[set(),set()]
    for mode in('prefix','inner','outer'):
        for phase in(0,8):
            pending=deque([{}]);s=Symbols()
            while pending:
                choices=pending.popleft();a,b=[Machine(w,s,choices,phase,side)if mode=='prefix'else generic(w,s,choices,phase,side,mode=='inner')for side,w in enumerate((original,raw))]
                try:
                    if mode=='prefix':ends=[m.run_to((m.loop,))for m in(a,b)]
                    elif mode=='inner':ends=[m.run_to((m.inner,m.after_inner))for m in(a,b)]
                    else:ends=[m.run_to((m.loop,),summary=True)for m in(a,b)]
                except NeedChoice as ex:
                    for value in(False,True):pending.append({**choices,ex.args[0]:value})
                    continue
                assert a.interface()==b.interface(),('interface',mode,phase,[j for j,(x,y)in enumerate(zip(a.interface(),b.interface()))if x!=y])
                if ends[0]is None or ends[1]is None:assert ends==[None,None]and a.returned()==b.returned()
                else:
                    category=lambda m,end:'outer'if end==m.loop else'inner'if end==m.inner else'after-inner'if end==m.after_inner else'end'
                    assert category(a,ends[0])==category(b,ends[1]);assert a.live(mode=='inner')==b.live(mode=='inner'),('live',mode,phase,[j for j,(x,y)in enumerate(zip(a.live(mode=='inner'),b.live(mode=='inner')))if x!=y])
                for j,m in enumerate((a,b)):seen[j]|=m.visits
                records.append(dict(mode=mode,phase=phase,branches=len(choices),ends=ends))
    # Duplicate compiler loads behind likely branches are byte-qualified by
    # the original object; reachable coverage is measured, never assumed.
    assert seen[0]==set(range(213))-{33} and seen[1]==set(range(210))-{33}
    return records,seen
def main():
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>213I',(p.O/'original-target.bin').read_bytes());records,seen=check(original,raw)
    controls=[]
    for name,word,change in(('speed-threshold',0x3c014170,0x100),('fraction-source',0xc4c80014,4),('fraction-multiplier',0x46045182,0x40000),('ring-stride',0x2407001c,4),('point-lifetime',0x3c014150,0x10),('texture-wrap',0x3c014700,0x100),('head-store',0xa0ad002e,3),('age-output',0xe4d20018,4)):
        bad=list(raw);i=bad.index(word);bad[i]^=change
        try:check(original,tuple(bad))
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective control',name))
    result=dict(terminal_segments=len(records),segments=records,original_words_reached=len(seen[0]),raw_words_reached=len(seen[1]),unreachable_duplicate_load_index=33,quiet_read_epoch_counters_preserved=True,all_public_stores_calls_and_FP_status_transitions_ordered=True,outer_loop_and_nested_wrap_back_edges_inductive=True,private_point_and_two_step_cells_bijected=True,unpassed_denominator_spill_excluded_from_ABI_observation=True,arbitrary_distance_helper_and_exposed_delta_effects=True,raw_physical_fault_or_hardware_FP_acceptance_claimed=False,effective_controls=controls,source_installed=False,matching_credit=0)
    (p.O/'closed-proof.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='segments'}),flush=True)
if __name__=='__main__':main()
