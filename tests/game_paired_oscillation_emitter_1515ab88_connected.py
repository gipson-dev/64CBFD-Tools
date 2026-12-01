"""Execute original RNG, record factory, copy and registered dispatcher code."""
import itertools,json,struct
from tools.experiments import game_paired_oscillation_emitter_1515ab88_compile as r
from tools.experiments import game_paired_oscillation_emitter_1515ab88_packet as target_packet
from tools.tests import game_paired_oscillation_emitter_1515ab88_guest as g
from tools.tests.test_game_random_selector_outputs_match import SEEDS,next_seed
CALLER=0x15149264;TABLE=0x8008A4E8;ALLOC=0x15167A68;SEED=0x800885B0;SCALE=0x8009F740
def helpers():
    code={}
    for fn,va,n in(('func_150ADA20',g.RNG,18),('func_150ADA68',g.RF,25),('func_15130280',g.FACTORY,61),('memcpy',g.COPY,11)):
        blob=(r.O/('original-'+fn+'.bin')).read_bytes();assert len(blob)==n*4;code.update(zip(range(va,va+n*4,4),struct.unpack('>'+str(n)+'I',blob)))
    return code
class Connected(g.Oracle):
    def __init__(self,words,m,c,code,entry):
        self.ni=self.nf=self.allocs=0;self.packets=[];self.payloads=[];self.copies=[]
        g.FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=code,arguments=(g.STATE,))
        self.before_r=self.r[:];self.before_f=self.f[:]
    def record_call(self,t):
        if t in(g.ENTRY,ALLOC):self.calls.append((t,tuple(v&0xFFFFFFFF for v in self.arguments(1 if t==g.ENTRY else 6))));return
        if t==g.COPY:
            a=tuple(v&0xFFFFFFFF for v in self.arguments(3));self.calls.append((t,a));self.copies.append(a)
            if a[2]==40:self.payloads.append(g.data(self.memory,a[1],40))
            else:assert a[2]==112 and g.data(self.memory,a[1],112)==self.packets[-1]
            return
        super().record_call(t)
        if t==g.FACTORY:self.allocs+=1
    def hook(self,t):
        a=self.calls[-1][1];assert t==ALLOC
        assert a==(0x47,self.memory[g.STATE+1],208,1,self.memory[g.STATE+0xC],1),a
        value=0 if self.case.failures>>(self.allocs-1)&1 else g.OUTPUT+(self.allocs-1)*256
        for i in range(6):self.put(self.r[29]+i*4,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=value
def run(c,images,caller=False,bad_table=False):
    initial=g.fixture(c);home=g.STACK+c.phase;g.put(initial,SEED,c.seed,8);g.put(initial,SCALE,g.bits(1./65535.))
    if caller:
        initial[g.STATE+0xD]=0;initial[g.STATE+0x10]=255;initial[g.STATE+0x11]=63;g.put(initial,g.STATE+0xE,10,2)
        g.put(initial,TABLE+63*4,g.ENTRY+(4 if bad_table else 0))
    machines=[];visited=set()
    for label,words in images:
        code=helpers();entry=g.ENTRY
        if caller:
            code.update(zip(range(g.ENTRY,g.ENTRY+len(words)*4,4),words));words=struct.unpack('>45I',(r.O/'original-func_15149264.bin').read_bytes());entry=CALLER
        m=Connected(words,initial,c,code,entry).run();machines.append(m);visited|=m.visits&set(code)
        assert all(m.r[i]==m.before_r[i]for i in(*range(16,24),30))and m.f[20:]==m.before_f[20:]and m.r[29]==home
        if caller:assert (g.ENTRY,(g.STATE,))in m.calls
        expected=c.seed
        for _ in range(1+13*m.allocs):expected=next_seed(expected)
        assert g.get(m.memory,SEED,8)==expected
        assert len([a for t,a in m.calls if t==g.RNG])==7*m.allocs
        assert len([a for t,a in m.calls if t==g.RF])==1+6*m.allocs
        assert [a[2]for a in m.copies]==[n for i in range(m.allocs)if not c.failures>>i&1 for n in(112,40)]
    common=lambda m:(m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.packets,m.payloads)
    assert all(common(m)==common(machines[0])for m in machines[1:]),c
    return len(visited)
def main():
    target_packet.prepare()
    assert int.from_bytes((r.R/'conker/conker.us.bin').read_bytes()[0x22F0A4:0x22F0A8],'big')==g.ENTRY
    images=[('original',g.truth()),('raw',g.load()),('generic',g.load('selected-generic')),('generated',g.load('selected-generated'))]
    direct=caller_count=coverage=0
    for seed,failures,phase,accumulator in itertools.product(SEEDS,(0,0xFF),(0,8),(.5,2.5)):
        c=g.Case(accumulator=accumulator,seed=seed,failures=failures,phase=phase)
        for caller in(False,True):
            coverage=max(coverage,run(c,images,caller));direct+=4 if not caller else 0;caller_count+=4 if caller else 0
    controls=[]
    try:run(g.Case(seed=1),[('bad-registration',g.truth())],True,True)
    except(AssertionError,KeyError,TypeError):controls.append('wrong-registered-entry')
    else:raise AssertionError('Ineffective registration control')
    q=dict(original_helper_executions=direct,original_dispatcher_and_helper_executions=caller_count,connected_helper_words=len(helpers()),
      original_dispatcher_words=45,registered_table='D_8008A4E8[63]',largest_covered_helper_and_emitter_word_set=coverage,
      only_allocator_leaf_bounded=True,original_RNG_factory_and_copy_executed=True,
      complete_guest_memory_registers_and_calls_equal=True,all112_request_and40_payload_bytes_checked=True,
      one_plus13_seed_advances_per_emission=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-connected-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
