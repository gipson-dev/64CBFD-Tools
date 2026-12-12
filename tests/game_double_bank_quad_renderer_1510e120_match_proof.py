"""All-path ordinary-storage proof of the whole raw and retail renderer.

Fresh independent values for every ordered public read overapproximate aliasing.
Unescaped callee-private spills may differ. Incoming argument homes, saved GPRs,
FPRs, SP and entry RA are retained; helpers may replace public storage, volatile
registers and outgoing homes. This is not a private-stack alias/fault/MMIO/FCSR
claim, nor defined portable C for active records outside factory kinds0/1.
"""
from tools.experiments.game_double_bank_quad_renderer_1510e120_match import *
import io
from tools.experiments.game_tapered_triangle_renderer_151564f8_block import Renderer
from tools.experiments.game_timed_point_effect_15156b54_block import add,eq,s32,mask

MATRIX,RESOURCE,ALPHA=0x150A7D00,0x1510D0EC,0x1506196C

def mul(a,b):
    if isinstance(a,int)and isinstance(b,int):return (a*b)&0xFFFFFFFF
    if a==0 or b==0:return 0
    if a==1:return b
    if b==1:return a
    return ('MUL_U32',tuple(sorted((a,b),key=repr)))

class Quad(Renderer):
    def __init__(self,words,choices):
        super().__init__(words,choices)
        self.r[6]=('INDEX_WORD',);self.initial=self.r[:];self.initial_f=self.f[:];self.visits=set()
    def instruction(self,w):
        op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
        if op==0 and fn==25:
            a,b=self.r[rs],self.r[rt];self.lo=mul(a,b);self.hi=('MUL_HI_U32',tuple(sorted((a,b),key=repr)))
        elif op==0 and fn==18:self.r[rd]=self.lo
        else:super().instruction(w)
        self.r[0]=0
    def call(self,target):
        count={MATRIX:4,RESOURCE:4,ALPHA:2}[target]
        args=tuple(self.r[4+i]for i in range(count))
        saved=tuple(self.r[j]for j in(*range(16,24),28,29,30))
        assert self.r[28]==self.initial[28]and self.r[30]==self.initial[30]
        assert self.f[20:]==self.initial_f[20:]
        self.events.append(('CALL',target,args,saved,tuple(self.f[20:])))
        self.calls+=1;self.epoch+=1
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=('CLOBBER',self.calls,j)
        self.f[:20]=[('CLOBBER_F',self.calls,j)for j in range(20)]
        self.hi=self.lo=('CLOBBER_HILO',self.calls)
        self.r[2]=('RETURN',self.calls)
        for j in range(4):self.put(add(self.r[29],4*j),('HOME',self.calls,j),4,False)
    def outcome(self):
        assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30,31))
        assert self.f[20:]==self.initial_f[20:]
        # Entry+8 is the real third argument home, outside the callee frame.
        home=tuple(self.get(('S',8+i),1,False)for i in range(4))
        return tuple(self.path),tuple(self.events),self.r[2],home,tuple(self.f[20:])
    def run(self):
        steps=0
        while 0<=self.pc<len(self.words):
            steps+=1;assert steps<200
            i=self.pc;self.visits.add(i);w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op==3:
                self.r[31]=('LINK',i+2);self.visits.add(i+1);self.instruction(self.words[i+1]);self.call(0x10000000|((w&0x3FFFFFF)<<2));self.pc=i+2
            elif op==0 and w&63==8:
                target=self.r[rs];self.visits.add(i+1);self.instruction(self.words[i+1]);assert target==self.initial[31];return self.outcome()
            elif op in(4,5,20,21):
                a,b=self.r[rs],self.r[rt];pred=eq(a,b)
                if a==b:answer=True
                elif isinstance(a,int)and isinstance(b,int):answer=a==b
                else:answer=next(self.choices);self.path.append((pred,answer))
                taken=answer if op in(4,20)else not answer
                if taken or op<20:self.visits.add(i+1);self.instruction(self.words[i+1])
                self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
            else:self.instruction(w);self.pc=i+1
        raise AssertionError('No architectural return')

def compare(raw,truth):
    queue=[()];paths=set();visits=[set(),set()];maxevents=0
    while queue:
        choices=queue.pop();out=[];pending=[]
        for slot,words in enumerate((raw,truth)):
            model=Quad(words,choices)
            try:result=model.run();pending.append(False)
            except StopIteration:result=(tuple(model.path),tuple(model.events));pending.append(True)
            out.append(result);visits[slot]|=model.visits;maxevents=max(maxevents,len(model.events))
        assert pending[0]==pending[1],('Path-depth disagreement',choices)
        if out[0]!=out[1]:
            for label,left,right in zip(('branches','public_and_calls','return','incoming_home','saved_FPRs'),out[0],out[1]):
                if left!=right:
                    if isinstance(left,tuple)and isinstance(right,tuple):
                        at=next((i for i,(a,b)in enumerate(zip(left,right))if a!=b),min(len(left),len(right)))
                        raise AssertionError((choices,label,at,repr(left[at:at+1])[:1800],repr(right[at:at+1])[:1800]))
                    raise AssertionError((choices,label,repr(left)[:1800],repr(right)[:1800]))
            raise AssertionError(('Unclassified disagreement',choices))
        if pending[0]:queue.extend((choices+(False,),choices+(True,)))
        else:paths.add(repr(out[0][0]))
    return dict(paths=len(paths),raw_visited=sorted(visits[0]),retail_visited=sorted(visits[1]),max_observed_events=maxevents)

def reference():
    obj=O/'original-reference-v8.o';assert not obj.exists()
    source=O/'original-reference-v8.s';source.write_text((O/'original-target.s').read_text()+'\n.type '+FN+',@function\n.size '+FN+',.-'+FN+'\n')
    args=['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I',str(B/'conker/include'),'-o',str(obj),str(source)]
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/'original-reference-v8.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
    d,refs=payload(obj,FN);assert len(d)==616 and struct.pack('>154I',*bound_blob(d,refs,SYMBOLS))==(O/'original-target.bin').read_bytes()
    return d,refs

def main():
    dest=O/'proof-v8.json';assert not dest.exists()
    assert json.loads((O/'selection-v14.json').read_bytes())['passed']
    rb,rr=payload(O/'candidate-v13-owner.o',FN);ob,orr=reference();results=[]
    globals=('D_800BE9C0','D_800DD1B4','D_800DD1C6','D_80091770')
    for bias in(0,0x10010,0x7FF0,0x18010):
        syms=dict(SYMBOLS,**{n:(SYMBOLS[n]+bias)&0xFFFFFFFF for n in globals})
        results.append(compare(tuple(bound_blob(rb,rr,syms)),tuple(bound_blob(ob,orr,syms))))
    raw=tuple(bound_blob(rb,rr,SYMBOLS));retail=tuple(bound_blob(ob,orr,SYMBOLS))
    row=dict(passed=True,function=FN,whole_raw_vs_retail_all_path_proof=True,placements=results,source_installed=False,matching_credit=0,scope=__doc__)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
