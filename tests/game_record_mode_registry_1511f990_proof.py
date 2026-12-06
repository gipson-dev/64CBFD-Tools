"""Loop-cut relational proof, with generic public-memory versions and explicit induction.

No fault/access-trace or volatile-return-register identity claim. The lookup
strength reduction uses its explicit monotone, read-only loop invariant.
Other phases keep all public aliases and compare ordered stores and FP state.
"""
from tools.experiments.game_record_mode_registry_1511f990_match import *
from collections import deque
from tools.tests import game_record_mode_registry_1511f990_symbolic as core
from tools.tests.game_record_mode_registry_1511f990_static import CFG,rw
Rejected=core.Rejected;require=core.require
base_binary=core.binary
COUNT=core.addr('global:D_800DBFC0');TABLE=core.addr('global:D_800DBFC8')
REC=core.addr('record');FRAME=core.addr('frame');RA=core.sym('r31')
def bound(v):
    if isinstance(v,int):return core.U(v)
    if isinstance(v,tuple):
        if v[0]=='READ':return (1<<(8*v[2]))-1
        if v[0]=='and':return bound(v[1])&bound(v[2])
        if v[0]=='or':return bound(v[1])|bound(v[2])
        if v[0]in('slt','sltu'):return 1
    return 0xffffffff
def binary(op,a,b):
    if op in('sub','slt','sltu')and a==b:return 0
    if op=='sub'and b==0:return a
    if op=='and':
        if isinstance(a,int):a,b=b,a
        if isinstance(b,int):
            b=core.U(b)&bound(a)
            if bound(a)&~b==0:return a
            if bound(a)&b==0:return 0
            if isinstance(a,tuple)and a[0]=='or':return binary('or',binary('and',a[1],b),binary('and',a[2],b))
            if isinstance(a,tuple)and a[0]=='and':
                if isinstance(a[1],int):return binary('and',a[2],a[1]&b)
                if isinstance(a[2],int):return binary('and',a[1],a[2]&b)
    return base_binary(op,a,b)
core.binary=binary
def different(a,n,b,k):
    if isinstance(a,tuple)and isinstance(b,tuple)and a[0]==b[0]=='address':
        if a[1]==b[1]and isinstance(a[2],int)and isinstance(b[2],int):return a[2]+n<=b[2]or b[2]+k<=a[2]
        if a[1]=='frame'or b[1]=='frame':return True
    return False
def frame_address(v):
    return isinstance(v,tuple)and(v[:2]==('address','frame')or any(frame_address(x)for x in v))
class Memory(core.Memory):
    def __init__(self,low=None):super().__init__();self.low=low
    def load(self,a,n):
        if isinstance(a,tuple)and a[:2]==('address','frame'):
            require(0<=a[2]and a[2]+n<=16,('Argument home out of range',a,n));require(self.initialized(a[2],n),('Uninitialized home',a,n));return super().load(a,n)
        relevant=[]
        for b,k,v in reversed(self.public_writes):
            if different(a,n,b,k):continue
            if a==b and n==k and not relevant:self.trace.append(('R',a,n,v));return v
            relevant.append((b,k,v))
        v=('READ',tuple(reversed(relevant)),n,a)
        if not relevant and self.low is not None and n==1 and a==core.at(REC,0x73):v=binary('or',binary('and',v,0xf8),self.low)
        self.trace.append(('R',a,n,v));return v
    def store(self,a,v,n):
        v=binary('and',v,(1<<(8*n))-1)
        if isinstance(a,tuple)and a[:2]==('address','frame'):require(0<=a[2]and a[2]+n<=16,('Home outside ABI area',a,n))
        else:require(not frame_address(v),('Argument-home address escaped',a,v))
        return super().store(a,v,n)
class State(core.State):
    def __init__(self,low=None):
        super().__init__();self.r[4]=REC;self.r[29]=FRAME;self.memory=Memory(low);self.initial_r=self.r[:];self.initial_f=self.f[:]
class NeedChoice(Exception):pass
def invert(p):return not p if isinstance(p,bool)else p[1]if isinstance(p,tuple)and p[0]=='NOT'else('NOT',p)
def equal(a,b):
    if a==b:return True
    if isinstance(a,int)and isinstance(b,int):return False
    if isinstance(a,int):a,b=b,a
    if isinstance(b,int)and isinstance(a,tuple)and a[0]in('slt','sltu')and b in(0,1):return('LT',a[0],a[1],a[2])if b else invert(('LT',a[0],a[1],a[2]))
    if repr(a)>repr(b):a,b=b,a
    return('EQ',a,b)
