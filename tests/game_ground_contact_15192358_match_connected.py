"""Run the original 18/25-word RNGs and 34-word direction helper, contract trig."""
from tools.tests.game_ground_contact_15192358_match_guest import *
import tools.tests.game_ground_contact_15192358_match_guest as g
from tools.tests.test_game_random_selector_outputs_match import next_seed,SEEDS
SEED=0x800885b0;UNIT=0x8009f740;COS=SYMBOLS['cosf'];SIN=SYMBOLS['sinf']
def chain(c):
    v=SEEDS[c.seed%len(SEEDS)];values=[]
    for i in range(6):v=next_seed(v);values.append(v)
    return values
def connected_result(c,t,n):
    if t==RANDF:return mul(bits(float(chain(c)[n-1]&65535)),0x37800080)
    if t==RNG:return chain(c)[3+n]&0xffffffff
    return 0xdeadbeef
def trig(t,value):return FLOATS[((value^(value>>13)^(t>>2))%8)+1]
def connected_direction(c):
    x=[connected_result(c,RANDF,i) for i in(1,2,3)]
    a=mul(x[0],CONSTANTS[2]);b=mul(add(mul(x[1],0x447a0000),CONSTANTS[3]),CONSTANTS[1]);radius=mul(add(mul(x[2],CONSTANTS[4]),CONSTANTS[5]),CONSTANTS[1])
    flat=mul(radius,trig(COS,b));return mul(flat,trig(SIN,a)),mul(radius^0x80000000,trig(SIN,b)),mul(flat,trig(COS,a))
# Reuse the established instruction implementation, extending the owned range to both entries.
p=TOOLROOT/'tests/game_actor_trail_player_effect_15194810_connected.py';tree=ast.parse(p.read_text())
node=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Connected')
method=next(n for n in node.body if isinstance(n,ast.FunctionDef) and n.name=='execute')
s=ast.get_source_segment(p.read_text(),method).replace('g.RNG<=self.current_pc<g.RNG+72','RNG<=self.current_pc<RNG+72 or RANDF<=self.current_pc<RANDF+100')
exec(compile('class Instructions(Machine):\n'+''.join(' '+line+'\n' for line in s.splitlines()),'<qualified-owned-64-bit-RNG-instructions>','exec'))
class Connected(Instructions):
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==7:
            self.dispatched_word=w;self.f[w>>6&31]=self.f[w>>11&31]^0x80000000;self.r[0]=0
        else:super().execute(w)
    def __init__(self,words,c,raw=False):
        code={}
        for name,entry,n in(('func_150ADA20',RNG,18),('func_150ADA68',RANDF,25),('func_151436B4',DIRECTION,34)):
            blob=(O/(name+'-original-v3.bin')).read_bytes();assert len(blob)==n*4;code.update(zip(range(entry,entry+4*n,4),struct.unpack('>'+str(n)+'I',blob)))
        super().__init__(words,c,connected=code,raw=raw);put(self.memory,SEED,SEEDS[c.seed%len(SEEDS)],8);put(self.memory,UNIT,0x37800080);self.initial=dict(self.memory);self.trig_calls=[]
    def record_call(self,t):
        if t in(COS,SIN):self.trig_calls.append((t,self.f[12]));return
        super().record_call(t)
    def hook(self,t):
        if t not in(COS,SIN):return super().hook(t)
        value=trig(t,self.f[12])
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.f[0]=value;self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
def main():
    dest=O/'connected-v20.json';assert not dest.exists();g.result=connected_result;g.direction=connected_direction
    programs=streams();seen=set();cases=0
    for seed in range(len(SEEDS)):
        for gate in(0xbf800000,0x3f800000):
            for phase in(0,8):
                c=Case(seed,y=gate,phase=phase);expected=reference(fixture(c),c);models=[]
                for j,w in enumerate(programs):
                    m=Connected(w,c,raw=j==1).run();m.verify(expected);models.append(m);seen|=m.visits
                    assert read(m.memory,SEED,8)==(chain(c)[5] if expected[3]==0 else SEEDS[seed])
                    assert len(m.trig_calls)==(4 if expected[3]==0 else 0)
                assert state(models[0])==state(models[2]);cases+=1
    for entry,n in((RNG,18),(RANDF,25),(DIRECTION,34)):assert {entry+4*i for i in range(n)}<=seen
    report=dict(passed=True,cases=cases,executions=cases*3,original_integer_RNG_words=18,original_float_RNG_words=25,original_direction_words=34,
        all_77_helper_words_visited=True,all_64_seed_bits_and_six_transitions_qualified=True,remaining_trig_burst_trail_are_explicit_contracts=True,
        original_normalized_complete_state_equal=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
