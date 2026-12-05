"""Finite masked-FP source correspondence with an inductive loop cut.

The raw C body and original instructions share arbitrary ABI-compliant helper
effects on all public storage and the two exposed vector buffers. Unpassed
stack storage is private. This does not equate raw fault PCs, private stack
images, hardware traps or NaN payload selection. Normalized literal code is
qualified independently. No bounded iteration limit is used as a loop proof.
"""
from pathlib import Path
from collections import deque
import hashlib,json,struct,sys
from tools.experiments import game_linked_emitter_150faaec_match as p
R,O=p.R,p.O
U=lambda v:v&0xffffffff
S16=lambda v:((v&65535)^32768)-32768
POINT=0x1514470c;IRNG=0x150ada20;FRNG=0x150ada68;EMIT=0x150f4570
class NeedChoice(Exception):pass
class Symbols:
    def __init__(self):self.keys={};self.nodes={}
    def node(self,*key):
        if key not in self.keys:
            name='N'+str(len(self.keys));self.keys[key]=name;self.nodes[name]=key
        return self.keys[key]
    def parts(self,v):
        if isinstance(v,int):return {},U(v)
        key=self.nodes.get(v)
        return (dict(key[1]),key[2])if key and key[0]=='ADD'else({v:1},0)
    def add(self,a,b=0,factor=1):
        aa,ac=self.parts(a);bb,bc=self.parts(b)
        for atom,n in bb.items():aa[atom]=U(aa.get(atom,0)+factor*n)
        aa={k:v for k,v in aa.items()if v};c=U(ac+factor*bc)
        if not aa:return c
        if not c and len(aa)==1 and next(iter(aa.values()))==1:return next(iter(aa))
        return self.node('ADD',tuple(sorted(aa.items())),c)
    def equal(self,a,b):
        if a==b:return True
        if isinstance(a,int)and isinstance(b,int):return False
        aa,c=self.parts(self.add(a,b,-1))
        if not aa:return not c
        return self.node('EQ',*sorted((a,b),key=str))
    def inverse(self,v):
        if isinstance(v,bool):return not v
        key=self.nodes.get(v)
        return key[1]if key and key[0]=='NOT'else self.node('NOT',v)

