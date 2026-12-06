"""Private relational loop-cut checker for the complete integer decoder.

Public memory may alias. Only provably disjoint byte intervals commute;
ordered stores and captured loop state must agree. Read/fault order and
volatile return GPR identity are explicitly outside this relation.
"""
from tools.experiments.game_visibility_bitplane_150a6760_match import *
from collections import deque
from copy import deepcopy
from tools.tests.game_record_mode_registry_1511f990_static import CFG
from tools.tests import game_record_mode_registry_1511f990_symbolic as core
Rejected=core.Rejected;require=core.require;U=core.U;S=core.S
ENTRY=0x150A6760
P=('symbol','plane');RA=('symbol','r31')

def bound(v):
    if isinstance(v,int):return U(v)
    if isinstance(v,tuple):
        if v[0]=='READ':return (1<<(8*v[2]))-1
        if v[0]=='and':return bound(v[1])&bound(v[2])
        if v[0]in('ZERO','slt','sltu'):return 1
    return 0xffffffff

def add(*values):
    terms={};constant=0
    def take(v,coefficient=1):
        nonlocal constant
        if isinstance(v,int):constant=U(constant+coefficient*v)
        elif isinstance(v,tuple)and v[0]=='SUM':
            constant=U(constant+coefficient*v[2])
            for term,c in v[1]:take(term,coefficient*c)
        else:terms[v]=U(terms.get(v,0)+coefficient)
    for v in values:take(v)
    terms={v:c for v,c in terms.items()if c}
    if not terms:return constant
    if len(terms)==1 and not constant:
        term,c=next(iter(terms.items()))
        if c==1:return term
    return('SUM',tuple(sorted(terms.items(),key=lambda t:repr(t[0]))),constant)

def scale(v,n):
    if n==0:return 0
    if isinstance(v,int):return U(v*n)
    if isinstance(v,tuple)and v[0]=='SUM':return add(*(scale(t,c*n)for t,c in v[1]),U(v[2]*n))
    return v if n==1 else('SUM',((v,U(n)),),0)

def b(op,a,c):
    if isinstance(a,int)and isinstance(c,int):return core.binary(op,a,c)
    if op=='add':return add(a,c)
    if op=='sub':return add(a,scale(c,0xffffffff))
    if op in('sll','srl','sra'):
        c=b('and',c,31)
        if c==0:return a
        if a==0:return 0
        if op=='sll'and isinstance(c,int):return scale(a,1<<c)
    if op=='sltu'and c==1:return('ZERO',a)
    if op in('and','or','xor'):
        if a==c:return 0 if op=='xor'else a
        if op=='and'and(a==0 or c==0):return 0
        if op in('or','xor')and a==0:return c
        if op in('or','xor')and c==0:return a
        if isinstance(a,int):a,c=c,a
        if op=='and'and isinstance(c,int):
            c=U(c)&bound(a)
            if not c:return 0
            if bound(a)&~c==0:return a
            if isinstance(a,tuple)and a[0]=='and'and isinstance(a[2],int):return b('and',a[1],a[2]&c)
        if repr(a)>repr(c):a,c=c,a
    return(op,a,c)

def sx(bits,v):return U(((v&((1<<bits)-1))^(1<<(bits-1)))-(1<<(bits-1)))if isinstance(v,int)else('SX',bits,v)
def invert(p):return not p if isinstance(p,bool)else p[1]if p[0]=='NOT'else('NOT',p)
def eq(a,c):
    if a==c:return True
    if isinstance(a,int)and isinstance(c,int):return False
    if isinstance(a,int):a,c=c,a
    if isinstance(c,int)and isinstance(a,tuple)and a[0]=='ZERO'and c in(0,1):return eq(a[1],0)if c else invert(eq(a[1],0))
    if repr(a)>repr(c):a,c=c,a
    return('EQ',a,c)
def lt(a,c):return S(a)<S(c)if isinstance(a,int)and isinstance(c,int)else False if a==c else('LT',a,c)

