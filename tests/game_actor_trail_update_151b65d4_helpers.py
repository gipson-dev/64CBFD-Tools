"""Original twelve-word Euclidean distance helper on the exposed three-float array."""
from pathlib import Path
import hashlib,itertools,json,struct,sys
from tools.experiments import game_actor_trail_update_151b65d4_match as p
from tools.tests import game_actor_trail_update_151b65d4_models as g
from tools.tests import game_actor_trail_update_151b65d4_fp as fp
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
INPUT=0xb0000
class Helper(g.Machine):
    def record_call(self,t):raise AssertionError(('Unexpected helper dependency',hex(t)))
def main():
    rom=(p.R/'conker/conker.us.bin').read_bytes();off=g.HELPER-0x15000000+0x2d4b0;blob=rom[off:off+48];before=(p.B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(before,g.HELPER,48);assert before[at:at+48]==blob;words=struct.unpack('>12I',blob);seen=set();count=0
    for triple,rm in itertools.product(((g.bits(3.),g.bits(4.),0),(0,0,0),(g.bits(-2.),g.bits(1.),g.bits(7.)),(1,0x80000001,g.bits(.5)),(0x7f7fffff,g.bits(2.),g.bits(3.)),(0x7fc12345,g.bits(2.),g.bits(3.))),range(4)):
        c=g.Case(rm=rm);memory=g.fixture(c)
        for j,v in enumerate(triple):g.put(memory,INPUT+4*j,v)
        m=Helper(words,c,memory=memory,entry=g.HELPER,args=(INPUT,))
        csr=rm;ops=[]
        def calc(fn,a,b=0):
            nonlocal csr
            ops.append((fn,a,b,csr));v,csr=fp.calc(fn,a,b,csr);return v
        xx=calc(2,triple[0],triple[0]);yy=calc(2,triple[1],triple[1]);total=calc(0,xx,yy);zz=calc(2,triple[2],triple[2]);total=calc(0,total,zz);value=calc(4,total,0)
        m.run();assert m.memory==memory and m.f[0]==value and m.fcsr==csr and m.fp_ops==ops,(triple,rm,m.fp_ops,ops);assert m.r[29]==g.home(c)and m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:];seen|=m.visits;count+=1
    assert seen==set(range(g.HELPER,g.HELPER+48,4))
    row=dict(original_helper_words=12,original_helper_sha256=hashlib.sha256(blob).hexdigest(),original_and_frozen_linked_bytes_equal=True,cases=count,all_twelve_words_reached=True,three_array_members_and_source_unchanged=True,ordered_three_squares_two_adds_and_sqrt_and_status=True,all_four_rounding_modes=True,signed_zero_subnormal_overflow_and_NaN_backend_cases=True,masked_SSE_only=True,hardware_R4300_acceptance_claimed=False,extra_matching_credit=0,source_installed=False,matching_credit=0);(p.O/'helpers.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
