"""Compositional symbolic bisimulation of all integer blocks and typed provider calls.

Public memory is uninterpreted and shared by the two runs. Helpers may replace
all public RAM arbitrarily. The private O32 frame is disjoint; its spill slots
are related by role. Pure nonvolatile reads and expired private bytes are not
observations. No raw precise-fault, concurrent RAM or hardware claim is made.
"""
from tools.experiments.game_shared_resource_expiration_15084a18_match import *
import copy
VOL=(1,2,3,*range(4,16),24,25)
PAIR,SERVICE,FREE=0x150843AC,0x1510D720,0x10004074
OLDSP=0x20000000;FRAME=OLDSP-120
SAVED={16:0x18,17:0x1c,18:0x20,19:0x24,20:0x28,21:0x2c,22:0x30,23:0x34,30:0x38,31:0x3c}
CUTS={'entry':(0,0),'timer_head':(16,16),'eligibility':(25,25),'actor_read':(49,52),'actor_head':(50,53),'slot_init':(53,56),
 'pair_start':(58,61),'pair_iteration':(59,62),'pair_test':(65,68),'slot_ID':(67,70),'slot_increment':(76,79),'actor_increment':(83,85),
 'entry_setup':(87,89),'entry_iteration':(93,94),'entry_compare':(102,103),'free_prepare':(105,106),'timer_decrement':(113,114),'timer_increment':(117,118),'epilogue':(122,123)}
MAP={'identity':(23,23),'limit':(18,19),'resource_slot':(17,17),'record':(20,21),'owner':(22,22),'slot':(16,18),'cursor':(19,20),
 'offset':(3,16),'pair_pointer':(2,2),'count_address':(30,30),'active':(15,24),'slot_count':(11,13),'entry_index':(21,16),'entry_pointer':(16,22),'entry_count':(2,2),'timer_value':(3,3),'timer_cursor':(9,11),'end_address':(12,14),'scaled_identity':(2,2)}
ACTORS={'actor_read','actor_head','slot_init','pair_start','pair_iteration','pair_test','slot_ID','slot_increment','actor_increment'}
POST=ACTORS|{'entry_setup','entry_iteration','entry_compare','free_prepare'}
def add(*values):
    constant=0;terms={}
    for v in values:
        if isinstance(v,int):constant+=v
        elif v and v[0]=='linear':
            constant+=v[1]
            for a,c in v[2]:terms[a]=terms.get(a,0)+c
        else:terms[v]=terms.get(v,0)+1
    constant&=0xffffffff;terms={a:c&0xffffffff for a,c in terms.items() if c&0xffffffff}
    if not terms:return constant
    if constant==0 and len(terms)==1 and next(iter(terms.values()))==1:return next(iter(terms))
    return('linear',constant,tuple(sorted(terms.items(),key=lambda q:repr(q[0]))))
def scale(v,n):
    if isinstance(v,int):return(v*n)&0xffffffff
    if v[0]=='linear':return add((v[1]*n)&0xffffffff,*[scale(a,c*n) for a,c in v[2]])
    n&=0xffffffff
    return 0 if n==0 else v if n==1 else('linear',0,((v,n),))
def neg(p):return not p if isinstance(p,bool) else p[1] if p[0]=='not' else('not',p)
def eq(a,b):
    if a==b:return True
    if isinstance(a,int) and isinstance(b,int):return False
    return('eq',*sorted((a,b),key=repr))
def sign(v):return((v&0xffffffff)^0x80000000)-0x80000000
def less(a,b,unsigned=False):
    if isinstance(a,int) and isinstance(b,int):return a<b if unsigned else sign(a)<sign(b)
    return('ult' if unsigned else 'slt',a,b)
def slezero(a):return sign(a)<=0 if isinstance(a,int) else('sle-zero',a)
def byte(v,shift):return(v>>shift)&255 if isinstance(v,int) else('part-byte',v,shift)
def pack(values):
    if all(isinstance(v,int) for v in values):
        out=0
        for v in values:out=(out<<8)|v
        return out
    if len(values)==4 and all(isinstance(v,tuple) and v[0]=='part-byte' for v in values):
        if len({v[1] for v in values})==1 and tuple(v[2] for v in values)==(24,16,8,0):return values[0][1]
    return('pack',tuple(values))
