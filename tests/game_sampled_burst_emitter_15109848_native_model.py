"""Native wire contract observes initialized descriptor fields and all seeded public bytes."""
from tools.experiments.game_sampled_burst_emitter_15109848_match import *
from tools.tests import game_sampled_burst_emitter_15109848_models as g
PARTICLE_HOLES=set(range(0x5c,0x60))|set(range(0x66,0x70))
BURST_HOLES={0x59,0x5a,0x5b,0x6b}
def pack(xs):
    xs=list(xs)
    return struct.pack('<%dI'%len(xs),*[g.U(x)for x in xs])
def masked(data,holes):return bytes(0 if i in holes else x for i,x in enumerate(data))
def descriptor(data,kind):
    data=bytearray(masked(data,PARTICLE_HOLES if kind=='particle'else BURST_HOLES))
    fields=([(0,4),(4,4),(8,2),(10,2),(12,4),(16,4)]+[(i,2)for i in(0x1e,0x20,0x22)]+[(i,4)for i in range(0x24,0x5c,4)])if kind=='particle'else([(i,4)for i in range(0,0x2c,4)]+[(i,2)for i in range(0x2c,0x34,2)]+[(0x34,4),(0x38,4),(0x3c,2),(0x3e,2),(0x40,2),(0x5c,4),(0x60,4),(0x64,2),(0x66,2),(0x68,2),(0x6c,4)])
    for at,n in fields:data[at:at+n]=data[at:at+n][::-1]
    return bytes(data)
def snapshot(m):
    pieces=[]
    for base,n,fields in((g.EFFECT-16,96,()),(g.POSITION-16,64,((16,4),(20,4),(24,4))),
        (g.DIRECTION-16,64,((16,4),(20,4),(24,4))),(g.MARK,16,((0,4),(4,4)))):
        b=bytearray(m[base+i]for i in range(n))
        for at,size in fields:b[at:at+size]=b[at:at+size][::-1]
        pieces.append(bytes(b))
    pieces.append(pack(g.read(m,a)for a in g.CONSTANTS))
    result=b''.join(pieces);assert len(result)==268;return result
def mxcsr(csr):return 0x1f80|((0,3,2,1)[csr&3]<<13)|sum(1<<a for a,b in((5,2),(4,3),(3,4),(2,5),(0,6))if csr&(1<<b))
BASE_EFFECT=g.effects
def effects(m,c,t,n,counts,buffers,csr):
    result=BASE_EFFECT(m,c,t,n,counts,buffers,csr)
    if t==g.BURST:
        # A native C observer does not depend on indeterminate padding bytes.
        g.put(m,g.MARK+4,sum(x for i,x in enumerate(g.packet(m,buffers['particle'],112))if i not in PARTICLE_HOLES))
    return result
def corpus():
    for seed in range(256):
        for phase in(0,8):yield g.Case(seed=seed,phase=phase,rm=seed//2%4,mutation=seed%32,alias=bool(seed&32))
def wire():
    initial_wire=bytearray();expected=bytearray();old=g.effects;g.effects=effects
    try:
        for c in corpus():
            initial=g.fixture(c);csr=c.rm|((c.seed&3)<<2)|((c.seed&8)<<20)
            initial_wire+=pack((c.seed,c.phase,c.rm,c.mutation,c.alias,mxcsr(csr)))+snapshot(initial)
            observations,final,csr=g.reference(initial,c)
            for route in range(2):
                for target,args,data,retained,m,env in observations:
                    args=[0x300000 if a=='particle'else 0x300100 if a=='burst'else a for a in args]
                    expected+=pack((target,*args,*([0]*(5-len(args))),mxcsr(env)))
                    expected+=descriptor(data,'particle')if target==g.PARTICLE else bytes(112)
                    expected+=descriptor(data,'burst')if target==g.BURST else bytes(116)
                    expected+=descriptor(retained,'particle')if target==g.BURST else bytes(112)
                    expected+=snapshot(m)
                expected+=pack((0,len(observations),mxcsr(csr)))+snapshot(final)
    finally:g.effects=old
    assert len(initial_wire)==512*292 and len(expected)==512*2*4732
    return bytes(initial_wire),bytes(expected)
