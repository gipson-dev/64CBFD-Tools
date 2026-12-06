"""Independent semantic contract for the original and complete sampled-sprite C callback."""
from tools.experiments.game_sampled_sprite_emitter_15109c20_match import *
from dataclasses import dataclass
from collections import Counter
from tools.tests import game_sampled_sprite_emitter_15109c20_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put, read

EFFECT, POSITION, DIRECTION, OWNER1, OWNER2, MARK = (0x200000,0x210000,0x220000,0x240000,0x250000,0x230000)
RNGF, RNGI, SUBMIT = (SYMBOLS[n] for n in ('func_150ADA68','func_150ADA20','func_15132A4C'))
ARITY = {RNGF:0, RNGI:0, SUBMIT:6}
CONSTANTS = tuple(SYMBOLS['D_800A%04X' % i] for i in range(0x2650,0x2684,4))
CONSTANT_BITS = struct.unpack('>13I', bytes.fromhex(MANIFEST['constants_hex']))
U = lambda x: x & 0xffffffff
HOLES = {0x59,0x5a,0x5b,0x69,0x6b,0x71,*range(0x76,0x7c)}

@dataclass(frozen=True)
class Case:
    seed:int = 0
    phase:int = 0
    rm:int = 0
    mutation:int = 0
    alias:bool = False

