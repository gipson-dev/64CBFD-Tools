"""All-path ordinary stable-storage proof of the signed-vertex plane solver.

The input objects may overlap one another or either output. Reads are stable
and all occur before output writes, so their multiset can be compared without
assuming disjoint public objects. Inputs/outputs exclude the callee-private
frame and incoming parameter homes; actual caller outputs lie outside them.
Each float operation keeps its single-precision expression tree. Only the two
operands of finite multiplication/equality commute. No reassociation, fault,
MMIO, concurrent observer, FCSR or enabled-FP-trap equivalence is asserted.
"""
from tools.experiments.game_plane_slope_solver_1510e388_match import *
from tools.experiments.game_timed_point_effect_15156b54_block import Symbolic,add,s32,mask,eq
from collections import Counter
import io

class Plane(Symbolic):
    def __init__(self,words,choices):
        super().__init__(words,choices)
        self.r[4:8]=[('INDIRECT',),('PACKED',),('FIRST',),('SECOND',)];self.initial=self.r[:];self.initial_f=self.f[:]
        self.constraints={};self.reads=[];self.writes=[];self.visits=set()
    def get(self,p,n,record=True):
        if isinstance(p,tuple)and p[0]=='S':return super().get(p,n,False)
        assert not self.writes,('Unexpected input read after output write',p,n)
        value=('RAM',p,n);self.reads.append((p,n,value));return value
    def put(self,p,v,n,record=True):
        if isinstance(p,tuple)and p[0]=='S':return super().put(p,v,n,False)
        self.writes.append((p,n,mask(v,8*n)))
    def instruction(self,w):
        op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;a,b=self.r[rs],self.r[rt];imm=((w&65535)^32768)-32768
        if op==10:assert isinstance(a,int);self.r[rt]=int(s32(a)<imm)
        elif op==37:self.r[rt]=mask(self.get(add(a,imm),2),16)
        elif op==0 and fn==25:
            assert isinstance(a,int)and isinstance(b,int);product=a*b;self.lo=product&0xFFFFFFFF;self.hi=(product>>32)&0xFFFFFFFF
        elif op==0 and fn==18:self.r[rd]=self.lo
        elif op in(53,61):
            at=add(a,imm)
            if op==61:self.put(at,self.f[rt+1],4,False);self.put(add(at,4),self.f[rt],4,False)
            else:self.f[rt+1]=self.get(at,4,False);self.f[rt]=self.get(add(at,4),4,False)
        elif op==0 and fn==35:self.r[rd]=(a-b)&0xFFFFFFFF if isinstance(a,int)and isinstance(b,int)else 0 if a==b else('SUB32',a,b)
        elif op==17 and rs==20 and fn==32:
            v=self.f[rd];self.f[sh]=0 if v==0 else('CVT_S_W',v)
        elif op==17 and rs==16:
            x,y=self.f[rd],self.f[rt]
            if fn==6:self.f[sh]=x
            elif fn in(1,2,3):self.f[sh]=('FP32',fn,*sorted((x,y),key=repr))if fn==2 else('FP32',fn,x,y)
            elif fn==50:self.condition=('EQ_S',tuple(sorted((x,y),key=repr)))
            else:raise AssertionError(('Unexpected float opcode',hex(w)))
        elif op==57:self.put(add(a,imm),self.f[rt],4)
        else:super().instruction(w)
        self.r[0]=0
    def resolve(self,pred):
        a,b=pred[1]
        if a==b:return True
        if isinstance(a,int)and isinstance(b,int):return a==b
        key=repr(pred)
        if key not in self.constraints:self.constraints[key]=next(self.choices)
        answer=self.constraints[key];self.path.append((pred,answer));return answer
    def outcome(self):
        assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30,31)),('Saved GP lifetime changed',self.r,self.initial)
        assert self.f[20:]==self.initial_f[20:],('Saved FP lifetime changed',self.f[20:],self.initial_f[20:])
        home=tuple(self.get(('S',i),1,False)for i in range(16))
        return tuple(self.path),tuple(sorted(self.reads,key=repr)),tuple(self.writes),self.r[2],home
    def run(self):
        steps=0
        while 0<=self.pc<len(self.words):
            steps+=1;assert steps<1500
            i=self.pc;w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(i)
            if op==0 and w&63==8:
                target=self.r[rs];self.visits.add(i+1);self.instruction(self.words[i+1]);assert target==self.initial[31];return self.outcome()
            if op in(4,5,20,21)or op==17 and rs==8:
                pred=self.condition if op==17 else eq(self.r[rs],self.r[rt]);answer=self.resolve(pred);taken=answer if op in(4,20)or op==17 and rt&1 else not answer
                likely=op in(20,21)or op==17 and bool(rt&2)
                if taken or not likely:self.visits.add(i+1);self.instruction(self.words[i+1])
                self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
            else:self.instruction(w);self.pc=i+1
        raise AssertionError('No architectural return')

def compare(raw,truth):
    pending=[()];paths=set();visited=[set(),set()];largest=0
    while pending:
        choices=pending.pop();out=[];waiting=[]
        for slot,words in enumerate((raw,truth)):
            m=Plane(words,choices)
            try:row=m.run();waiting.append(False)
            except StopIteration:row=tuple(m.path);waiting.append(True)
            out.append(row);visited[slot]|=m.visits;largest=max(largest,len(m.reads))
        assert waiting[0]==waiting[1],('Branch-depth mismatch',choices)
        if out[0]!=out[1]:
            for label,a,b in zip(('predicates','stable_reads','ordered_writes','return','incoming_homes'),out[0],out[1]):
                if a!=b:raise AssertionError((label,choices,repr(a)[:2500],repr(b)[:2500]))
            raise AssertionError(('Partial path mismatch',choices))
        if waiting[0]:pending.extend((choices+(False,),choices+(True,)))
        else:paths.add(repr(out[0][0]))
    return dict(paths=len(paths),raw_visited=sorted(visited[0]),retail_visited=sorted(visited[1]),largest_public_read_count=largest)

def reference():
    p=O/'original-reference-v10.s';obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text((O/'original-target.s').read_text()+'\n.type '+FN+',@function\n.size '+FN+',.-'+FN+'\n')
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I',str(B/'conker/include'),'-o',str(obj),str(p)],cwd=C,capture_output=True,text=True);(O/'original-reference-v10.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
    data,refs=payload(obj,FN);assert len(data)==684 and not refs and data==(O/'original-target.bin').read_bytes();return data,refs
def main():
    dest=O/'proof-v10.json';assert not dest.exists()and json.loads((O/'selection-v9.json').read_bytes())['passed']
    raw,refs=payload(O/'candidate-v9-owner.o',FN);truth,trefs=reference();assert not refs and not trefs
    a=struct.unpack('>171I',raw);b=struct.unpack('>171I',truth);positive=compare(a,b)
    row=dict(passed=True,function=FN,whole_raw_vs_retail_all_path_proof=True,source_SHA256=sha(O/'candidate-v9.c'),raw_SHA256=sha(O/'candidate-v9-owner.o'),original_SHA256=hashlib.sha256(truth).hexdigest(),**positive,body_words=171,frame=40,stable_read_multiset_and_ordered_output_writes_equal=True,all_reads_precede_public_output_writes=True,no_public_object_nonaliasing_assumption=True,private_frame_and_parameter_home_aliases_excluded=True,finite_multiplication_and_equality_operands_commute_only=True,no_FP_reassociation=True,source_installed=False,matching_credit=0,scope=__doc__)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