class State:
    def __init__(self,side,cut,syms,k=0):
        self.side=side;self.syms=syms;self.r=[('dead-GP',side,n) for n in range(32)];self.r[0]=0;self.r[28]=('entry-GP',28);self.r[29]=FRAME
        self.mem=('public-memory',);self.stack={};self.calls=[];self.protected=[];self.returned=None
        if cut=='entry':
            self.r=[('entry-GP',n) for n in range(32)];self.r[0]=0;self.r[29]=OLDSP;return
        for r,off in SAVED.items():self.store(FRAME+off,('entry-GP',r),4)
        I=('identity',);R=add(syms['D_800CC2D0'],scale(('actor-index',),812));N=('slot-index',);P=('entry-pointer',);J=('entry-index',)
        self.set('identity',I);self.set('limit',8);self.store(FRAME+0x5c,add(syms['D_800D2040'],I),4)
        if cut in POST:
            self.set('resource_slot',add(syms['D_800D19A0'],scale(I,4)));self.set('count_address',add(syms['D_800C5628'],scale(I,2)))
            self.store(FRAME+(0x44 if side==0 else 0x40),add(syms['D_800D1F80'],I),4)
            self.store(FRAME+(0x4c if side==0 else 0x48),add(syms['D_800C5338'],scale(I,4)),4)
            if side:self.store(FRAME+0x4c,syms['D_800D121C'],4)
        if cut=='eligibility':self.set('scaled_identity',scale(I,4));self.set('timer_value',('cached-timer-byte',))
        if cut in ACTORS:
            self.set('record',syms['D_800CC2D0'] if cut=='actor_read' else R)
            if cut=='actor_head':self.set('active',self.load(R,4))
            if cut in {'slot_init','pair_start','pair_iteration','pair_test','slot_ID','slot_increment'}:self.set('owner',R)
            if cut in {'pair_start','pair_iteration','pair_test','slot_ID','slot_increment'}:
                self.set('slot',N);self.set('cursor',add(R,scale(N,8)))
            if cut=='pair_start':self.set('offset',0)
            if cut in('pair_iteration','pair_test'):
                self.set('offset',k);self.set('pair_pointer',add(R,scale(N,8),k if cut=='pair_iteration' else k-4))
            if cut=='slot_increment':self.set('slot_count',self.load(add(R,0x2c9),1))
            if cut=='actor_increment':self.set('end_address',syms['D_800D121C'])
        if cut in('entry_iteration','entry_compare'):
            self.set('entry_index',J);self.set('entry_pointer',P);self.set('entry_count',self.load(self.get('count_address'),2))
        if cut=='timer_decrement':self.set('timer_value',('cached-timer-byte',))
        if cut=='timer_increment':self.set('timer_cursor',add(syms['D_800D2040'],I))
    def clone(self):
        other=copy.copy(self);other.r=self.r[:];other.stack=dict(self.stack);other.calls=self.calls[:];other.protected=self.protected[:];return other
    def get(self,name):return self.r[MAP[name][self.side]]
    def set(self,name,value):self.r[MAP[name][self.side]]=value
    def is_stack(self,p):return isinstance(p,int) and OLDSP-2048<=p<OLDSP+2048
    def load(self,p,n):
        if self.is_stack(p):return pack([self.stack.get(p+j,('uninitialized-private-byte',self.side,p+j)) for j in range(n)]) if n!=1 else self.stack.get(p,('uninitialized-private-byte',self.side,p))
        return('load',n,self.mem,p)
    def store(self,p,v,n):
        if self.is_stack(p):
            if not (FRAME<=p and p+n<=OLDSP):self.protected.append((p,v,n))
            for j in range(n):self.stack[p+j]=byte(v,8*(n-1-j))
        else:self.mem=('store',n,self.mem,p,v if n==4 else byte(v,0) if n==1 else('low-half',v))
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=((w&65535)^32768)-32768
        if w==0:return
        if op==15:self.r[rt]=(w&65535)<<16
        elif op==9:self.r[rt]=add(self.r[rs],imm)
        elif op in(35,36,37):self.r[rt]=self.load(add(self.r[rs],imm),{35:4,36:1,37:2}[op])
        elif op in(40,43):self.store(add(self.r[rs],imm),self.r[rt],1 if op==40 else 4)
        elif op==0:
            if fn==0:self.r[rd]=scale(self.r[rt],1<<sa)
            elif fn==33:self.r[rd]=add(self.r[rs],self.r[rt])
            elif fn==37:
                assert self.r[rs]==0 or self.r[rt]==0;self.r[rd]=self.r[rt] if self.r[rs]==0 else self.r[rs]
            elif fn in(42,43):self.r[rd]=less(self.r[rs],self.r[rt],fn==43)
            else:raise AssertionError(('Unsupported SPECIAL',hex(w)))
        else:raise AssertionError(('Unsupported opcode',hex(w)))
        self.r[0]=0
    def provider(self,target):
        assert target in(PAIR,SERVICE,FREE);args=tuple(self.r[4:6 if target==PAIR else 5]);self.calls.append((target,args,self.mem));self.mem=('provider-memory',target,self.mem,args)
        for r in VOL:self.r[r]=('provider-volatile',target,r)
        for j in range(16):self.stack[FRAME+j]=('provider-private-home',self.side,target,j)
    def consistent(self,cut):
        assert not self.protected,('Caller-frame write',cut,self.protected)
        if cut=='return':
            assert self.r[29]==OLDSP and self.returned==('entry-GP',31)
            for r in(*range(16,24),28,30,31):assert self.r[r]==('entry-GP',r),('Saved GP',r,self.r[r])
            return
        assert self.r[29]==FRAME,('Frame',cut,self.r[29])
        for r,off in SAVED.items():assert self.load(FRAME+off,4)==('entry-GP',r),('Private saved slot',cut,r)
        assert self.r[28]==('entry-GP',28)
        if cut=='epilogue':return
        s=self.syms;I=self.get('identity');assert self.get('limit')==8
        assert self.load(FRAME+0x5c,4)==add(s['D_800D2040'],I),('Timer spill role',cut)
        if cut=='eligibility':assert self.get('scaled_identity')==scale(I,4)
        if cut in POST:
            assert self.get('resource_slot')==add(s['D_800D19A0'],scale(I,4)),('Resource slot',cut)
            assert self.get('count_address')==add(s['D_800C5628'],scale(I,2)),('Count address',cut)
            assert self.load(FRAME+(0x44 if self.side==0 else 0x40),4)==add(s['D_800D1F80'],I),('Reference spill',cut)
            assert self.load(FRAME+(0x4c if self.side==0 else 0x48),4)==add(s['D_800C5338'],scale(I,4)),('List spill',cut)
            if self.side:assert self.load(FRAME+0x4c,4)==s['D_800D121C'],('End spill',cut)
        if cut=='actor_read':assert self.get('record')==s['D_800CC2D0']
        if cut=='actor_head':assert self.get('active')==self.load(self.get('record'),4)
        if cut in {'slot_init','pair_start','pair_iteration','pair_test','slot_ID','slot_increment'}:assert self.get('owner')==self.get('record'),('Owner alias',cut)
        if cut in {'pair_start','pair_iteration','pair_test','slot_ID','slot_increment'}:
            assert self.get('cursor')==add(self.get('record'),scale(self.get('slot'),8)),('Cursor induction',cut)
        if cut=='pair_start':assert self.get('offset')==0
        if cut in('pair_iteration','pair_test'):
            k=self.get('offset');assert k in((0,4) if cut=='pair_iteration' else(4,8))
            assert self.get('pair_pointer')==add(self.get('cursor'),k if cut=='pair_iteration' else k-4),('Pair induction',cut)
        if cut=='slot_increment':assert self.get('slot_count')==self.load(add(self.get('record'),0x2c9),1)
        if cut=='actor_increment':assert self.get('end_address')==s['D_800D121C']
        if cut in('entry_iteration','entry_compare'):assert self.get('entry_count')==self.load(self.get('count_address'),2),('Fresh unsigned count',cut)
        if cut=='timer_increment':assert self.get('timer_cursor')==add(s['D_800D2040'],I)
    def projection(self,cut):
        if cut=='return':return tuple(self.r[r] for r in(*range(16,24),28,29,30,31))
        if cut=='epilogue':return(self.r[29],self.r[28])
        names=['identity','limit']
        if cut=='eligibility':names+=['scaled_identity','timer_value']
        if cut in POST:names+=['resource_slot','count_address']
        if cut in ACTORS:names+=['record']
        if cut=='actor_head':names+=['active']
        if cut in {'slot_init','pair_start','pair_iteration','pair_test','slot_ID','slot_increment'}:names+=['owner']
        if cut in {'pair_start','pair_iteration','pair_test','slot_ID','slot_increment'}:names+=['slot','cursor']
        if cut in('pair_start','pair_iteration','pair_test'):names+=['offset']
        if cut in('pair_iteration','pair_test'):names+=['pair_pointer']
        if cut=='slot_increment':names+=['slot_count']
        if cut=='actor_increment':names+=['end_address']
        if cut in('entry_iteration','entry_compare'):names+=['entry_index','entry_pointer','entry_count']
        if cut=='timer_decrement':names+=['timer_value']
        if cut=='timer_increment':names+=['timer_cursor']
        return tuple((n,self.get(n)) for n in names)
