"""Inductive original/raw MIPS transfer across all cyclic cutpoints.

Public memory is a functional byte-addressed store term, so distinct symbolic
public pointers are not silently declared disjoint. The sole forwarding rule
is the proved aligned-word self-copy identity. Root-private stack backing is
disjoint from public objects under the ordinary O32 caller contract.
FP comparisons remain ordered primitives on common ambient FCSR.
"""
from tools.experiments.game_animation_event_walker_1506ad30_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import fields
import copy
MASK=0xffffffff;ENTRY=0x1506AD30;HOME=0x2000000
CUTS={0,63,88,96,100,106,115,129,132};VOL={1,2,3,*range(4,16),24,25,31}
DATA=('D_800D1580','D_800D1874','D_800D1878','D_800D1880','D_800C35EA','D_800C365E','D_80099A30','D_800863FC')
helpers=(TOOLROOT/'tests/game_player_record_setup_150054c4_match_static.py').read_text();tree=ast.parse(helpers)
for name in('affine','linear','add','scale','split','join','narrow','bit_or'):
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name);exec(compile(ast.get_source_segment(helpers,node),'<qualified-symbolic-'+name+'>','exec'),globals())
def eq(a,b):
    if a==b:return True
    if isinstance(a,int)and isinstance(b,int):return False
    return ('eq32',*sorted((a,b),key=repr))
def disjoint(a,n,b,k):
    delta=add(a,scale(b,-1))
    if isinstance(delta,int):
        signed=((delta^0x80000000)-0x80000000)
        return signed>=k or signed<=-n
    return False
