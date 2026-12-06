"""Inductive raw-C/original correspondence with opaque public helper effects.

Private cells are mapped by their live role; no private pointer is passed.
Loop cutpoints prove each arbitrary iteration, rather than bounded unrolling.
FP operations keep their complete ordered status terms. Physical stack images,
fault PCs, asynchronous observers and enabled hardware traps are not related.
"""
from pathlib import Path
from collections import deque
import json,struct,sys
from tools.experiments import game_activity_tile_origin_150df920_match as p
from tools.tests.game_record_hud_151ec3e8_terms import Symbols,PriorMachine,NeedChoice,U,S16,S32
ARITY={p.SYMBOLS[n]:a for n,a in (('func_151749A0',2),('func_15083E90',1),('func_150A2864',2),('func_150A3444',4),('func_150DF8C0',1))}
CUTS={18,68,91,99,118,124,129,158}
class Machine(PriorMachine):
    def __init__(self,code,s,choices,phase=0,raw=False):
        super().__init__(code,s,choices,phase);self.raw=raw;self.frame=self.h-(72 if raw else 112)
        self.r[4]=s.node('VIEW');self.initial_r=self.r[:];self.ordinal=0
        self.cells=tuple((*range(16),*range(20,60),*range(72,76)))
        self.private={j:s.node('PRIVATE-ENTRY-BYTE',j) for j in self.cells}
    def address(self,a,n):
        if not isinstance(a,int):return None
        off=a-self.frame
        if self.raw:
            if 60<=off<64:off-=4
            elif 64<=off<68:off+=8
        if all(off+j in self.private for j in range(n)):return off
        assert not self.frame<=a<self.h,('Unknown private cell',a-self.frame,n)
        return None
    def byte(self,v,j):return (v>>j)&255 if isinstance(v,int) else self.s.node('BYTE',v,j)
    def load(self,a,n=4):
        off=self.address(a,n)
        if off is not None:
            vals=[self.private[off+j] for j in range(n)]
            if all(isinstance(v,int) for v in vals):return int.from_bytes(bytes(vals),'big')
            keys=[self.s.nodes.get(v) for v in vals]
            if n==4 and all(k and k[0]=='BYTE' for k in keys) and len({k[1] for k in keys})==1 and [k[2] for k in keys]==[24,16,8,0]:return keys[0][1]
            return vals[0] if n==1 else self.s.node('PACK',*vals)
        value=self.s.node('READ',self.memory,a,n);self.trace.append(('READ',a,n,value));return value
    def store(self,a,v,n=4):
        off=self.address(a,n)
        if off is not None:
            for j in range(n):self.private[off+j]=self.byte(v,8*(n-1-j))
        else:
            v=self.mask(v,(1<<(8*n))-1);self.trace.append(('WRITE',a,n,v));self.memory=self.s.node('STORE',self.memory,a,n,v)
    def lt(self,a,b):
        key=self.s.nodes.get(a)
        if b==0 and key and (key[0]=='READ' and key[3]==1 or key[0]=='AND' and isinstance(key[2],int) and key[2]<=0x7fffffff):return False
        return super().lt(a,b)
    def execute(self,i):
        self.visits.add(i);w=self.code[i];op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==32:
            v=self.load(self.s.add(self.r[rs],S16(w)),1);self.r[rt]=U(((v&255)^128)-128) if isinstance(v,int) else self.s.node('SIGN8',v)
        elif op==49:self.f[rt]=self.load(self.s.add(self.r[rs],S16(w)))
        elif op==0 and fn in (2,3):
            v=self.r[rt];shift=w>>6&31
            self.r[rd]=U((v if fn==2 else S32(v))>>shift) if isinstance(v,int) else self.s.node('SRL32' if fn==2 else 'SRA32',v,shift)
        elif op==0 and fn==25:
            a,b=self.r[rs],self.r[rt];self.lo=U(a*b) if isinstance(a,int) and isinstance(b,int) else self.s.node('MUL-U32',a,b);self.hi=self.s.node('MUL-HI',a,b)
        elif op==0 and fn==18:self.r[rd]=self.lo
        elif op==17 and rs==0:self.r[rt]=self.f[rd]
        elif op==17 and rs==16 and fn in (0,13):
            a,b=self.f[rd],self.f[rt] if fn==0 else None;csr=self.fcsr
            self.f[fd]=self.s.node('FP-VALUE',fn,a,b,csr);self.fcsr=self.s.node('FP-STATUS',fn,a,b,csr)
            self.trace.append(('FP',fn,a,b,csr,self.f[fd],self.fcsr))
        else:super().execute(i)
        self.r[0]=0
    def helper(self,t):
        assert t in ARITY;args=tuple(self.r[4:4+ARITY[t]])
        sig=(self.ordinal,t,args,self.memory,self.fcsr,self.cc);self.ordinal+=1
        effect=self.s.node('CALL',*sig);self.trace.append(('CALL',effect));self.calls.append(sig)
        self.memory=self.s.node('CALL-MEMORY',effect)
        for j in (1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',effect,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',effect,j)
        for j in range(4):self.store(self.frame+4*j,self.s.node('ABI-HOME',effect,j))
        self.fcsr=self.s.node('CALL-FCSR',effect);self.cc=self.s.node('CALL-CC',effect)
        self.hi,self.lo=self.s.node('CALL-HI',effect),self.s.node('CALL-LO',effect)
    def run_to(self):
        while self.i is not None:
            if self.steps and self.i in CUTS:return self.i
            self.steps+=1;assert self.steps<180,'Uncut loop'
            i=self.i;self.visits.add(i);w=self.code[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op in (1,4,5,20,21):
                if op==1:
                    assert rt==1;pred=self.s.inverse(self.lt(self.r[rs],0));likely=False
                else:pred=self.equal(self.r[rs],self.r[rt]);pred=self.s.inverse(pred) if op in (5,21) else pred;likely=op in (20,21)
                take=self.choose(pred)
                if take or not likely:self.execute(i+1)
                self.i=i+1+S16(w) if take else i+2
            elif op==3:
                t=((p.ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*i+8;self.execute(i+1);self.helper(t);self.i=i+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(i+1);self.i=None
            else:self.execute(i);self.i=i+1
        return None
    def live(self):
        if self.i==18:return tuple(self.r[j] for j in (4,17,18,20))
        if self.i==68:return tuple(self.r[j] for j in (5,7,*range(17,24)))
        if self.i in (91,99,118,124,129):return tuple(self.r[j] for j in (2,5,7,*range(16,24)))
        assert self.i==158;return tuple(self.r[j] for j in (5,7,*range(17,24)))
    def interface(self):return self.memory,self.private,self.trace,self.calls,self.fcsr,self.cc
    def returned(self):
        assert self.r[29]==self.h and all(self.r[j]==self.initial_r[j] for j in (*range(16,24),26,27,28,30,31)) and self.f[20:]==self.initial_f[20:]
        return self.r[29],tuple(self.r[j] for j in (*range(16,24),26,27,28,30,31)),tuple(self.f[20:])

def generic(code,s,choices,phase,raw,mode):
    m=Machine(code,s,choices,phase,raw)
    for j in range(10):m.execute(j)
    m.memory=s.node('LOOP-MEMORY',mode);m.trace=[];m.steps=0;m.visits=set()
    m.r[5]=s.node('COMMANDS');m.r[7]=s.node('FADE');m.r[16]=s.node('CURSOR');m.r[20]=s.node('SLOT-OR-ITERATION')
    m.r[17],m.r[18],m.r[19],m.r[21],m.r[22],m.r[23]=U(-33),U(-3),U(-14),U(-1),0x02000000,p.SYMBOLS['D_800BE9E4']
    m.r[2]=s.node('ENABLED')
    if mode==18:
        m.r[4]=s.node('ACTOR-SELECTOR');m.r[17]=s.node('EFFECT-SLOT');m.r[18]=s.node('NEXT-SELECTOR')
    if mode not in (18,68):
        m.store(m.frame+(60 if raw else 56),m.r[7]);m.store(m.frame+(64 if raw else 72),m.r[5])
    m.i=mode;return m

def check(original,raw):
    records=[];coverage=[set(),set()]
    for mode in ('prefix',*sorted(CUTS)):
        for phase in (0,8):
            s=Symbols();pending=deque([{}])
            while pending:
                choices=pending.popleft()
                try:
                    machines=[Machine(w,s,choices,phase,bool(side)) if mode=='prefix' else generic(w,s,choices,phase,bool(side),mode) for side,w in enumerate((original,raw))]
                    ends=[m.run_to() for m in machines]
                except NeedChoice as e:
                    for value in (False,True):pending.append({**choices,e.args[0]:value})
                    continue
                a,b=machines
                if a.interface()!=b.interface() or ends[0]!=ends[1] or ends[0] is not None and a.live()!=b.live():
                    differences=[(j,str(x)[:600],str(y)[:600]) for j,(x,y) in enumerate(zip(a.interface(),b.interface())) if x!=y]
                    (p.O/'proof-first-failure.json').write_text(json.dumps(dict(mode=mode,phase=phase,ends=ends,choices=choices,differences=differences,live=[m.live() if m.i is not None else None for m in machines],nodes=s.nodes),indent=2)+'\n')
                    raise AssertionError((mode,ends,differences))
                if ends[0] is None:assert a.returned()==b.returned()
                for side,m in enumerate(machines):coverage[side]|=m.visits
                records.append(dict(mode=mode,phase=phase,end=ends[0],choices=len(choices)))
    return records,coverage

def main():
    row=json.loads((p.O/'selected-report.json').read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>172I',(p.O/'original-target.bin').read_bytes())
    records,coverage=check(original,raw)
    assert coverage[0]==coverage[1]==set(range(172))-{142,143},([i for i in range(172) if i not in coverage[0]],[i for i in range(172) if i not in coverage[1]])
    controls=[]
    for label,index,value in (('actor-Y',27,raw[27]^4),('actor-bias',25,raw[25]^1),('timer-limit',13,raw[13]^1),('fade-clamp',79,raw[79]^1),('frame-delta',80,raw[80]^4),('image-binding',111,raw[111]^4),('tile-origin-mask',138,raw[138]^1),('tile-fade-product',144,raw[144]^(1<<16)),('slot-count',158,raw[158]^1)):
        mutant=list(raw);assert mutant[index]!=value;mutant[index]=value
        try:check(original,tuple(mutant))
        except (AssertionError,KeyError) as e:
            assert 'Unsupported' not in str(e),('Unsupported control',label,e);controls.append(label)
        else:raise AssertionError(('Ineffective control',label,index))
    report=dict(terminal_segments=len(records),cutpoints=sorted(CUTS),stack_phases=2,loop_back_edges_inductive=True,arbitrary_ABI_public_helper_effects=True,ordered_public_reads_stores_and_full_FP_status=True,unpassed_saved_and_live_private_cells_bijected=True,raw_frame=72,retail_frame=112,reachable_original_words=170,reachable_raw_words=170,unreachable_signed_divide_correction_words=[142,143],negative_correction_unreachable_from_LBU=True,void_result_ignored=True,effective_controls=controls,physical_private_images_fault_PCs_or_hardware_traps_claimed=False,source_installed=False,matching_credit=0,segments=records)
    (p.O/'closed-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='segments'}),flush=True)
if __name__=='__main__':main()
