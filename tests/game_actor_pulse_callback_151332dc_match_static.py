"""All-path symbolic equivalence for finite IEEE operations and private spills."""
from tools.experiments.game_actor_pulse_callback_151332dc_match import *
import itertools
ACTOR=0x50000;STACK=0x70000;RETURN=0x19000000;ENTRY=0x151332dc
U=lambda x:x&0xffffffff

def low(v):
    if isinstance(v,int):return v&255
    if v[0]=='bv':return v[4]
    if v[0]=='add32':return add8(low(v[1]),low(v[2]))
    if v[0]=='mul32':return mul8(low(v[1]),low(v[2]))
    return ('byte',v,3)
def add8(a,b):
    if isinstance(a,int) and isinstance(b,int):return (a+b)&255
    if a==0:return b
    if b==0:return a
    return ('add8',*sorted((a,b),key=repr))
def mul8(a,b):
    if isinstance(a,int) and isinstance(b,int):return a*b&255
    if a==0 or b==0:return 0
    if a==1:return b
    if b==1:return a
    return ('mul8',*sorted((a,b),key=repr))
def bytes4(v):
    if isinstance(v,int):return tuple(U(v)>>(24-8*i)&255 for i in range(4))
    if v[0]=='bv':return v[1:]
    return tuple(('byte',v,i) for i in range(3))+(low(v),)
def join(bs):
    bs=tuple(bs);assert len(bs)==4
    if all(isinstance(x,int) for x in bs):return sum(x<<(24-8*i) for i,x in enumerate(bs))
    if all(isinstance(b,tuple) and b[0]=='byte' and b[2]==i for i,b in enumerate(bs)) and all(b[1]==bs[0][1] for b in bs):return bs[0][1]
    return ('bv',*bs)
def add(a,b):
    if isinstance(a,int) and isinstance(b,int):return U(a+b)
    if a==0:return b
    if b==0:return a
    return ('add32',*sorted((a,b),key=repr))
def mul(a,b):
    if isinstance(a,int) and isinstance(b,int):return U(a*b)
    return ('mul32',*sorted((a,b),key=repr))
def and8(a,b):
    if isinstance(a,int):return a&b
    if b==0:return 0
    if b==255:return a
    if a[0]=='and8':return and8(a[1],a[2]&b)
    return ('and8',a,b)
def mask(a,b):return join(and8(x,y) for x,y in zip(bytes4(a),bytes4(b)))
def fp(op,a,b):
    return ('fp',op,*(sorted((a,b),key=repr) if op in ('add','mul') else (a,b)))