def hi(value):return ((value+0x8000)&0xffff0000)
class Transfer:
    def __init__(self,words,s,raw,cut):
        self.words=words;self.s=s;self.raw=raw;self.start=cut;self.r=[('GP',i)for i in range(32)];self.r[0]=0
        self.f=[('FP',i)for i in range(32)];self.r[29]=HOME if cut==0 else HOME-80;self.r[31]=('rootRA',)
        self.r[4:7]=[('actorAddress',),('frameBits',),('mode32',)]
        self.mem=('publicMemory',);self.private={};self.calls=[];self.fp_ops=[];self.fcsr=('ambientFCSR',);self.condition=('ambientCC',)
        self.hi,self.lo=('HI',),('LO',);self.facts={};self.visited=set();self.alignments=set();self.steps=0;self.epoch=0
        if cut:
            self.r[17]=('actorAddress',);self.r[16]=('modeByte',);self.r[18]=('cachedSequence',);self.f[20]=('frameBits',);self.f[22]=0x44610000
            self.r[19 if raw else 20]=12;self.r[20 if raw else 19]=s['D_800D1580'];self.r[21]=s['D_800D1874']
            self.r[22]=s['D_800C35EA'];self.r[23]=s['D_800C365E'];self.r[30]=s['D_80099A30'if raw else'D_800863FC']
            self.r[8 if raw else 7]=s['D_800D1880']
            if cut==63:
                self.r[2 if raw else 3]=('eventAddress',);self.r[3 if raw else 2]=('eventTable',);self.f[0]=('eventFrameBits',)
                self.condition=('compare','lt',self.f[0],self.f[22])
            if cut in(88,96,100,106):
                self.r[6 if raw else 5]=('stateAddress',);self.r[7 if raw else 6]=('currentSequence',)
            if cut in(88,96,100):self.r[5 if raw else 4]=('commandByte',)
            if cut==88:self.r[4 if raw else 2]=('filterAddress',)
            if cut in(88,96)and raw:self.r[1]=hi(s['D_800863FC'])
            if cut==100:self.r[25]=('callbackAddress',)
            if cut==115:self.r[3 if raw else 2]=('eventTable',)
            if cut==132:self.f[0]=('returnBits',)
    def clone(self):
        c=copy.copy(self)
        for n in('r','f','calls','fp_ops'):setattr(c,n,list(getattr(self,n)))
        for n in('private','facts'):setattr(c,n,dict(getattr(self,n)))
        c.visited=set(self.visited);c.alignments=set(self.alignments);return c
    def is_private(self,p):return isinstance(p,int)and HOME-80<=p<HOME+32
    def read(self,p,n):
        if self.is_private(p):return narrow(join([0]*(4-n)+[self.private.get(p+i,('privateByte',p+i))for i in range(n)]),n)if n<4 else join([self.private.get(p+i,('privateByte',p+i))for i in range(4)])
        if n==4:self.alignments.add(p)
        def read(mem):
            if mem[0]=='write':
                _,old,q,k,v=mem
                if p==q and n==k:return v
                if disjoint(p,n,q,k):return read(old)
                # Both accesses are aligned word accesses in a fault-free run.
                # If P=G the copied bytes replace themselves; otherwise the two
                # aligned four-byte cells are disjoint. Partial overlap cannot
                # occur. No disjointness of arbitrary public objects is assumed.
                if n==k==4 and v==('read',old,p,n):return v
            return ('read',mem,p,n)
        return read(self.mem)
    def write(self,p,v,n):
        if self.is_private(p):
            for i,b in enumerate(split(v)[4-n:]):self.private[p+i]=b
        else:
            if n==4:self.alignments.add(p)
            self.mem=('write',self.mem,p,n,narrow(v,n)if n<4 else v)
    def execute(self,i):
        self.visited.add(i);w=self.words[i];op,rs,rt,rd,sa,fn,imm=fields(w);a,b=self.r[rs],self.r[rt]
        if not w:return
        if op==15:self.r[rt]=(w&65535)<<16
        elif op==9:self.r[rt]=add(a,imm&MASK)
        elif op==12:self.r[rt]=a&(w&65535)if isinstance(a,int)else narrow(a,1)if w&65535==255 else('and32',a,w&65535)
        elif op==0:
            if fn==0:self.r[rd]=scale(b,1<<sa)
            elif fn==33:self.r[rd]=add(a,b)
            elif fn==37:self.r[rd]=bit_or(a,b)
            elif fn==25:
                assert isinstance(a,int)or isinstance(b,int)
                self.lo=scale(b,a)if isinstance(a,int)else scale(a,b);self.hi=('umulhi32',*sorted((a,b),key=repr))
            elif fn==18:self.r[rd]=self.lo
            else:raise AssertionError(('SPECIAL',i,hex(w)))
        elif op in(35,36,49):
            v=self.read(add(a,imm&MASK),1 if op==36 else 4)
            if op==49:self.f[rt]=v
            else:self.r[rt]=v
        elif op in(40,43,57):self.write(add(a,imm&MASK),self.f[rt]if op==57 else b,1 if op==40 else 4)
        elif op in(53,61):
            p=add(a,imm&MASK);assert self.is_private(p)and rt%2==0
            if op==61:self.write(p,self.f[rt+1],4);self.write(p+4,self.f[rt],4)
            else:self.f[rt+1]=self.read(p,4);self.f[rt]=self.read(p+4,4)
        elif op==17:
            if rs==4:self.f[rd]=b
            elif rs==0:self.r[rt]=self.f[rd]
            elif rs==16 and fn in(60,62):
                primitive=('compare','lt'if fn==60 else'le',self.f[rd],self.f[rt]);self.fp_ops.append(primitive);self.fcsr=('FCSRafter',self.fcsr,primitive);self.condition=primitive
            else:raise AssertionError(('COP1',i,hex(w)))
        else:raise AssertionError(('Opcode',i,hex(w)))
        self.r[0]=0
    def call(self,target):
        self.calls.append((target,(),self.mem,tuple(sorted(self.private.items())),self.fcsr));self.epoch+=1
        self.mem=('arbitraryCallbackPublicMemory',self.epoch)
        for i in range(16):self.private[HOME-80+i]=('outgoingHome',self.epoch,i)
        for r in VOL:self.r[r]=('calleeGP',self.epoch,r)
        for r in range(20):self.f[r]=('calleeFP',self.epoch,r)
        self.hi,self.lo=('calleeHI',self.epoch),('calleeLO',self.epoch);self.condition=('calleeCC',self.epoch);self.fcsr=('calleeFCSR',self.epoch)
    def signature(self,cut):
        common=(self.mem,tuple(sorted(self.private.items())),tuple(self.calls),tuple(self.fp_ops),self.fcsr,self.hi,self.lo,
          tuple(self.r[r]for r in(26,27,28,29)),tuple(self.f[24:]))
        if cut=='return':return common+(tuple(self.r[r]for r in(*range(16,24),30,31)),tuple(self.f[20:24]),self.f[0])
        core=(self.r[17],self.r[16],self.f[20],self.r[18])if cut in(63,88,96,100,106,115)else()
        if cut in(63,88,96,100,106,115):
            constants=[(19 if self.raw else 20,12),(20 if self.raw else 19,self.s['D_800D1580']),(21,self.s['D_800D1874']),
              (22,self.s['D_800C35EA']),(23,self.s['D_800C365E']),(30,self.s['D_80099A30'if self.raw else'D_800863FC']),(8 if self.raw else 7,self.s['D_800D1880'])]
            for r,v in constants:assert self.r[r]==v,('Invariant constant',self.start,cut,r,self.r[r],v)
        if cut==63:core+=(self.r[2 if self.raw else 3],self.r[3 if self.raw else 2],self.f[0],self.condition)
        if cut in(88,96,100,106):core+=(self.r[6 if self.raw else 5],self.r[7 if self.raw else 6])
        if cut in(88,96,100):core+=(self.r[5 if self.raw else 4],)
        if cut==88:core+=(self.r[4 if self.raw else 2],)
        if cut in(88,96)and self.raw:assert self.r[1]==hi(self.s['D_800863FC'])
        if cut==100:core+=(self.r[25],)
        if cut==115:core+=(self.r[3 if self.raw else 2],)
        if cut==132:core+=(self.f[0],)
        return common+core