def canonical(v,choices):
    if not isinstance(v,(tuple,list)):return v
    for p,truth in choices.items():
        if p[0]=='EQ':
            a,c=p[1:]
            if isinstance(a,int):a,c=c,a
            if v==a and isinstance(c,int):
                if truth:return c
                if bound(v)<=1 and c in(0,1):return 1-c
    if isinstance(v,list):return[canonical(t,choices)for t in v]
    if v and v[0]=='SUM':return add(*(scale(canonical(t,choices),c)for t,c in v[1]),v[2])
    if len(v)==3 and v[0]in('add','sub','and','or','xor','sll','srl','sra','slt','sltu'):return b(v[0],canonical(v[1],choices),canonical(v[2],choices))
    if len(v)==3 and v[0]=='SX':return sx(v[1],canonical(v[2],choices))
    if len(v)==2 and v[0]=='ZERO':
        a=canonical(v[1],choices);return int(a==0)if isinstance(a,int)else('ZERO',a)
    if len(v)==2 and v[0]=='NOT32':
        a=canonical(v[1],choices);return U(~a)if isinstance(a,int)else('NOT32',a)
    return tuple(canonical(t,choices)for t in v)

def affine_delta(a,c):
    def parts(v):return(v[1],v[2])if isinstance(v,tuple)and v[0]=='SUM'else(((v,1),),0)
    at,ac=parts(a);ct,cc=parts(c)
    return S(U(ac-cc))if at==ct else None

class Memory:
    def __init__(self):self.public_writes=[];self.trace=[]
    def load(self,address,size):
        relevant=[]
        for p,n,value in reversed(self.public_writes):
            delta=affine_delta(address,p)
            if delta is not None and(delta>=n or delta+size<=0):continue
            if address==p and size==n and not relevant:return value
            relevant.append((p,n,value))
        value=('READ',tuple(reversed(relevant)),size,address)
        self.trace.append(('R',address,size,value));return value
    def store(self,address,value,size):
        value=b('and',value,(1<<(size*8))-1)
        self.public_writes.append((address,size,value));self.trace.append(('W',address,size,value))

def resolve_hi(v,name):
    atom=('HI',name);hits=0
    def replace(value):
        nonlocal hits
        if value==atom:hits+=1;return('global',name)
        if isinstance(value,tuple)and value[0]=='SUM':return add(*(scale(replace(t),c)for t,c in value[1]),value[2])
        return value
    out=replace(v);require(hits==1,('Unpaired HI/LO',name,v));return out

class State(core.State):
    def __init__(self):
        super().__init__();self.r[4]=P;self.memory=Memory();self.initial_r=self.r[:];self.initial_f=self.f[:]
    def step(self,w,site,refs):
        op,rs,rt,rd,sa,fn=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63
        imm=((w&65535)^32768)-32768;bindings=refs.get(4*site,[])
        def address():
            if bindings:
                require(len(bindings)==1 and bindings[0][0]=='R_MIPS_LO16',('Address binding',site,bindings))
                return resolve_hi(self.r[rs],bindings[0][1])
            return add(self.r[rs],U(imm))
        if op==0:
            a,c=self.r[rs],self.r[rt]
            if fn in(0,2,3):self.write(rd,b({0:'sll',2:'srl',3:'sra'}[fn],c,sa))
            elif fn in(4,6,7):self.write(rd,b({4:'sll',6:'srl',7:'sra'}[fn],c,a))
            elif fn in(33,35,36,37,38,42,43):self.write(rd,b({33:'add',35:'sub',36:'and',37:'or',38:'xor',42:'slt',43:'sltu'}[fn],a,c))
            elif fn==39:
                v=b('or',a,c);self.write(rd,U(~v)if isinstance(v,int)else('NOT32',v))
            else:raise Rejected(('Unsupported SPECIAL',site,hex(w)))
        elif op in(9,10,11,12,13,14):
            self.write(rt,address()if op==9 and bindings else b({9:'add',10:'slt',11:'sltu',12:'and',13:'or',14:'xor'}[op],self.r[rs],U(imm)if op in(9,10,11)else w&65535))
        elif op==15:
            require(len(bindings)==1 and bindings[0][0]=='R_MIPS_HI16',('HI binding',site,bindings));self.write(rt,('HI',bindings[0][1]))
        elif op in(32,33,35,36,37):
            n={32:1,33:2,35:4,36:1,37:2}[op];v=self.memory.load(address(),n);self.write(rt,sx(n*8,v)if op in(32,33)else v)
        elif op in(40,41,43):self.memory.store(address(),self.r[rt],{40:1,41:2,43:4}[op])
        else:raise Rejected(('Unsupported non-control',site,hex(w)))
        self.r[0]=0

class NeedChoice(Exception):pass
def choose(p,choices):
    if isinstance(p,bool):return p
    if p[0]=='NOT':return not choose(p[1],choices)
    if p not in choices:raise NeedChoice(p)
    return choices[p]
