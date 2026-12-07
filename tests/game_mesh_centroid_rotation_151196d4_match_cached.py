"""Same guest contracts with each immutable provider image read once."""
import hashlib,json,struct
import tools.tests.game_mesh_centroid_rotation_151196d4_match_guest as g
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
PROVIDERS=((1,g.PROP,'func_151194D4'),(2,g.SINE,'func_15048A40'),(2,g.COS,'func_150489B0'),(4,g.ANGLE,'func_150484A0'))
PINS=json.loads((g.O/'interfaces-graph-v4.json').read_bytes())['windows']
IMAGES={name:(g.O/'interfaces-v4'/(name+'.bin')).read_bytes()for _,_,name in PROVIDERS}
for name,data in IMAGES.items():assert hashlib.sha256(data).hexdigest()==PINS[name]['sha256']
def connected(c,extra=None):
    code=dict(extra or{})
    for flag,t,name in PROVIDERS:
        if c.mode&flag:
            data=IMAGES[name];code.update(zip(range(t,t+len(data),4),struct.unpack('>'+str(len(data)//4)+'I',data)))
    return code
class Machine(g.Machine):
    def __init__(self,words,c,memory=None,entry=g.ENTRY,extra=None):
        self.c=c;self.counts={};self.angle_base=g.VERTS;self.observations=[]
        FactoryOracle.__init__(self,words,g.fixture(c)if memory is None else memory,c,entry=entry,s=g.SYMBOLS,arguments=(g.MESH,),connected=connected(c,extra));self.saved_f=self.f[20:].copy()
    def hook(self,t):
        super().hook(t)
        if self.c.mutation&16:
            for i in range(4):g.put(self.memory,g.STACK+self.c.phase+4*i,0xc5000000+i)
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.observations,m.trace)