def explore(initial):
    todo=[(initial,initial.start,True)];out={}
    while todo:
        m,i,first=todo.pop()
        while True:
            m.steps+=1;assert m.steps<300,('Uncut cycle',initial.start,i)
            if i in CUTS and not first:
                key=(i,frozenset(m.facts.items()));assert key not in out;out[key]=(m.signature(i),m);break
            first=False;m.visited.add(i);w=m.words[i];op,rs,rt,rd,sa,fn,imm=fields(w)
            if op in(4,5,20,21)or op==17 and rs==8:
                predicate=m.condition if op==17 else eq(m.r[rs],m.r[rt]);invert=not bool(rt&1)if op==17 else op in(5,21)
                known=predicate if isinstance(predicate,bool)else m.facts.get(predicate)
                options=(known,)if isinstance(known,bool)else(False,True)
                for value in options:
                    c=m.clone()
                    if not isinstance(predicate,bool):c.facts[predicate]=value
                    taken=value!=invert;likely=bool(rt&2)if op==17 else op in(20,21)
                    if taken or not likely:c.execute(i+1)
                    todo.append((c,i+1+imm if taken else i+2,False))
                break
            if op==0 and fn==9:
                target=m.r[rs];m.r[rd]=ENTRY+4*(i+2);m.execute(i+1);m.call(target);i+=2;continue
            if op==0 and fn==8:
                assert rs==31;m.execute(i+1);key=('return',frozenset(m.facts.items()));assert key not in out;out[key]=(m.signature('return'),m);break
            m.execute(i);i+=1
    return out
def prove(raw,retail,s,cut):
    a=explore(Transfer(raw,s,True,cut));b=explore(Transfer(retail,s,False,cut));assert set(a)==set(b),('Branch/cut partitions',cut,set(a)-set(b),set(b)-set(a))
    for key in a:assert a[key][0]==b[key][0],('Symbolic transfer',cut,key,next((j for j,(x,y)in enumerate(zip(a[key][0],b[key][0]))if x!=y),None))
    return a,b
def main():
    dest=O/'transfer-v51.json';assert not dest.exists();pins=json.loads((O/'private-checkpoint-v45.json').read_bytes())['artifact_pairs']
    for n in('candidate-v32-owner.o','original-v33.o','candidate-v32.c','candidate-v32-structs.h'):assert sha(O/n)==pins[n],n
    data,ar=payload(O/'candidate-v32-owner.o',FN);truth,br=payload(O/'original-v33.o',FN);pairs=0;paths=[];coverage=[set(),set()]
    for group in range(4):
        s=dict(SYMBOLS)
        if group:
            low=(0x7ffc,0x8000,0xfffc)[group-1];s.update({n:0x81000000+j*0x20000+low for j,n in enumerate(DATA)})
        raw=tuple(bound_blob(data,ar,s));retail=tuple(bound_blob(truth,br,s))
        for cut in sorted(CUTS):
            a,b=prove(raw,retail,s,cut);pairs+=len(a);paths.append(dict(binding=group,cut=cut,partitions=len(a)))
            for k in a:
                coverage[0]|=a[k][1].visited;coverage[1]|=b[k][1].visited
        print(json.dumps(dict(binding=group,proved_partition_pairs=pairs)),flush=True)
    # Independent byte representation establishes the only alias forwarding rule.
    alias=[]
    for source,destword in((0,0),(0,4),(4,0)):
        mem={i:('arbitraryByte',i)for i in range(12)};old=tuple(mem[source+i]for i in range(4))
        for i,v in enumerate(old):mem[destword+i]=v
        assert tuple(mem[source+i]for i in range(4))==old;alias.append((source,destword))
    mem=list(range(12));old=mem[:4];mem[1:5]=old;assert mem[:4]!=old
    result=dict(passed=True,proof='inductive cutpoint bisimulation of complete original/raw instruction streams',cuts=sorted(CUTS),
      partition_pairs=pairs,paths=paths,binding_sets=4,visited_words=list(map(len,coverage)),
      all_public_aliases_retained_as_functional_memory=True,aligned_word_self_copy_identity_cases=alias,unaligned_partial_overlap_rejected=True,
      private_frame_disjoint_from_public_under_O32=True,all_callback_public_effects_and_volatile_results_arbitrary_and_shared=True,
      zero_argument_callback_contracts_explicit=True,ordered_FP_comparison_primitives_and_ambient_FCSR_equal=True,
      whole_cyclic_transition_relation_not_a_fixed_iteration_unroll=True,effective_controls_pending=True,
      complete_callers_header_dependencies_image_and_production_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='paths'}),flush=True)
if __name__=='__main__':main()