def lt(a,b):
    if a==b:return False
    if isinstance(a,int)and isinstance(b,int):return core.S(a)<core.S(b)
    return('LT','slt',a,b)
def predicate(s,w):
    op,rs,rt=w>>26,(w>>21)&31,(w>>16)&31;a,b=s.r[rs],s.r[rt]
    if op in(4,5,20,21):v=equal(a,b);return invert(v)if op in(5,21)else v
    if op in(6,22):return invert(lt(0,a))
    if op in(7,23):return lt(0,a)
    if op==1:return invert(lt(a,0))if rt&1 else lt(a,0)
    raise Rejected(('Unknown branch',hex(w)))
def choose(p,choices):
    if isinstance(p,bool):return p
    if p[0]=='NOT':return not choose(p[1],choices)
    if p not in choices:raise NeedChoice(p)
    return choices[p]
def run(program,state,pc,choices,stops,ignore_initial=False,lookup_lemma=None):
    words,refs=program;s=state.copy();seen=set();steps=0
    while True:
        if pc is None:return 'return',s,seen
        if pc in stops and(not ignore_initial or steps):return pc,s,seen
        steps+=1;require(steps<250,('Uncut loop or excessive phase',pc));require(0<=pc<len(words),('Out of body',pc));w=words[pc];op,rs,rt,fn=w>>26,(w>>21)&31,(w>>16)&31,w&63;seen.add(pc)
        if op in(1,4,5,6,7,20,21,22,23):
            p=predicate(s,w)
            if lookup_lemma is not None and pc==21:
                nxt,c=lookup_lemma
                expected=lt(nxt,c)if op==5 and rs==1 else invert(equal(nxt,c))
                require(p==expected,('Lookup backguard not qualified',pc,p,expected))
                p=lt(nxt,c)
            take=choose(p,choices);likely=op in(20,21,22,23)or op==1 and rt in(2,3)
            if take or not likely:s.step(words[pc+1],pc+1,refs);seen.add(pc+1)
            pc=pc+1+(((w&65535)^32768)-32768)if take else pc+2
        elif op==0 and fn==8:
            require(rs==31 and s.r[31]==RA,'Return-address changed');s.step(words[pc+1],pc+1,refs);seen.add(pc+1);pc=None
        else:s.step(w,pc,refs);pc+=1
def observations(s):
    require(all(s.r[k]==s.initial_r[k]for k in(*range(16,24),26,27,28,29,30,31)),'Saved GPR lifetime changed')
    return(s.memory.frame,s.memory.public_writes,s.f,s.csr,s.fp_trace,s.hi,s.lo)
def relation(a,b,phase,live):
    require(observations(a)==observations(b),('Different observable state',phase,repr(observations(a))[:1800],repr(observations(b))[:1800]))
    if phase=='return':return
    if phase=='lookup':
        pairs=[(2,2),(2,3),(3,10),(3,11),(4,4),(5,5),(6,6),(7,9),(9,12),(10,8),(29,29),(31,31)]
        extras={11:COUNT};raw_extra={}
    elif phase=='after':
        pairs=[(2,2),(2,3),(3,10),(3,11),(4,4),(6,6),(7,9),(9,12),(10,8),(29,29),(31,31)]
        extras={11:COUNT};raw_extra={}
    elif phase=='peer':
        pairs=[(2,3),(3,10),(4,4),(5,5),(6,6),(9,12),(10,8),(31,31)];extras={13:TABLE};raw_extra={}
        require(a.r[10]==a.memory.load(COUNT,4)and b.r[8]==b.memory.load(COUNT,4),'Count does not equal the current public-memory version')
    elif phase=='tail':pairs=[(2,3),(4,4),(31,31)];extras={};raw_extra={}
    else:raise Rejected(('Unknown phase',phase))
    for x,y in pairs:require(a.r[x]==b.r[y],('Role relation failed',phase,x,y,repr(a.r[x])[:700],repr(b.r[y])[:700]))
    for x,v in extras.items():require(a.r[x]==v,('Constant original role',phase,x,a.r[x],v))
    for x,v in raw_extra.items():require(b.r[x]==v,('Constant raw role',phase,x))
    require(set(live[0])<=set(x for x,_ in pairs)|set(extras),('Unmapped original live register',phase,set(live[0])-set(x for x,_ in pairs)-set(extras)))
    require(set(live[1])<=set(y for _,y in pairs)|set(raw_extra),('Unmapped raw live register',phase,set(live[1])-set(y for _,y in pairs)-set(raw_extra)))
