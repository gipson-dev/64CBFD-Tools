"""Complete native wire bytes with canonical pointers and only initialized descriptor fields."""
from tools.experiments.game_sampled_sprite_emitter_15109c20_match import *
from tools.tests import game_sampled_sprite_emitter_15109c20_models as g

def pack(xs):
    xs=list(xs)
    return struct.pack('<%dI'%len(xs),*[g.U(x) for x in xs])

def convert(data,fields):
    data=bytearray(data)
    for at,n in fields: data[at:at+n]=data[at:at+n][::-1]
    return bytes(data)

def descriptor(data):
    data=bytes(0 if i in g.HOLES else b for i,b in enumerate(data))
    fields=[(i,4) for i in range(0,0x54,4)]+[(0x54,2),(0x56,2),(0x5c,4),(0x6c,4),(0x72,2),(0x74,2)]
    return convert(data,fields)

def snapshot(m):
    pieces=[]
    for a,n,fields in ((g.EFFECT-16,96,((56,4),)),
                       (g.POSITION-16,64,((16,4),(20,4),(24,4))),
                       (g.DIRECTION-16,64,((16,4),(20,4),(24,4))),
                       (g.OWNER1-16,96,()),(g.OWNER2-16,96,()),(g.MARK,16,((0,4),(4,4)))):
        pieces.append(convert(bytes(m[a+i] for i in range(n)),fields))
    pieces.append(pack(g.read(m,a) for a in g.CONSTANTS))
    out=b''.join(pieces)
    assert len(out)==484
    return out

def mxcsr(csr):
    return 0x1f80|((0,3,2,1)[csr&3]<<13)|sum(1<<a for a,b in ((5,2),(4,3),(3,4),(2,5),(0,6)) if csr&(1<<b))

def wire():
    inputs=bytearray(); expected=bytearray()
    for c in g.corpus():
        initial=g.fixture(c)
        inputs+=pack((c.seed,c.phase,c.rm,c.mutation,c.alias,mxcsr(g.initial_csr(c))))+snapshot(initial)
        observations,final,csr=g.reference(initial,c)
        assert len(observations)==11
        for route in range(2):
            for target,args,data,m,env in observations:
                args=[0x300000 if a=='sprite' else a for a in args]
                expected+=pack((target,*args,*([0]*(6-len(args))),mxcsr(env)))
                expected+=descriptor(data) if target==g.SUBMIT else bytes(124)
                expected+=snapshot(m)
            expected+=pack((0,len(observations),mxcsr(csr)))+snapshot(final)
    assert len(inputs)==512*508 and len(expected)==512*2*7536
    return bytes(inputs),bytes(expected)