def corpus():
    for seed in range(256):
        for phase in (0,8):
            yield Case(seed,phase,seed//2%4,seed%32,bool(seed&32))

def home(c): return STACK + c.phase
def direction(c): return POSITION if c.alias else DIRECTION
def public(m,c): return {a:b for a,b in m.items() if not home(c)-2048 <= a < home(c)+256}
def packet(m,p,n=124): return bytes(m[p+i] for i in range(n))
def vector(m,p): return tuple(read(m,p+4*i) for i in range(3))
def write_vector(m,p,words):
    for i,w in enumerate(words): put(m,p+4*i,w)
def initial_csr(c): return c.rm | ((c.seed&3)<<2) | ((c.seed&8)<<20)

def fixture(c):
    m = {home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-2048,256)}
    for a,n in ((EFFECT-16,96),(POSITION-16,64),(DIRECTION-16,64),(OWNER1-16,96),(OWNER2-16,96),(MARK,16)):
        m.update({a+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    m[EFFECT+1]=(0,1,127,128,255)[c.seed%5]
    m[EFFECT+12]=(255,128,127,1,0)[c.seed%5]
    m[EFFECT+19]=26 if c.seed%3 == 0 else c.seed&255
    put(m,EFFECT+40,OWNER1)
    m[OWNER1+59]=c.seed&255; m[OWNER2+59]=(c.seed^0xa5)&255
    write_vector(m,POSITION,map(fp.bits,(1.25+c.seed/16.,-2.5,7.75)))
    if not c.alias: write_vector(m,DIRECTION,map(fp.bits,(-.25,.5,.75+c.seed/256.)))
    for a,w in zip(CONSTANTS,CONSTANT_BITS): put(m,a,w)
    put(m,MARK,0); put(m,MARK+4,0)
    return m

def effects(m,c,t,n,counts,buffers,csr):
    put(m,MARK,n)
    if c.mutation&1 and t==RNGF and counts[t]==1:
        put(m,EFFECT+40,OWNER2)
        m[OWNER1+59]^=0x3c
        for j in range(3): put(m,CONSTANTS[j],fp.bits((851.125,524.875,.00125)[j]))
    if c.mutation&2 and t==RNGF and counts[t]==5:
        write_vector(m,POSITION,map(fp.bits,(-8.5,2.25,4.75)))
        write_vector(m,direction(c),map(fp.bits,(.125,-.5,.25)))
    if c.mutation&4 and t==RNGF:
        k=counts[t]
        if k in (2,6,7,8):
            start={2:3,6:6,7:9,8:12}[k]
            for j in range(start,min(start+3,13)): put(m,CONSTANTS[j],fp.bits((j-6)*.125))
    if c.mutation&8 and t==RNGI and counts[t]==2:
        m[EFFECT+1]^=0xa5; m[EFFECT+12]^=0x5a
        m[EFFECT+19]=26 if c.seed&1 else 27
        m[OWNER1+59]^=0x55; m[OWNER2+59]^=0xaa
    if t==SUBMIT:
        m[EFFECT+7]^=0x5a; m[OWNER1+5]^=0xa5
        put(m,MARK+4,0x51425678)
    if c.mutation&16: csr=(csr&~3)|((c.rm+n)&3)
    result=0xb1000000+n; floating=0xa5000000
    if t==RNGI:
        result=((0,14,15,16,0x7fffffff,0x80000000,0xffffffff)[c.seed%7]
                if counts[t]==1 else (0x8b400100^(c.seed*30))|((c.seed>>1)&1))
    if t==RNGF: floating=fp.bits((0.,.25,.5,.75,.999,1.)[(c.seed+counts[t]*3)%6])
    return U(result),floating,csr

def observe(m,c,t,args,buffers,csr):
    canonical=tuple('sprite' if a==buffers['sprite'] else a for a in args)
    data=packet(m,args[0]) if t==SUBMIT else b''
    return t,canonical,data,public(m,c),csr

def reference(initial,c,wrong=None,entry_csr=None,full=False):
    m=dict(initial); csr=initial_csr(c) if entry_csr is None else entry_csr
    buffers={'sprite':home(c)-168+0x20}; observations=[]; counts=Counter(); ordinal=0
    owner=read(m,EFFECT+40)
    old_position=vector(m,POSITION); old_context=(m[EFFECT+12],m[EFFECT+1],m[EFFECT+19])
    def call(t,*args):
        nonlocal ordinal,csr
        args=tuple(map(U,args)); observations.append(observe(m,c,t,args,buffers,csr))
        ordinal+=1; counts[t]+=1
        a,b,csr=effects(m,c,t,ordinal,counts,buffers,csr)
        return a,b
    def calc(op,a,b):
        nonlocal csr
        v,csr=fp.calc(op,a,b,csr)
        return v
    def store(at,v,n=4): put(m,buffers['sprite']+at,v,n)
    def scaled(j):
        _,sample=call(RNGF)
        return calc(2,calc(0,calc(2,sample,read(m,CONSTANTS[j])),read(m,CONSTANTS[j+1])),read(m,CONSTANTS[j+2]))
    speed=scaled(0)
    if wrong=='speed': speed=calc(2,speed,fp.bits(2.))
    store(0,fp.bits(1.)); store(4,fp.bits(1.))
    size=scaled(3); store(8,size); store(12,size)
    for at in (0x10,0x14,0x18):
        _,s=call(RNGF); store(at,calc(2,s,fp.bits(360.)))
    for at in (0x1c,0x20,0x24): store(at,fp.bits(1.))
    for i,w in enumerate(old_position if wrong=='cached-position' else vector(m,POSITION)): store(0x28+4*i,w)
    for i in range(3): store(0x34+4*i,calc(2,read(m,(POSITION if wrong=='direction' else direction(c))+4*i),speed))
    store(0x40,scaled(6)); store(0x44,0)
    store(0x48,scaled(9))
    _,s=call(RNGF)
    store(0x4c,calc(2,calc(0,calc(2,s,fp.bits(124.)),fp.bits(-231.)),read(m,CONSTANTS[12])))
    store(0x50,0x29e8)
    r,_=call(RNGI); store(0x54,(r%(14 if wrong=='lifetime' else 15))+20,2)
    r,_=call(RNGI); store(0x56,35 if r&1 else 36,2)
    store(0x58,0,1); store(0x5c,0)
    for at,v in ((0x60,255),(0x61,8),*[(i,0) for i in range(0x62,0x68)],(0x68,2)): store(at,v,1)
    slot,context,kind=old_context if wrong=='cached-effect' else (m[EFFECT+12],m[EFFECT+1],m[EFFECT+19])
    store(0x6a,1 if kind==26 else 2,1)
    captured=read(m,EFFECT+40) if wrong=='reloaded-owner' else owner
    store(0x6c,captured); store(0x70,m[captured+59],1)
    store(0x72,10,2); store(0x74,26 if wrong=='tail' else 25,2)
    call(SUBMIT,buffers['sprite'],3,255,0,slot,context)
    return (m,observations,csr) if full else (observations,public(m,c),csr)

class Machine(FactoryOracle):
    def __init__(self,words,c):
        super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,
                         arguments=(EFFECT,POSITION,0xdead0001,0,0xffffffff,direction(c)))
        self.c=c; self.fcsr=initial_csr(c); self.condition=bool(self.fcsr&0x800000)
        self.initial=dict(self.memory); self.before_f=self.f[:]; self.counts=Counter(); self.observations=[]
        self.buffers={'sprite':home(c)-168+0x20}
    def execute(self,w):
        fmt,ft,fs,fd,fn=w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if w>>26==17 and fmt==16 and fn in (0,2): self.f[fd],self.fcsr=fp.calc(fn,self.f[fs],self.f[ft],self.fcsr)
        else: super().execute(w)
        self.r[0]=0
    def record_call(self,t):
        assert t in ARITY,hex(t)
        args=tuple(map(U,self.arguments(ARITY[t]))); self.calls.append((t,args)); self.events.append(('CALL',t,args))
        self.observations.append(observe(self.memory,self.c,t,args,self.buffers,self.fcsr)); self.counts[t]+=1
    def hook(self,t):
        result,floating,self.fcsr=effects(self.memory,self.c,t,len(self.calls),self.counts,self.buffers,self.fcsr)
        for i in range(max(4,ARITY[t])): self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25): self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)]; self.f[0]=floating; self.r[2]=result
        self.hi,self.lo=0xa5000010,0xa5000011; self.condition=bool(self.fcsr&0x800000)
    def verify(self):
        assert (self.observations,public(self.memory,self.c),self.fcsr)==reference(self.initial,self.c), (self.c,'semantic contract')
        assert self.r[29]==home(self.c) and self.r[16:24]==self.before[16:24] and self.r[28:]==self.before[28:]
        assert self.f[20:]==self.before_f[20:]
        assert [t for t,_ in self.calls]==[RNGF]*8+[RNGI]*2+[SUBMIT]