def predicate(s,w,choices):
    op,rs,rt=w>>26,(w>>21)&31,(w>>16)&31;a,c=canonical(s.r[rs],choices),canonical(s.r[rt],choices)
    if op in(4,5,20,21):v=eq(a,c);return invert(v)if op in(5,21)else v
    if op==1:return invert(lt(a,0))if rt&1 else lt(a,0)
    if op in(6,22):return invert(lt(0,a))
    if op in(7,23):return lt(0,a)
    raise Rejected(('Unknown branch',hex(w)))

def run(program,state,start,choices,stops,ignore_initial=False):
    words,refs=program;s=deepcopy(state);pc=start;seen=set();steps=0
    while True:
        if pc is None:return 'return',s,seen
        if pc in stops and(not ignore_initial or steps):return pc,s,seen
        require(0<=pc<len(words),('Unowned PC',pc));steps+=1;require(steps<150,('Uncut loop',pc))
        w=words[pc];op,rs,rt,fn=w>>26,(w>>21)&31,(w>>16)&31,w&63;seen.add(pc)
        if op in(1,4,5,6,7,20,21,22,23):
            take=choose(predicate(s,w,choices),choices);likely=op in(20,21,22,23)or op==1 and rt in(2,3)
            if take or not likely:s.step(words[pc+1],pc+1,refs);seen.add(pc+1)
            pc=pc+1+(((w&65535)^32768)-32768)if take else pc+2
        elif op==2:
            target=((ENTRY+pc*4+4)&0xf0000000)|((w&0x3ffffff)<<2)
            require(ENTRY<=target<ENTRY+len(words)*4,('External jump',target));s.step(words[pc+1],pc+1,refs);seen.add(pc+1);pc=(target-ENTRY)//4
        elif op==0 and fn==8:
            require(rs==31 and s.r[31]==RA,'Return lifetime changed');s.step(words[pc+1],pc+1,refs);seen.add(pc+1);pc=None
        else:s.step(w,pc,refs);pc+=1

ROLES={'plane':(4,3),'mask':(6,5),'stream':(8,2),'output':(9,6),'bit':(11,7),'current':(12,11),'remaining':(13,10),'tree':(15,12),'symbol':(10,8),'cursor':(14,4),'flags':(2,14)}
def relation(a,c,phase,choices,bit=None,live=None):
    for s in(a,c):
        require(all(s.r[r]==s.initial_r[r]for r in(*range(16,24),*range(26,32))),'Saved register changed')
        require(s.f==s.initial_f and s.hi==core.sym('hi')and s.lo==core.sym('lo')and s.csr==core.sym('csr'),'Non-integer state changed')
    require(canonical(a.memory.public_writes,choices)==canonical(c.memory.public_writes,choices),('Public stores differ',phase,choices,a.memory.public_writes,c.memory.public_writes))
    if phase=='return':return
    names=set(ROLES)-{'cursor','flags'}
    if phase=='decode':names.add('cursor');names.discard('symbol')
    if phase=='emit':names.add('flags')
    if phase=='main'and bit==0:names.discard('symbol')
    mapped=[set(),set()]
    for name in names:
        x,y=ROLES[name];av=canonical(a.r[x],choices);cv=canonical(c.r[y],choices)
        if name=='plane':av=b('and',av,31)
        require(av==cv,('Live role differs',phase,name,repr(av)[:1200],repr(cv)[:1200],choices))
        mapped[0].add(x);mapped[1].add(y)
    require(a.r[25]==7,('Original loop limit changed',phase,a.r[25]));mapped[0].add(25)
    if phase=='main'and bit==0:
        # The first branch must choose decoding, which overwrites this role.
        mapped[0].add(10);mapped[1].add(8)
    for j in(0,1):
        mapped[j]|={31}
        if live:require(set(live[j])<=mapped[j],('Unmapped live GPR',phase,j,set(live[j])-mapped[j]))

def paired(programs,states,starts,stops,phases,live,bit=None,ignore_initial=False):
    todo=deque([{}]);out=[];coverage=[set(),set()]
    while todo:
        choices=todo.popleft();require(len(todo)+len(out)<512,'Unclosed branch partitions')
        try:results=[run(programs[j],states[j],starts[j],choices,stops[j],ignore_initial)for j in(0,1)]
        except NeedChoice as ex:
            todo.extend({**choices,ex.args[0]:v}for v in(False,True));continue
        destinations=[phases[j].get(result[0],result[0])for j,result in enumerate(results)]
        require(destinations[0]==destinations[1],('Different phase destination',destinations,choices))
        phase=destinations[0];pair=[x[1]for x in results]
        relation(*pair,phase,choices,bit,live.get(phase))
        if phase!='return':
            for j,state in enumerate(pair):
                require(canonical(state.r[ROLES['bit'][j]],choices)==bit,('Bit template is not closed',phase,j,bit))
                if starts[0]!=0:
                    # These tied expressions cannot be replaced by arbitrary
                    # equal values when instantiating the next loop template.
                    for role in('plane','mask','tree'):
                        reg=ROLES[role][j]
                        require(canonical(state.r[reg],choices)==canonical(states[j].r[reg],choices),('Captured invariant changed',phase,j,role))
        for j in(0,1):coverage[j]|=results[j][2]
        out.append((phase,pair,choices))
    return out,coverage