class Machine:
    def __init__(self,code,syms,choices,phase=0):
        self.code=code;self.s=syms;self.choices=choices;self.i=0;self.steps=0;self.phase=phase;self.h=0x1000000+phase
        self.r=[syms.node('ENTRY-GPR',j)for j in range(32)];self.r[0]=0;self.r[29]=self.h;self.r[4]=syms.node('record');self.r[31]=syms.node('ROOT-RETURN')
        self.initial_r=self.r[:];self.f=[syms.node('ENTRY-FPR',j)for j in range(32)];self.initial_f=self.f[:]
        self.private={self.h+i:syms.node('PRIVATE-ENTRY',i)for i in range(-184,0,4)}
        self.memory=syms.node('PUBLIC-ENTRY');self.fcsr=syms.node('FCSR-ENTRY');self.cc=syms.node('CC-ENTRY');self.hi=syms.node('HI-ENTRY');self.lo=syms.node('LO-ENTRY')
        self.trace=[];self.fp_events=[];self.calls=[];self.visits=set();self.terminal=None
        self.cut=next(j+2 for j,w in enumerate(code)if w>>26==3 and self.target(j)==POINT)
    def target(self,i):return((0x150faaec+4*i+4)&0xf0000000)|((self.code[i]&0x3ffffff)<<2)
    def private_address(self,addr):return isinstance(addr,int)and self.h-184<=addr<self.h and not self.h-28<=addr<self.h-4
    def load(self,address,width=4):
        if self.private_address(address):assert width==4;return self.private[address]
        result=self.s.node('READ',self.memory,address,width);self.trace.append(('READ',address,width,result));return result
    def store(self,address,value,width=4):
        if self.private_address(address):assert width==4;self.private[address]=value
        else:
            self.trace.append(('WRITE',address,width,value));self.memory=self.s.node('WRITE',self.memory,address,width,value)
    def choose(self,pred):
        if isinstance(pred,bool):return pred
        key=self.s.nodes.get(pred)
        if key and key[0]=='NOT':return not self.choose(key[1])
        if pred not in self.choices:raise NeedChoice(pred)
        return self.choices[pred]
    def execute(self,i):
        self.visits.add(i);w=self.code[i];op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=S16(w)
        if not w:pass
        elif op==9:self.r[rt]=self.s.add(self.r[rs],imm)
        elif op==15:self.r[rt]=(w&65535)<<16
        elif op==12:
            v=self.r[rs];self.r[rt]=v&(w&65535)if isinstance(v,int)else self.s.node('AND',v,w&65535)
        elif op==0 and fn==0:self.r[rd]=self.s.add(0,self.r[rt],1<<(w>>6&31))
        elif op==0 and fn in(33,35):self.r[rd]=self.s.add(self.r[rs],self.r[rt],1 if fn==33 else-1)
        elif op==0 and fn==37:
            assert self.r[rs]==0 or self.r[rt]==0;self.r[rd]=self.r[rt]if self.r[rs]==0 else self.r[rs]
        elif op==0 and fn==27:
            a,b=self.r[rs],self.r[rt];self.lo=self.s.node('DIVU',a,b);self.hi=self.s.node('REMU',a,b)
        elif op==0 and fn==16:self.r[rd]=self.hi
        elif op in(35,36):self.r[rt]=self.load(self.s.add(self.r[rs],imm),4 if op==35 else 1)
        elif op==43:self.store(self.s.add(self.r[rs],imm),self.r[rt])
        elif op in(49,53):
            address=self.s.add(self.r[rs],imm);self.f[rt]=self.load(address)
            if op==53:self.f[rt+1]=self.load(self.s.add(address,4))
        elif op in(57,61):
            address=self.s.add(self.r[rs],imm);self.store(address,self.f[rt])
            if op==61:self.store(self.s.add(address,4),self.f[rt+1])
        elif op==17 and rs==4:self.f[rd]=self.r[rt]
        elif op==17 and rs==0:self.r[rt]=self.f[rd]
        elif op==17 and rs==16 and fn==6:self.f[fd]=self.f[rd]
        elif op==17 and rs==16 and fn in(0,1,2,3,60):
            args=(self.f[rd],self.f[rt]);args=tuple(sorted(args,key=str))if fn==2 else args
            self.fp_events.append(('FP',fn,args,self.fcsr));result=self.s.node('FP',fn,args,self.fcsr)
            if fn==60:self.cc=result
            else:self.f[fd]=result
            self.fcsr=self.s.node('FP-STATUS',self.fcsr,fn,args)
        else:raise AssertionError(('Unsupported',i,hex(w)))
        self.r[0]=0
    def helper(self,target):
        assert target in(IRNG,FRNG,POINT,EMIT)
        n={IRNG:0,FRNG:0,POINT:2,EMIT:10}[target]
        args=tuple(self.r[4:4+min(n,4)])+tuple(self.load(self.r[29]+4*j)for j in range(4,n))
        if target==POINT:assert args[1]in(self.h-16,self.h-28)
        if target==EMIT:assert args[:2]==(self.h-16,self.h-28)
        sig=(target,args,self.memory,self.fcsr,self.cc);call=self.s.node('CALL',*sig);self.calls.append(sig);self.trace.append(('CALL',call))
        self.memory=self.s.node('CALL-MEMORY',call)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',call,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',call,j)
        for off in range(0,max(16,4*n),4):self.private[self.r[29]+off]=self.s.node('ABI-HOME',call,off)
        self.fcsr=self.s.node('CALL-FCSR',call);self.cc=self.s.node('CALL-CC',call);self.hi=self.s.node('CALL-HI',call);self.lo=self.s.node('CALL-LO',call)
    def run(self):
        while self.i is not None:
            if self.i==self.cut and self.steps:self.terminal='cut';return self
            self.steps+=1;assert self.steps<256,'One iteration did not reach the cut or an exit'
            i=self.i;w=self.code[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
            if op in(4,5,20,21)or op==17 and rs==8:
                if op==17:predicate=self.cc if rt&1 else self.s.inverse(self.cc);likely=bool(rt&2)
                else:predicate=self.s.equal(self.r[rs],self.r[rt]);predicate=self.s.inverse(predicate)if op in(5,21)else predicate;likely=op in(20,21)
                take=self.choose(predicate)
                if take or not likely:self.execute(i+1)
                self.i=i+1+S16(w)if take else i+2
            elif op==3:
                self.r[31]=U(0x150faaec+4*i+8);self.execute(i+1);self.helper(self.target(i));self.i=i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(i+1);self.i=None;self.terminal='return'
            elif op==0 and w&63==13:self.terminal='zero-divisor-prefix';return self
            else:self.execute(i);self.i=i+1
        return self
    def generalize_head(self,is_raw):
        assert self.terminal=='cut';s=self.s
        self.memory=s.node('HEAD-MEMORY');self.fcsr=s.node('HEAD-FCSR');self.cc=s.node('HEAD-CC');self.hi=s.node('HEAD-HI');self.lo=s.node('HEAD-LO')
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=s.node('HEAD-VOLATILE-GPR',j)
        for j in range(20):self.f[j]=s.node('HEAD-VOLATILE-FPR',j)
        for j in(20,22):self.f[j]=s.node('HEAD-SAVED-FPR',j)
        self.r[17 if is_raw else 16]=s.node('HEAD-SELECTION')
        self.trace=[];self.fp_events=[];self.calls=[];self.visits=set();self.steps=0;self.terminal=None
    def invariant(self,is_raw):
        record=self.initial_r[4];roles=(self.r[16],self.r[21],self.r[19],self.r[20],self.r[22])if is_raw else(self.r[17],self.r[20],self.r[18],self.r[19],self.r[21])
        assert roles==(self.s.add(record,40),record,self.h-16,self.h-28,3),roles
        if is_raw:assert self.r[18]==0x80088b2c
        assert tuple(self.f[j]for j in(24,26,28,30))==(0x3f800000,0x3f800000,0x41c80000,0x41f00000)
    def restored(self):
        assert all(self.r[j]==self.initial_r[j]for j in(*range(16,24),26,27,28,29,30,31))
        assert self.f[20:]==self.initial_f[20:]
    def observation(self):return self.terminal,self.trace,self.calls,self.memory,self.fcsr,self.cc,self.fp_events

def check(original,raw):
    coverage=[set(),set()];paths=[];prefix_heads=[]
    for phase in(0,8):
        for stage in('prefix',):
            pending=deque([{}]);terminals=0;s=Symbols()
            while pending:
                choices=pending.popleft()
                try:
                    a=Machine(original,s,choices,phase)
                    b=Machine(raw,s,choices,phase)
                    a.run();b.run()
                except NeedChoice as e:
                    for v in(False,True):pending.append({**choices,e.args[0]:v})
                    continue
                if a.observation()!=b.observation():
                    for j,(aa,bb)in enumerate(zip(a.observation(),b.observation())):
                        if aa!=bb:raise AssertionError(('Different observation',stage,phase,j,str(aa)[:260],str(bb)[:260]))
                for j,m in enumerate((a,b)):
                    coverage[j]|=m.visits
                    if m.terminal=='return':m.restored()
                    if m.terminal=='cut':m.invariant(j==1)
                if stage=='prefix'and a.terminal=='cut':prefix_heads.append((phase,a,b))
                terminals+=1;paths.append(dict(stage=stage,phase=phase,terminal=a.terminal,predicates=len(choices)))
            assert terminals
            if stage=='prefix':break
    # Generalized heads retain only the proven preserved roles and original
    # saved entry registers. Every later reachable head satisfies these roles.
    for phase,prea,preb in prefix_heads:
        pending=deque([{}]);s=prea.s
        import copy
        while pending:
            choices=pending.popleft();a=copy.deepcopy(prea);b=copy.deepcopy(preb)
            a.s=b.s=s;a.choices=b.choices=choices
            a.generalize_head(False);b.generalize_head(True);a.invariant(False);b.invariant(True)
            try:a.run();b.run()
            except NeedChoice as e:
                for v in(False,True):pending.append({**choices,e.args[0]:v})
                continue
            if a.observation()!=b.observation():
                for j,(aa,bb)in enumerate(zip(a.observation(),b.observation())):
                    if aa!=bb:
                        detail={str(k):s.nodes[k]for k in set((aa,bb))if isinstance(k,str)}if isinstance(aa,(str,int))else None
                        raise AssertionError(('Different inductive observation',phase,j,str(aa)[:350],str(bb)[:350],detail))
            for j,m in enumerate((a,b)):
                coverage[j]|=m.visits
                if m.terminal=='return':m.restored()
                if m.terminal=='cut':m.invariant(j==1)
            if a.terminal=='cut':assert a.f[20:]==b.f[20:]
            paths.append(dict(stage='inductive-iteration',phase=phase,terminal=a.terminal,predicates=len(choices)))
    missing=[sorted(set(range(len(code)))-seen)for code,seen in zip((original,raw),coverage)]
    # Modulo-three traps are unreachable under the callee-save ABI invariant.
    assert all(all(code[i]==0x0007000d for i in miss)for code,miss in zip((original,raw),missing)),missing
    return paths,missing

def main():
    report=json.loads((p.O/'selected-report.json').read_bytes());blob,refs=p.payload(p.R/report['raw_object'],p.FN)
    raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>126I',(p.O/'original-target.bin').read_bytes());paths,missing=check(original,raw)
    controls=[]
    edits=[('wrong-lifetime',lambda w:w==0x25ae02ee,lambda w:w+1),('wrong-reciprocal',lambda w:w==0x4614c403,lambda w:(w&~(31<<11))|(28<<11)),('wrong-threshold',lambda w:w==0x3c013f80,lambda w:0x3c014000),('wrong-scale-field',lambda w:w==0x8e490008,lambda w:w-4),('missing-decrement-store',lambda w:w==0xe6100008,lambda w:0)]
    for name,test,edit in edits:
        bad=list(raw);indices=[j for j,w in enumerate(bad)if test(w)];assert indices,name
        for j in indices:bad[j]=edit(bad[j])
        try:check(original,tuple(bad))
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective control',name))
    # Same typed byte read moved before the integer RNG: helpers may change it.
    bad=list(raw);load=bad.index(0x924e0000);call=load-2;assert bad[call]>>26==3 and bad[call+1]==0
    # Execute the load in the RNG delay slot, leaving the old slot inert.
    bad[call+1]=bad[load];bad[load]=0
    try:check(original,tuple(bad))
    except AssertionError:controls.append('count-loaded-before-RNG-effect')
    else:raise AssertionError('Ineffective early count read control')
    row=dict(candidate=report['label'],source_sha256=report['source_sha256'],raw_owner_sha256=report['raw_owner_sha256'],paths=paths,unreachable_constant_modulo_trap_indices=missing,loop_induction=True,arbitrary_public_memory_aliases=True,arbitrary_ABI_compliant_helper_memory_and_status_effects=True,post_RNG_count_reload=True,exact_exposed_vector_addresses=True,preserved_GPR_and_FPR_and_entry_SP_restored=True,finite_commutative_masked_multiply_contract=True,raw_fault_PC_private_frame_hardware_trap_NaN_payload_identity_claimed=False,effective_negative_controls=controls,source_installed=False,matching_credit=0)
    (p.O/'closed-loop-proof.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