def main():
    original=struct.unpack('>173I',(O/'original-target.bin').read_bytes())
    obj=O/'candidate-v6-make/src/game/generated_1368C0.c.o.compact'
    blob,refs=payload(obj,FN); raw=tuple(bound_blob(blob,refs,SYMBOLS))
    assert raw==original
    seen=set(); count=0; negatives=set()
    for c in corpus():
        a=Machine(original,c).run(); a.verify()
        b=Machine(raw,c).run(); b.verify()
        assert (a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.calls,a.trace)==(b.memory,b.r,b.f,b.hi,b.lo,b.fcsr,b.calls,b.trace)
        seen.update(pc-ENTRY for pc in a.visits if ENTRY<=pc<ENTRY+692)
        for wrong in ('speed','lifetime','cached-position','direction','cached-effect','reloaded-owner','tail'):
            if wrong not in negatives and reference(a.initial,c,wrong)!=reference(a.initial,c): negatives.add(wrong)
        count+=1
    assert seen==set(range(0,692,4)) and len(negatives)==7
    row=dict(function=FN,cases=count,executions=count*2,all_173_words_reached=True,
             raw_words_and_37_relocation_sites_equal_retail=True,relocation_sites=len(refs),
             all_return_memory_register_HILO_FP_state_calls_and_accesses_equal=True,
             independent_semantic_contract=True,all_rounding_modes_two_phases_alias_live_mutations=True,
             effective_contract_controls=sorted(negatives), bounded_providers_only=True,
             source_installed=False,matching_credit=0)
    (O/'guest-qualification-v8.json').write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps(row),flush=True)

if __name__=='__main__': main()