def branch(s,w):
    op,rs,rt=w>>26,w>>21&31,w>>16&31
    if op in(4,5,20,21):p=eq(s.r[rs],s.r[rt]);p=neg(p) if op in(5,21) else p
    elif op in(6,22):p=slezero(s.r[rs])
    else:raise AssertionError(('Unknown branch',hex(w)))
    return p,op in(20,21,22)
def atom(p):
    sign_=True
    while isinstance(p,tuple) and p[0]=='not':p=p[1];sign_=not sign_
    return p,sign_
def paths(words,side,cut,syms,k=0):
    initial=State(side,cut,syms,k);start=CUTS[cut][side];stops={v[side]:n for n,v in CUTS.items()};todo=[(start,initial,{},0)];out=set();visited=set()
    while todo:
        pc,s,guards,steps=todo.pop();assert 0<=pc<len(words) and steps<80,('Block escape',cut,pc)
        if steps and pc in stops:
            label=stops[pc];s.consistent(label);out.add((label,tuple(sorted(guards.items(),key=repr)),s.mem,tuple(s.calls),s.projection(label)));continue
        visited.add(pc);w=words[pc];op=w>>26
        if op in(4,5,6,20,21,22):
            p,likely=branch(s,w);offset=((w&65535)^32768)-32768
            for take in((p,) if isinstance(p,bool) else(False,True)):
                g=dict(guards)
                if not isinstance(p,bool):
                    key,positive=atom(p);value=take==positive
                    if key in g and g[key]!=value:continue
                    g[key]=value
                other=s.clone()
                if take or not likely:other.execute(words[pc+1]);visited.add(pc+1)
                todo.append((pc+1+offset if take else pc+2,other,g,steps+1))
        elif op==3:
            target=((0x15084A18+pc*4+4)&0xf0000000)|((w&0x3ffffff)<<2);s.r[31]=0x15084A18+pc*4+8;s.execute(words[pc+1]);visited.add(pc+1);s.provider(target);todo.append((pc+2,s,guards,steps+1))
        elif op==0 and w&63==8:
            target=s.r[w>>21&31];s.execute(words[pc+1]);visited.add(pc+1);s.returned=target;s.consistent('return');out.add(('return',tuple(sorted(guards.items(),key=repr)),s.mem,tuple(s.calls),s.projection('return')))
        else:s.execute(w);todo.append((pc+1,s,guards,steps+1))
    assert out;return out,visited