def pairs_run(programs,states,starts,stops,phases,live,ignore_initial=False,lookup_lemma=None):
    pending=deque([{}]);out=[];visited=[set(),set()]
    while pending:
        choices=pending.popleft();require(len(pending)+len(out)<4096,'Unclosed phase partition')
        try:res=[run(programs[j],states[j],starts[j],choices,stops[j],ignore_initial,lookup_lemma)for j in(0,1)]
        except NeedChoice as ex:
            pending.extend({**choices,ex.args[0]:v}for v in(False,True));continue
        dst=[phases[j].get(x[0],x[0])for j,x in enumerate(res)];require(dst[0]==dst[1],('Different phase destinations',dst,choices))
        name=dst[0];relation(res[0][1],res[1][1],name,live.get(name,([],[])))
        for j in(0,1):visited[j]|=res[j][2]
        out.append((name,[x[1]for x in res],choices))
    return out,visited
def original():return O/'original-qualified-v58.o'
def programs():
    row=json.loads((O/'candidate-v55-cached-count-compound-flags-report.json').read_bytes());out=[]
    for p in(original(),R/row['raw_object']):
        b,r=payload(p,FN);out.append((tuple(bound_blob(b,r,SYMBOLS)),r))
    return out
def certify(programs):
    require(all(len(x[0])==162 for x in programs),'Complete body length differs')
    live={name:[]for name in('lookup','after','peer','tail')}
    for j,(words,refs)in enumerate(programs):
        cfg=CFG(words,ENTRY);require(not cfg.calls,'Unexpected call');lv,_=cfg.liveness({})
        heads=(16,119)if j==0 else(17,117)
        backward=[(i,i+1+(((w&65535)^32768)-32768))for i,w in enumerate(words)if w>>26 in(1,4,5,6,7,20,21,22,23)and ((w&65535)^32768)-32768<0]
        require(backward==[(21,heads[0]),(153,heads[1])],'Loop geometry changed')
        for name,pc in(('lookup',heads[0]),('after',23),('peer',heads[1]),('tail',155)):live[name].append(sorted(lv[('i',pc)]))
    # Integer lemma: from 0 <= I < C <= INT_MAX, I+1 cannot wrap, and
    # I+1 <= C; therefore I+1 != C iff I+1 < C. The read-only body
    # increments exactly once; the following checks pin the actual words.
    a,b=programs[0][0],programs[1][0]
    require(a[19]==0x25290001 and a[20]==0x012a082a and a[21]==0x1420fffa and a[22]==0x24a50008,'Original lookup invariant changed')
    require(b[20]==0x258c0001 and b[21]==0x1588fffb and b[22]==0x24a50008,'Raw lookup invariant changed')
    require(not any(w>>26 in(40,41,43,57)or w>>26==17 for words,head in((a,16),(b,17))for w in words[head:23]),'Lookup has a memory or FP write')
    records=[];coverage=[set(),set()]
    def collect(kind,out,seen):
        for j in(0,1):coverage[j]|=seen[j]
        records.append(dict(phase=kind,partitions=len(out),destinations={n:sum(x[0]==n for x in out)for n in sorted(set(x[0]for x in out))}))
    for low in range(8):
        prefix,seen=pairs_run(programs,[State(low),State(low)],[0,0],[{16,23},{17,23}],[{16:'lookup',23:'after'},{17:'lookup',23:'after'}],live)
        collect('prefix-'+str(low),prefix,seen)
        positive=next(x[1]for x in prefix if x[0]=='lookup')
        # Arbitrary lookup iteration, with preserved captured values and
        # unrelated live registers excluded by complete CFG liveness.
        s=[v.copy()for v in positive];I=core.sym('lookup-index');C=s[0].r[10];P=core.sym('lookup-cursor')
        for j,r in enumerate((9,12)):s[j].r[r]=I;s[j].r[5]=P
        body,seen=pairs_run(programs,s,[16,17],[{16,23},{17,23}],[{16:'lookup',23:'after'},{17:'lookup',23:'after'}],live,True,(binary('add',I,1),C))
        collect('lookup-step-'+str(low),body,seen)
        for name,st,choices in body:
            require(not st[0].memory.public_writes and not st[0].fp_trace,'Lookup induction changed memory/FP')
            if name=='lookup':
                require(st[0].r[9]==binary('add',I,1)and st[0].r[5]==binary('add',P,8),'Lookup backedge does not preserve monotone index/stride')
                for j in(0,1):
                    for r in live['lookup'][j]:
                        expected=core.substitute(core.substitute(s[j].r[r],I,binary('add',I,1)),P,binary('add',P,8))
                        require(st[j].r[r]==expected,('Lookup invariant not closed',j,r,st[j].r[r],expected))
        # The lookup can exit with any common index. This overapproximation
        # includes found, exhausted, and initially nonpositive-count paths.
        main_states=[v.copy()for v in positive]
        for j,r in enumerate((9,12)):main_states[j].r[r]=core.sym('matched-or-exhausted-index')
        for name,st,choices in prefix+body:
            if name!='after':continue
            # Every real prefix and lookup exit is an instance of this
            # universal after-lookup template; no count-sign case is lost.
            for j,indexreg in enumerate((9,12)):
                for r in live['after'][j]:
                    expected=core.substitute(main_states[j].r[r],core.sym('matched-or-exhausted-index'),st[j].r[indexreg])
                    require(st[j].r[r]==expected,('After-lookup template does not cover exit',j,r))
                require(observations(st[j])==observations(main_states[j]),'After-lookup memory/FP template differs')
        main,seen=pairs_run(programs,main_states,[23,23],[{119},{117}],[{119:'peer'},{117:'peer'}],live)
        collect('main-'+str(low),main,seen)
    # Generic arbitrary loop-head memory, captured key independent from that
    # memory, and count reloaded from its current version. Prior iterations
    # may alias records, table entries and the counter; no disjoint-public
    # object assumption appears in Memory.load.
    for mode in(1,2):
        for shared in(0,4):
            st=[State(),State()]
            for j,s in enumerate(st):
                s.memory.store(core.at(FRAME,4),core.sym('action'),4)
                for r,v in{4:REC,5:core.sym('peer-index'),6:core.sym('captured-category'),31:RA}.items():s.r[r]=v
                for r,v in({2:mode,3:shared,9:core.sym('matched-index'),10:s.memory.load(COUNT,4),13:TABLE}if j==0 else{3:mode,10:shared,12:core.sym('matched-index'),8:s.memory.load(COUNT,4)}).items():s.r[r]=v
            relation(st[0],st[1],'peer',live['peer'])
            peer,seen=pairs_run(programs,st,[119,117],[{119,155},{117,155}],[{119:'peer',155:'tail'},{117:'peer',155:'tail'}],live,True)
            collect('peer-step-'+str(mode)+'-'+str(shared),peer,seen)
            for name,s,choices in peer:
                require(s[0].r[5]==binary('add',core.sym('peer-index'),1),'Peer loop does not advance exactly once')
                if name=='peer':
                    for j,regs in enumerate(((2,3,4,6,9,13,31),(3,4,6,10,12,31))):
                        require(all(s[j].r[r]==st[j].r[r]for r in regs),'Captured peer-loop role changed')
                        require(s[j].memory.frame==st[j].memory.frame and s[j].f==st[j].f and s[j].fp_trace==st[j].fp_trace and s[j].csr==st[j].csr and(s[j].hi,s[j].lo)==(st[j].hi,st[j].lo),'Peer invariant home/FP state changed')
            tail,seen=pairs_run(programs,st,[155,155],[set(),set()],[{},{}],live)
            collect('tail-'+str(mode)+'-'+str(shared),tail,seen)
    require(coverage==[set(range(162)),set(range(162))],('Incomplete word coverage',[sorted(set(range(162))-v)for v in coverage]))
    return dict(function=FN,raw_words=162,retail_words=162,frame=0,phase_partitions=records,total_partitions=sum(x['partitions']for x in records),original_covered_words=sorted(coverage[0]),raw_covered_words=sorted(coverage[1]),lookup_monotonic_strength_reduction_induction=True,peer_loop_arbitrary_current_public_memory_induction=True,all_live_phase_GPRs_accounted_for=True,all_public_aliases_retained_in_versioned_reads=True,public_store_values_and_order_equal=True,all_FPR_HILO_and_FP_environments_equal=True,all_argument_home_reads_initialized_and_equal=True,saved_GPRs_SP_RA_preserved=True,raw_memory_fault_and_volatile_return_identity_claimed=False,source_installed=False,matching_credit=0)
def main():
    row=certify(programs());(O/'closed-phase-proof-v61.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k not in('phase_partitions','original_covered_words','raw_covered_words')}),flush=True)
if __name__=='__main__':main()