def programs():
    originals=O/'original-qualified-v24-embedded.o';raw=O/'candidate-v2-defined-widths-owner.o'
    symbols={n:int(n.rsplit('_',1)[1],16)for p in(originals,raw)for rows in payload(p,FN)[1].values()for _,n in rows}
    return[(tuple(bound_blob(*payload(p,FN),symbols)),payload(p,FN)[1])for p in(originals,raw)]

def generic(phase,bit):
    states=[State(),State()];values={name:core.sym('captured-'+name)for name in ROLES}
    values.update(plane=P,mask=('NOT32',b('sll',1,P)),bit=bit)
    for j,s in enumerate(states):
        s.r[25]=7 if j==0 else s.r[25]
        for name,(x,y)in ROLES.items():s.r[(x,y)[j]]=b('and',P,31)if name=='plane'and j else values[name]
        if phase=='emit':
            output=s.r[ROLES['output'][j]];s.r[ROLES['flags'][j]]=sx(16,s.memory.load(output,2))
    return states

def certify(ps=None):
    ps=programs()if ps is None else ps
    require([len(p[0])for p in ps]==[62,65],'Whole body length changed')
    live={name:[]for name in('main','decode','emit')}
    for j,(words,refs)in enumerate(ps):
        cfg=CFG(words,ENTRY);require(not cfg.calls,'Unexpected external call')
        liveness,_=cfg.liveness({})
        for phase,pc in(('main',26),('decode',28),('emit',(44,46)[j])):live[phase].append(sorted(liveness[('i',pc)]))
    records=[];coverage=[set(),set()]
    def keep(label,result):
        out,seen=result
        for j in(0,1):coverage[j]|=seen[j]
        records.append(dict(phase=label,partitions=len(out),destinations={name:sum(x[0]==name for x in out)for name in sorted({x[0]for x in out})}))
        return out
    keep('prefix',paired(ps,[State(),State()],[0,0],[{26},{26}],[{26:'main'},{26:'main'}],live,bit=0))
    for bit in range(8):
        keep('main-'+str(bit),paired(ps,generic('main',bit),[26,26],[{28,44},{28,46}],[{28:'decode',44:'emit'},{28:'decode',46:'emit'}],live,bit))
        out=keep('decode-'+str(bit),paired(ps,generic('decode',bit),[28,28],[{28,44},{28,46}],[{28:'decode',44:'emit'},{28:'decode',46:'emit'}],live,bit,True))
        for phase,states,choices in out:
            if phase=='decode':
                require(not states[0].memory.public_writes and not states[1].memory.public_writes,'Tree iteration changed memory')
        next_bit=(bit+1)&7
        out=keep('emit-'+str(bit),paired(ps,generic('emit',bit),[44,46],[{26},{26}],[{26:'main'},{26:'main'}],live,next_bit))
        for phase,states,choices in out:
            require(len(states[0].memory.public_writes)==len(states[1].memory.public_writes)==1,'Emission must write exactly one halfword')
            for j,s in enumerate(states):require(s.r[ROLES['bit'][j]]==next_bit,'Eight-bit induction is not closed')
    require(coverage[0]==set(range(62))and coverage[1]==set(range(65)),('Incomplete instruction coverage',[sorted(set(range(len(ps[j][0])))-coverage[j])for j in(0,1)]))
    return dict(passed=True,partitions=sum(r['partitions']for r in records),phases=records,live_GPRs=live,original_words_covered=len(coverage[0]),raw_words_covered=len(coverage[1]),all_bit_counter_states=8,all_32bit_remaining_values_symbolic=True,public_aliases_retained=True,ordered_public_stores_equal=True,saved_integer_and_FP_HILO_CSR_state_preserved=True,raw_access_order_identity_claimed=False,raw_volatile_return_GPR_identity_claimed=False,source_installed=False,matching_credit=0)

def main_replay():
    result=certify();(O/'closed-phase-proof-v6.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('phases','live_GPRs')}),flush=True)

if __name__=='__main__':main_replay()
