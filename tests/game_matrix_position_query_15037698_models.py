"""Private algorithm check; deliberately exposes, and does not credit, home drift."""
from pathlib import Path
import itertools, json, struct, sys
from tools.experiments import game_matrix_position_query_15037698_match as p
R,O=p.R,p.O
from tools.tests import game_angle_pair_15038468_reference as old
from tools.tests import game_actor_corner_quad_1506e2cc_fp32 as fp
def prepare_fp():
    fp.O=O/'fp-reference';fp.O.mkdir(exist_ok=True);fp.target_packet.TOOLROOT=p.TOOLROOT;old.fp32.operation=fp.operation;old.fp32.update_fcsr=fp.update_fcsr
from tools.tests.test_game_point_transform_match import put,read
ENTRY=p.ENTRY;LEAF=0x15038468;TABLE=0x800cc4a4;MATRIX=0x60000;RESULT=0x70000
bits=fp.bits;U=lambda x:x&0xffffffff
class Query(old.Oracle):
    def record_call(self,t):
        assert t==LEAF
        actual=tuple(map(U,self.arguments(6)));self.calls.append((t,actual));self.events.append(('CALL',t,actual));self.outputs=actual[:2]
    def hook(self,t):
        assert t==LEAF
        put(self.memory,self.outputs[0],self.c.first);put(self.memory,self.outputs[1],self.c.second)
        for i in range(4):put(self.memory,self.r[29]+4*i,0xb5000000+i)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0x3f000000+i for i in range(20)];self.hi=0xabcdef01;self.lo=0x12345678

def calculate(c,source,basis):
    op=lambda fn,a,b:fp.operation(a,b,fn,c.fcsr&3)[0]
    d=[op(1,a,source[12+i])for i,a in enumerate((c.x,c.y,c.z))]
    return tuple(op(0,op(2,basis[4*i+2],d[2]),op(0,op(2,d[0],basis[4*i]),op(2,d[1],basis[4*i+1])))for i in range(3))
