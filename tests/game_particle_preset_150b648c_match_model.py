"""Independent packet reference with both original angle helpers connected."""
from tools.experiments.game_particle_preset_150b648c_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
ENTRY=0x150B648C;ANGLE=0x151423D8;DIRECTION=0x15143794;CREATE=0x150B3F5C
POOL=0x8009FC3C;POOL_SIZE=0xC40;TABLE=0x8009A220;OUTPUT=0x50020
U=lambda n:n&0xFFFFFFFF
signed16=lambda n:((n&65535)^32768)-32768
PADDING=(17,18,19,29,30,31,37,57,58,59)
@dataclass(frozen=True)
class Case:
    preset:int=0
    seed:int=0
    phase:int=0
    mode:int=0
    pattern:int=0
    stack:int=STACK
def mul(a,b):return bits(floating(a)*floating(b))
def sub(a,b):return bits(floating(a)-floating(b))
def blob(m,p,n):return bytes(m[p+i]for i in range(n))
def fixture(c):
    m={c.stack+i:(i*17+c.seed*13+0xA5)&255 for i in range(-0x500,0x500)}
    for p,n in((POOL,POOL_SIZE),(TABLE,260),(OUTPUT-16,128)):
        m.update({p+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for i in range(0,POOL_SIZE,4):put(m,POOL+i,bits(((i//4+c.seed*3)%257-128)/8.0))
    frozen=struct.unpack('>65I',(O/'original-angle-table-v12.bin').read_bytes())
    for i in range(65):
        value=frozen[i]if c.pattern==0 else bits(((i+c.seed*5)%129-64)/64.0)
        put(m,TABLE+4*i,value)
    for i in range(256):put(m,0x8009FC8E+4*i,(0,1,0x7FFF,0x8000,0xFFFF,63)[(i+c.seed)%6],2)
    for a,v in((0x8009FCCC,17.25+c.seed/32.0),(0x8009FCD0,-3.5),(0x8009FCD4,31.25-c.seed/64.0),(0x8009FCD8,1.25),(0x8009FCDC,.5),(0x8009FCE0,-.125),(0x8009FCE4,2.5)):put(m,a,bits(v))
    return m
def wire(m,c,native=False):
    out=bytearray(blob(m,OUTPUT-16,128))
    if native:
        for i in PADDING:out[16+i]=0
    return blob(m,POOL,POOL_SIZE)+blob(m,TABLE,260)+bytes(out)
def effect(m,c,packet,position,count):
    for i,b in enumerate(packet+position):m[OUTPUT+i]=b
    put(m,OUTPUT+76,U(count));put(m,OUTPUT+80,c.mode)
    if c.mode==2:put(m,0x8009FCCC,bits(37.25));put(m,TABLE+22*4,bits(-.75))
    return OUTPUT if c.mode else 0
def reference(initial,c):
    m=dict(initial);calls=[];home=c.stack+c.phase-112;p=home+0x30;q=home+0x24;packet=bytearray(blob(m,p,64));preset=c.preset&255
    def store(off,v,n=4):packet[off:off+n]=(v&((1<<(8*n))-1)).to_bytes(n,'big')
    def angle(value):
        value&=255;calls.append((ANGLE,(value,)));index=64-(value&63)if value&64 else value&63;v=read(m,TABLE+4*index)
        return v if value&192 in(0,192)else v^0x80000000
    if preset==0:
        store(0,mul(angle(170),bits(10.)));store(4,bits(3.));store(8,mul(angle(234),bits(10.)))
        x=sub(read(m,0x8009FCCC),mul(angle(170),bits(150.)));y=read(m,0x8009FCD0);z=sub(read(m,0x8009FCD4),mul(angle(234),bits(150.)));position=b''.join(v.to_bytes(4,'big')for v in(x,y,z))
    else:
        heading,pitch=(-69,28)if preset==1 else(24,15);radius=0x41159999;calls.append((DIRECTION,(U(heading),pitch,radius,p)))
        a,b,d,e=angle(heading),angle(heading-64),angle(pitch),angle(pitch-64);r=mul(radius,d)
        for off,v in((0,mul(r,b)),(4,mul(radius^0x80000000,e)),(8,mul(r,a))):store(off,v)
        position=blob(m,POOL+preset*12,12)
    for off,at in((12,0x8009FC60+preset*4),(20,0x8009FCD8),(24,0x8009FCDC),(32,0x8009FCE0),(40,0x8009FC6C+preset*4),(44,0x8009FC78+preset*4),(60,0x8009FCE4)):store(off,read(m,at))
    for off,v in((16,4),(28,6),(36,128),(48,2),(49,5),(50,5),(51,0x33),(52,3),(53,0x55),(56,0)):store(off,v,1)
    store(38,255,2);store(54,read(m,0x8009FC84+preset*2,2),2);count=signed16(read(m,0x8009FC8E+preset*4,2));calls.append((CREATE,(p,q,U(count))));snapshot=(bytes(packet),position,U(count));value=effect(m,c,*snapshot)
    return m,calls,snapshot,value
@lru_cache(maxsize=1)
def helper_code():
    report=json.loads((O/'interface-v12.json').read_bytes());code={}
    for name in('func_151423D8','func_15143794'):
        pin=report['helpers'][name];p=O/('original-helper-'+name+'-v12.bin');assert sha(p)==pin['SHA256'];entry=int(pin['VA'],0);code.update(zip(range(entry,entry+pin['words']*4,4),struct.unpack('>%dI'%pin['words'],p.read_bytes())))
    return code
class Oracle(FactoryOracle):
    def __init__(self,words,c,initial=None):
        super().__init__(words,fixture(c)if initial is None else initial,c,entry=ENTRY,s={},arguments=(U(c.preset),),connected=helper_code())
        self.r[29]=U(c.stack+c.phase);self.before=self.r[:];self.before_f=self.f[:];self.snapshots=[]
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==7:
            self.f[w>>6&31]=self.f[w>>11&31]^0x80000000
            return
        super().execute(w)
    def record_call(self,t):
        assert t in(ANGLE,DIRECTION,CREATE),hex(t)
        a=tuple(self.arguments(1 if t==ANGLE else 4 if t==DIRECTION else 3));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==CREATE:self.snapshots.append((blob(self.memory,a[0],64),blob(self.memory,a[1],12),a[2]))
    def hook(self,t):
        assert t==CREATE,('Unexpected opaque helper',hex(t));value=effect(self.memory,self.case,*self.snapshots[-1])
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=U(value)
def state(m):return(m.r,m.f,m.memory,m.trace,m.calls,m.events,m.snapshots,m.hi,m.lo,m.condition,m.current_pc,m.delay_of)
def compare(words,c,initial=None):
    initial=fixture(c)if initial is None else initial;want,calls,snapshot,value=reference(initial,c);m=Oracle(words,c,initial);m.run()
    assert m.calls==calls,(c,'ordered arguments',m.calls,calls)
    assert m.snapshots==[snapshot],(c,'all64 source bytes, position, signed count',m.snapshots,[snapshot])
    assert wire(m.memory,c)==wire(want,c),(c,'complete public memory')
    assert m.r[2]==value and all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:],(c,'saved ABI and incidental last creator result')
    return m
def cases():
    rows=[]
    for preset,phase,pattern in itertools.product(range(256),(0,8),(0,1)):
        n=len(rows);rows.append(Case(preset|((0,0x7FFFFF00,0x80000000,0xFFFFFF00)[n%4]),n,phase,n%3,pattern))
    for preset,seed,phase,mode in itertools.product(range(3),range(64),(0,8),range(3)):
        n=len(rows);rows.append(Case(preset,n,phase,mode,seed&1))
    return rows
def main():
    dest=O/'model-v13.json';assert not dest.exists()and json.loads((O/'interface-v12.json').read_bytes())['passed'];truth=struct.unpack('>148I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v11-owner.o',FN),SYMBOLS));assert truth==raw
    rows=cases();visited=set();native=0
    for i,c in enumerate(rows):
        a=compare(truth,c);b=compare(raw,c);assert state(a)==state(b);visited.update(a.visits);native+=(c.preset&255)<3
        if i%500==0:print(json.dumps(dict(stage='packet_model',completed_cases=i)),flush=True)
    assert set(range(ENTRY,ENTRY+592,4))<=visited
    controls=[]
    for name,word,new,c in(('input-byte-mask',0x309000FF,0x3090007F,Case(preset=129)),('four-byte-count-stride',0x84C6FC8E,0x84C6FC8C,Case(preset=1)),('header-byte',0x24080004,0x24080005,Case()),('direction-radius',0x34C69999,0x34C69998,Case(preset=1))):
        assert truth.count(word)>=1;bad=list(truth);index=bad.index(word);bad[index]=new;assert ENTRY+index*4 in compare(truth,c).visits
        try:compare(tuple(bad),c)
        except(AssertionError,KeyError):pass
        else:raise AssertionError(('Ineffective negative',name))
        controls.append(dict(name=name,index=index,actually_visited=True))
    row=dict(passed=True,cases=len(rows),runs=2*len(rows),all256_presets_and_high_incoming_word_bits=True,both_stack_phases=True,complete_source_snapshot_bytes=64,position_bytes=12,uninitialized_source_padding_bytes=list(PADDING),native_padding_values_explicitly_excluded=True,wire_bytes=POOL_SIZE+260+128,defined_native_domain_cases=native,native_valid_presets=[0,1,2],all148_root_words_visited=True,original_root_words_visited=148,actual_original_angle27_and_direction40_helpers_connected=True,only_creator_is_bounded_service=True,creator_return_null_nonnull_and_late_global_mutation_modes=True,all_raw_original_GP_FP_RAM_traces_and_call_states_literal_equal=True,effective_controls=controls,hardware_full_parent_transitive_creator_or_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
