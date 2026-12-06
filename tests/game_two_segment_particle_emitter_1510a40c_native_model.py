"""Complete typed native wire for the independent guest-qualified contract."""
from tools.experiments.game_two_segment_particle_emitter_1510a40c_match import *
from tools.tests import game_two_segment_particle_emitter_1510a40c_models as g

def pack(values):
    values=list(values);return struct.pack('<%dI'%len(values),*[g.U(x)for x in values])
def convert(data,fields):
    b=bytearray(data)
    for at,n in fields:b[at:at+n]=b[at:at+n][::-1]
    return bytes(b)
def snapshot(m):
    out=b''.join(convert(bytes(m[a+i]for i in range(n)),fields)for a,n,fields in g.REGIONS)
    assert len(out)==g.PUBLIC_BYTES;return out
def retained(data):
    assert len(data)==164
    fields=tuple((i,4)for i in range(0,48,4))+tuple((48+i,n)for i,n in g.PARTICLE_FIELDS)+((160,4),)
    return convert(data,fields)
def mxcsr(csr):return 0x1f80|((0,3,2,1)[csr&3]<<13)|sum(1<<a for a,b in((5,2),(4,3),(3,4),(2,5),(0,6))if csr&(1<<b))
def wire():
    inputs=bytearray();expected=bytearray();cases=list(g.corpus())
    for c in cases:
        initial=g.fixture(c);inputs+=pack((c.seed,c.phase,c.rm,c.mutation,c.active,c.identity,c.matrix,c.initial_phase,c.base_rate,c.rate_range,c.time,mxcsr(g.initial_csr(c))))+snapshot(initial)
        final,observations,csr,_=g.reference(initial,c)
        for route in range(2):
            for(target,args),escaped,defined,data,m,env in observations:
                expected+=pack((target,*args,*([0]*(5-len(args))),escaped,defined))+retained(data)+pack((mxcsr(env),))+snapshot(m)
            expected+=pack((0,len(observations),mxcsr(csr)))+snapshot(final)
    assert len(inputs)==len(cases)*3224;return bytes(inputs),bytes(expected),len(cases)