class Symbolic:
    def __init__(self,words,case,mutate=True,symbols=None):
        self.words=tuple(words);self.case=case;self.mutate=mutate;self.syms=SYMBOLS if symbols is None else symbols
        self.r=[('entryGP',i) for i in range(32)];self.f=[('entryFP',i) for i in range(32)];self.r[0]=0;self.r[4]=ACTOR;self.r[29]=STACK;self.r[31]=RETURN
        self.saved=self.r[:];self.saved_f=self.f[:];self.memory={};self.written=set();self.observations=[];self.conditions=[];self.epoch=0;self.pc=0;self.visits=set();self.lo=('entryLO',)
        self.private_reads=set();self.private_writes=set();self.private_live=[]
    def private(self,p):return STACK-56<=p<STACK+32
    def read_byte(self,p):
        if p in self.memory:return self.memory[p]
        assert not self.private(p),('Uninitialized private read',hex(p),self.pc)
        return ('externalByte',self.epoch,p)
    def load(self,p,n,signed=False):
        assert isinstance(p,int)
        if self.private(p):
            assert all(self.private(p+i) for i in range(n));self.private_reads.update(range(p,p+n))
        bs=tuple(self.read_byte(p+i) for i in range(n));fill=0
        if signed:
            fill=255 if isinstance(bs[0],int) and bs[0]&128 else 0 if isinstance(bs[0],int) else ('signByte',bs[0])
        return join((fill,)*(4-n)+bs)
    def store(self,p,v,n):
        assert isinstance(p,int)
        if self.private(p):
            assert all(self.private(p+i) for i in range(n));self.private_writes.update(range(p,p+n))
        else:assert ACTOR<=p and p+n<=ACTOR+0x14b,('Unexpected public store',hex(p),n)
        for i,b in enumerate(bytes4(v)[4-n:]):self.memory[p+i]=b;self.written.add(p+i)
    def snapshot(self):
        return tuple(self.read_byte(ACTOR+i) for i in range(0x14b)),tuple(self.read_byte(self.syms[name]+i) for name in ('D_800BE9A4','D_800BE9E4') for i in range(4))
    def execute(self,i):
        assert 0<=i<len(self.words);self.visits.add(i);w=self.words[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;sa=w>>6&31;fn=w&63;imm=((w&65535)^32768)-32768
        if w==0:return
        if op==15:self.r[rt]=(w&65535)<<16
        elif op==9:self.r[rt]=add(self.r[rs],U(imm))
        elif op==12:self.r[rt]=mask(self.r[rs],w&65535)
        elif op==13:
            assert isinstance(self.r[rs],int);self.r[rt]=self.r[rs]|(w&65535)
        elif op in (10,11):
            a=self.r[rs]
            if isinstance(a,int):self.r[rt]=int(((a^0x80000000)-0x80000000 if op==10 else a)<imm)
            elif bytes4(a)[:3]==(0,0,0):self.r[rt]=('lt_byte',low(a),imm)
            else:raise AssertionError(('Unexpected symbolic comparison',i,a,imm))
        elif op==0:
            if fn in (33,37):
                a,b=self.r[rs],self.r[rt]
                if fn==33:value=add(a,b)
                elif a==0 or b==0:value=b if a==0 else a
                else:assert isinstance(a,int) and isinstance(b,int);value=a|b
                self.r[rd]=value
            elif fn==25:self.lo=mul(self.r[rs],self.r[rt])
            elif fn==18:self.r[rd]=self.lo
            else:raise AssertionError(('Unknown SPECIAL',i,hex(w)))
        elif op in (32,35,36,49):
            p=add(self.r[rs],U(imm));n=1 if op in (32,36) else 4;v=self.load(p,n,op==32)
            if op==49:self.f[rt]=v
            else:self.r[rt]=v
        elif op in (40,43,57):self.store(add(self.r[rs],U(imm)),self.f[rt] if op==57 else self.r[rt],1 if op==40 else 4)
        elif op==17:
            if rs==0:self.r[rt]=self.f[rd]
            elif rs==4:self.f[rd]=self.r[rt]
            else:
                assert rs==16;fs=rd;ft=rt;fd=w>>6&31
                if fn in (0,1,2):self.f[fd]=fp({0:'add',1:'sub',2:'mul'}[fn],self.f[fs],self.f[ft])
                elif fn==13:self.f[fd]=('trunc32',self.f[fs])
                else:raise AssertionError(('Unknown COP1',i,hex(w)))
        else:raise AssertionError(('Unknown instruction',i,hex(w)))
        self.r[0]=0
    def equal_zero(self,a):
        if isinstance(a,int):return a==0
        integrate,active,vertical,radial=self.case
        if a[0]=='lt_byte':assert a[2]==128;truth=active
        else:
            b=low(a);assert isinstance(b,tuple) and b[0]=='and8'
            truth={64:integrate,8:vertical,16:radial}[b[2]]
        self.conditions.append((a,bool(truth)));return not truth
    def call(self,t):
        name={self.syms['func_151423D8']:'trig',self.syms['memcpy']:'copy'}[t];n=1 if name=='trig' else 3;args=tuple(self.r[4:4+n]);sp=self.r[29];assert sp==STACK-56
        packet=None
        if name=='trig':assert bytes4(args[0])[:3]==(0,0,0)
        else:
            assert args==(ACTOR+0x38,ACTOR+0x134,12),args
            packet=tuple(self.read_byte(args[1]+i) for i in range(12))
        self.observations.append((name,args,self.snapshot(),packet))
        live={p-STACK:self.load(p,4) for p in range(STACK-24,STACK,4) if all(p+i in self.written for i in range(4))}
        self.private_live.append(live)
        serial=len(self.observations)
        if name=='trig' and self.mutate:
            self.memory={p:v for p,v in self.memory.items() if self.private(p)};self.epoch+=1
        if name=='copy':
            for i,b in enumerate(packet):self.memory[args[0]+i]=b;self.written.add(args[0]+i)
        for r in (1,2,3,*range(4,16),24,25,31):self.r[r]=('callbackGP',serial,r)
        self.f[:20]=[('callbackFP',serial,r) for r in range(20)]
        for i in range(16):self.memory[sp+i]=('callbackHome',serial,i);self.written.add(sp+i)
        if name=='trig':self.f[0]=('trigResult',serial,args[0])
        else:self.r[2]=args[0]
    def run(self):
        while True:
            i=self.pc;assert 0<=i<len(self.words);w=self.words[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;fn=w&63;self.visits.add(i)
            if op in (4,5,20,21):
                a,b=self.r[rs],self.r[rt]
                if a==b:equal=True
                elif isinstance(a,int) and isinstance(b,int):equal=a==b
                else:assert b==0;equal=self.equal_zero(a)
                take=equal if op in (4,20) else not equal
                if take or op in (4,5):self.execute(i+1)
                self.pc=i+1+(((w&65535)^32768)-32768) if take else i+2
            elif op==3:
                target=((ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=ENTRY+4*(i+2);self.execute(i+1);self.call(target);self.pc=i+2
            elif op==0 and fn==8:
                target=self.r[rs];self.execute(i+1);assert target==RETURN and self.r[29]==STACK and self.r[2]==1
                assert all(self.r[r]==self.saved[r] for r in (*range(16,24),28,29,30,31)) and self.f[20:]==self.saved_f[20:]
                return tuple(self.conditions),tuple(self.observations),self.snapshot(),self.r[2]
            else:self.execute(i);self.pc=i+1

def cases():
    for integrate in (False,True):
        yield (integrate,False,False,False)
        for vertical,radial in itertools.product((False,True),repeat=2):yield (integrate,True,vertical,radial)

def compare(raw,retail,mutate,symbols=None):
    visits=[set(),set()];mapping={};count=0
    for case in cases():
        models=[Symbolic(w,case,mutate,symbols) for w in (retail,raw)];answers=[m.run() for m in models]
        assert answers[0]==answers[1],('Symbolic mismatch',case,mutate)
        for i,m in enumerate(models):visits[i].update(m.visits)
        for a,b in zip(models[0].private_live,models[1].private_live):
            for at,value in b.items():
                hits=[p for p,v in a.items() if v==value]
                if len(hits)==1:mapping.setdefault(at,set()).add(hits[0])
        count+=1
    assert visits==[set(range(141)),set(range(137))],list(map(len,visits))
    return count,{str(k):sorted(v) for k,v in mapping.items()}

def main():
    dest=O/'static-v12.json';assert not dest.exists();plan=json.loads((O/'plan-v10.json').read_bytes());reference,rr=payload(O/'original-v9.o',FN);reports=[]
    for row in plan['rows']:
        data,refs=payload(O/row['raw'],FN);raw=tuple(bound_blob(data,refs,SYMBOLS));retail=tuple(bound_blob(reference,rr,SYMBOLS));pairs=0;mapping={}
        for mutation in (False,True):
            n,mapping=compare(raw,retail,mutation);pairs+=n
        reports.append(dict(label=row['label'],symbolic_path_pairs=pairs,all141_original_and137_raw_words_visited=True,private_live_value_mapping_raw_to_retail=mapping))
    selected=plan['rows'][0];data,refs=payload(O/selected['raw'],FN);links=[]
    for phase in range(4):
        syms=dict(SYMBOLS,D_800BE9A4=0x81017ff0+phase*0x20004,D_800BE9E4=0x82018000+phase*0x40008,func_151423D8=0x151a0200+phase*0x2000,memcpy=0x10030000+phase*0x3000)
        raw=tuple(bound_blob(data,refs,syms));retail=tuple(bound_blob(reference,rr,syms))
        for mutation in (False,True):n,mapping=compare(raw,retail,mutation,syms);links.append(dict(placement=phase,mutating_trig=mutation,pairs=n))
    raw=list(bound_blob(data,refs,SYMBOLS));retail=tuple(bound_blob(reference,rr,SYMBOLS));controls=[]
    edits=[('unit',1,raw[1]^0x100),('phase-rate',next(i for i,w in enumerate(raw) if w==0x3c014410),0x3c014400),('phase-store',next(i for i,w in enumerate(raw) if w>>26==40 and w&65535==0x149),None),('copy-size',next(i for i,w in enumerate(raw) if w==0x2406000c),0x24060008),('angle-mask',next(i for i,w in enumerate(raw) if w==0x308c00ff),0x308c007f)]
    for label,at,replacement in edits:
        changed=raw[:];changed[at]=changed[at]+1 if replacement is None else replacement
        try:compare(changed,retail,True)
        except (AssertionError,KeyError):controls.append(label)
        else:raise AssertionError(('Ineffective control',label))
    q=dict(passed=True,selected=selected['label'],source=selected['source'],raw=selected['raw'],full_four_flag_paths_plus_reset=10,symbolic_path_pairs_per_candidate=20,candidates=len(reports),independent_binding_sets=4,selected_rebased_path_pairs=sum(v['pairs'] for v in links),
        all_actor331_bytes_and_both_global_words_symbolic=True,arbitrary_public_havoc_after_each_trig_qualified=True,also_pure_trig_contract_qualified=True,copy12_bytes_and_all_call_snapshots_equal=True,all_callee_saved_GP_FP_SP_RA_restored=True,
        no_private_pointer_escape=True,every_private_read_initialized=True,FP_constraint='IEEE single operations with finite inputs/intermediates; add/mul operand order is commutative; no NaN payload/FCSR/hardware fault claim',
        phase_truncation_constraint='finite representable signed32 truncation',integer_phase_arithmetic='modulo32',physical_raw_private_spill_identity_not_claimed=True,effective_controls=controls,reports=reports,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k!='reports'}),flush=True)
if __name__=='__main__':main()