def prove(original,raw,syms):
    seen=[set(),set()];counts=0;digests=[]
    for cut in CUTS:
        for k in((0,4) if cut=='pair_iteration' else(4,8) if cut=='pair_test' else(0,)):
            a,va=paths(original,0,cut,syms,k);b,vb=paths(raw,1,cut,syms,k)
            assert a==b,('Bisimulation mismatch',cut,k,repr(a-b)[:1600],repr(b-a)[:1600])
            seen[0]|=va;seen[1]|=vb;counts+=len(a);digests.append(hashlib.sha256(repr(sorted(a,key=repr)).encode()).hexdigest())
    assert seen==[set(range(134)),set(range(135))],('Unproved word',sorted(set(range(134))-seen[0]),sorted(set(range(135))-seen[1]))
    return dict(cutpoint_pairs=len(CUTS)+2,paired_symbolic_paths=counts,all_original_and_raw_words_covered=[len(s) for s in seen],path_digests=digests)
def main():
    dest=O/'transfer-v57.json';assert not dest.exists();orig=payload(O/'original-v38.o',FN);raw=payload(O/'candidate-v49-owner.o',FN);groups=[]
    for group in range(5):
        syms=dict(SYMBOLS)
        if group:
            low=(0x7ffc,0x8000,0xfffc,0x8000)[group-1]
            for i,name in enumerate(('D_800D2040','D_800D19A0','D_800C5C08','D_800C5338','D_800D1F80','D_800C5628')):syms[name]=0x81000000+i*0x20000+low
            syms['D_800CC2D0']=0x82000000+low;syms['D_800D121C']=syms['D_800CC2D0']+25*812
        if group==4:syms['D_800D1F80']=syms['D_800D2040'];syms['D_800C5338']=syms['D_800D19A0']
        a=tuple(bound_blob(*orig,syms));b=tuple(bound_blob(*raw,syms));groups.append(prove(a,b,syms))
    a=tuple(bound_blob(*orig,SYMBOLS));b=tuple(bound_blob(*raw,SYMBOLS));controls=[]
    for index,mask in((1,1<<16),(24,1<<6),(49,1<<16),(56,1),(64,1),(77,1<<11),(96,1),(108,4),(116,1),(120,1),(124,1<<16)):
        changed=list(b);changed[index]^=mask
        try:prove(a,tuple(changed),SYMBOLS)
        except (AssertionError,KeyError,TypeError):controls.append(index)
        else:raise AssertionError(('Ineffective semantic control',index))
    report=dict(passed=True,proof='Compositional symbolic bisimulation at role-qualified loop and call cutpoints',binding_layouts=5,groups=groups,effective_controls=len(controls),controls=controls,
        public_RAM_uninterpreted_and_helper_mutations_arbitrary=True,all_three_typed_provider_argument_and_public_memory_boundaries_equal=True,
        private_frame_separated_and_related_by_spill_role=True,saved_GP_and_live_caller_frame_preserved=True,void_volatile_GP_result_not_observed=True,
        unsigned_byte_and_halfword_bounds_keep_signed_counters_below_2_to_31=True,record_loop_domain='25 records; end equals start plus25*812; no pointer wrap in valid layouts',
        typed_valid_buffers_and_private_frame_separation_required=True,nonvolatile_public_reads_not_observations=True,raw_precise_fault_or_concurrent_memory_or_hardware_claim=False,
        source_installed=False,matching_credit=0,native_complete_parent_guard_controls_image_and_production_pending=True,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='groups'}),flush=True)

for address,width in ((FRAME-4,4),(OLDSP,4),(OLDSP-2,4)):
    state=State(0,'timer_head',SYMBOLS);state.store(address,0x12345678,width);assert len(state.protected)==1
for address,width in ((FRAME,4),(OLDSP-4,4)):
    state=State(0,'timer_head',SYMBOLS);state.store(address,0x12345678,width);assert not state.protected

if __name__=='__main__':main()
