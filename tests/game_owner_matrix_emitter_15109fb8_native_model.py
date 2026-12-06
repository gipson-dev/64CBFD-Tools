"""Canonical native wire for all defined private objects and every seeded public byte."""
from tools.experiments.game_owner_matrix_emitter_15109fb8_match import *
from tools.tests import game_owner_matrix_emitter_15109fb8_models as g
def pack(values):
    values=list(values);return struct.pack('<%dI'%len(values),*[g.U(x) for x in values])
def convert(data,fields):
    b=bytearray(data)
    for at,n in fields:b[at:at+n]=b[at:at+n][::-1]
    return bytes(b)
def snapshot(m):
    pieces=[]
    for a,n,fields in ((g.EFFECT-16,128,((30,2),(56,4),(60,4),(64,4))),
                       (g.OWNER-16,96,()),(g.OTHER-16,96,()),(g.MARK,16,((0,4),(4,4))),
                       (g.WEIGHTS,264,tuple((i,4) for i in range(0,256,4))),
                       (g.TIME,4,((0,4),)),(g.UPDATES,12,((0,4),(4,4),(8,4)))):
        pieces.append(convert(bytes(m[a+i] for i in range(n)),fields))
    out=b''.join(pieces);assert len(out)==616;return out
def mxcsr(csr):return 0x1f80|((0,3,2,1)[csr&3]<<13)|sum(1<<a for a,b in ((5,2),(4,3),(3,4),(2,5),(0,6)) if csr&(1<<b))
def wire():
    inputs=bytearray();expected=bytearray()
    for c in g.corpus():
        initial=g.fixture(c)
        inputs+=pack((c.seed,c.phase,c.rm,c.mutation,c.emit,c.update,c.initial_phase,c.rate,c.time,mxcsr(g.initial_csr(c))))+snapshot(initial)
        final,observations,csr,segments=g.reference(initial,c)
        for route in range(2):
            for (target,args),mask,values,m,env in observations:
                expected+=pack((target,*args,*([0]*(7-len(args))),mask,*values,mxcsr(env)))+snapshot(m)
            expected+=pack((0,len(observations),mxcsr(csr)))+snapshot(final)
    assert len(inputs)==512*656
    return bytes(inputs),bytes(expected)
