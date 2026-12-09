"""Execute all four complete original providers and the original source descriptor helper."""
from tools.experiments.game_sprite_draw_15169a48_match import *
import tools.tests.game_sprite_draw_15169a48_match_guest as g
from dataclasses import dataclass,replace
@dataclass(frozen=True)
class Case(g.Case):
    extra:int=-1
SELECT=0x15143044;DESCRIBE=0x15095060;BACKEND=0x150950d4
DESCRIPTOR=0x800d2c90;COMB_TABLE=0x800a4ba8;COMB_CACHE=0x800dd1be;MODE_CACHE=0x800dd218;BLEND_CACHE=0x800dd21c
IMAGES=0x81401000
ARITY=dict(g.ARITY,**{})|{SELECT:2,DESCRIBE:3,BACKEND:10}
def capture(name):
    rows=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));r=next(r for r in rows if r['function']==name)
    start,end=int(r['address'],0),int(r['end'],0)
    rom=(C/'conker.us.bin').read_bytes();blob=rom[start-0x15000000+0x2d4b0:end-0x15000000+0x2d4b0]
    p=O/(name+'-original-v28.bin');assert not p.exists();p.write_bytes(blob)
    return start,struct.unpack('>'+str(len(blob)//4)+'I',blob)
def fixture(c):
    m=g.fixture(c);p=g.input_address(c)
    for i in range(4096):m[COMB_TABLE+i]=(i*7+c.seed*11)&31
    for i in range(48):m[DESCRIPTOR-16+i]=(i*29+c.seed)&255
    for base,n in ((COMB_CACHE-4,12),(MODE_CACHE-4,16)):
        for i in range(n):m[base+i]=(i*17+c.seed)&255
    for i in range(-1024,1024):g.put(m,IMAGES+i*4,g.U(0x01000000+i*0x100))
    for src in (g.SOURCE0,g.SOURCE1):
        g.put(m,src,(IMAGES+(src-g.SOURCE0)) if not c.seed&1 else 0x01234560);g.put(m,src+6,32,2);g.put(m,src+8,24,2)
        m[src+4]=1;m[src+10]=2;m[src+11]=3
    for off,value in ((0x38,4096 if c.seed%4<2 else -4096),(0x3a,4096 if c.seed%8<4 else -4096),
        (0x3c,(0,16,32,64)[c.seed%4]),(0x3e,(0,12,24,48)[c.seed//4%4]),(0x34,32),(0x36,64),(0x26,(0,256,0xff00)[c.seed%3])):
        g.put(m,p+off,value,2)
    if c.gate:g.put(m,p+(0x38 if c.gate==1 else 0x3a),0,2)
    g.put(m,p+0x2c,g.F((-1.25,10.25,40.5)[c.seed%3]));g.put(m,p+0x30,g.F((-0.5,20.25,60.5)[c.seed%3]))
    if c.extra>=0:
        for off,value in ((0x38,-4096 if c.extra&1 else 4096),(0x3a,-4096 if c.extra&2 else 4096),(0x3c,48),(0x3e,36)):
            g.put(m,p+off,value,2)
        g.put(m,p+0x2c,g.F(-100.25));g.put(m,p+0x30,g.F(-100.5))
    m[p+0x47]=c.seed%8;m[p+0x46]=c.seed%28
    g.put(m,COMB_CACHE,(32767-m[p+0x47]) if c.seed%3==0 else 0,2)
    mode=g.TABLE+m[p+0x46]*8
    want=g.read(m,g.GLOBAL)|(0x100000 if m[p+0x48]==2 else 0)|0x2ca0
    g.put(m,MODE_CACHE,want if c.seed%4!=1 else 0xdeadbeef)
    g.put(m,BLEND_CACHE,(g.read(m,mode)|g.read(m,mode+4)|4) if c.seed%4 in (0,1) else 0x87654321)
    return m
def public(memory):return {p:v for p,v in memory.items() if not g.STACK-4096<=p<g.STACK+2048}
class Machine(g.Machine):
    def __init__(self,words,code,c):
        super().__init__(words,c,connected=code);self.memory=fixture(c);self.initial=dict(self.memory)
        self.direct=[];self.backend_calls=[];self.last_texture=None
    def record_call(self,target):
        assert target in ARITY,hex(target);args=tuple(map(g.U,self.arguments(ARITY[target])))
        self.calls.append((target,args));self.events.append(('CALL',target,args))
        if target==g.TEXTURE:self.last_texture=(args,self.r[31])
        if g.ENTRY<=self.r[31]<g.ENTRY+540:
            p=g.input_address(self.c);home=self.home
            if target==g.COMBINER:expected=(args[0],g.read(self.memory,p+0x47,1),home-9)
            elif target==g.TEXTURE:
                offset=(g.H(g.read(self.memory,p+0x34,2))*4)>>5 if g.read(self.memory,p+0x49,1)&2 else 0
                expected=tuple(map(g.U,(args[0],g.read(self.memory,p+0x14),0,0,256,1,offset,2,3)))
            elif target==g.RENDER:
                mode=g.TABLE+g.read(self.memory,p+0x46,1)*8
                expected=(args[0],g.read(self.memory,g.GLOBAL)|(0x100000 if g.read(self.memory,p+0x48,1)==2 else 0)|0x2ca0,
                    g.read(self.memory,mode)|g.read(self.memory,mode+4)|4,home-9)
            elif target==g.DRAW:
                raw=g.read(self.memory,p+0x49,1);flags=int(bool(raw&16))|int(bool(raw&4))*2|int(bool(raw&8))*4
                expected=tuple(map(g.U,(args[0],g.read(self.memory,p+0x10),g.F(float(g.H(g.read(self.memory,p+0x38,2)))),
                    g.F(float(g.H(g.read(self.memory,p+0x3a,2)))),g.read(self.memory,p+0x2c),g.read(self.memory,p+0x30),
                    g.read(self.memory,p+0x3c,2),g.read(self.memory,p+0x3e,2),flags,
                    g.H(g.read(self.memory,p+0x34,2)),g.H(g.read(self.memory,p+0x36,2)),g.H(g.read(self.memory,p+0x26,2))>>8)))
            else:raise AssertionError(('Unexpected root call',hex(target)))
            assert args==expected,('Root original-provider arguments',hex(target),args,expected)
            self.direct.append((target,args))
        if target==BACKEND:
            t,parent=self.last_texture
            expected=(t[0],DESCRIPTOR,t[4],t[5],0,t[6],t[7],256,256,t[8])
            assert args==expected,('Original texture wrapper arguments',args,expected)
            source=t[1];value=g.read(self.memory,source);value=g.read(self.memory,value+g.H(t[2]>>8)*4) if value>=0x10000000 else value
            assert g.read(self.memory,DESCRIPTOR)==value
            for dst,src,n in ((4,6,2),(6,8,2),(8,10,1),(9,11,1),(10,4,1)):
                assert g.read(self.memory,DESCRIPTOR+dst,n)==g.read(self.memory,source+src,n)
            self.backend_calls.append((args,g.data(self.memory,DESCRIPTOR,12)))
    def hook(self,target):
        assert target==BACKEND,hex(target);a=self.calls[-1][1]
        # The lower tile encoder is the single bounded graphics service.
        g.put(self.memory,a[0],0xa1000000|len(self.backend_calls));g.put(self.memory,a[0]+4,g.read(self.memory,DESCRIPTOR))
        if self.c.mutation&2 and g.ENTRY<=self.last_texture[1]<g.ENTRY+540:
            p=g.input_address(self.c);self.memory[p+0x49]^=0x3c
            self.memory[p+0x48]=2;self.memory[p+0x46]=(self.memory[p+0x46]+3)%28
            g.put(self.memory,g.GLOBAL,g.read(self.memory,g.GLOBAL)^0xdead2ca0)
        for i in range(4):self.put(self.r[29]+i*4,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=g.U(0xa5000000+reg+self.c.seed*0x10000)
        self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=a[0]+8
        self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
    def execute(self,w):
        # The complete primitive uses defined truncations after bounded divisions.
        if w>>26==17 and w>>21&31==16 and w&63==13:
            from tools.tests.game_animation_timeline_oracle import floating
            import math
            value=floating(self.f[w>>11&31]);assert math.isfinite(value) and -2147483648<=value<2147483648
        super().execute(w)
def state(m):return public(m.memory),m.r,m.f,m.calls,m.backend_calls,m.direct,m.hi,m.lo
def main():
    dest=O/'connected-v28.json';assert not dest.exists()
    assert hashlib.sha256((C/'conker.us.bin').read_bytes()).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    code={};bodies={}
    for name in ('func_1513F4E4','func_15094F70','func_15142FBC','func_1509629C','func_15143044','func_15095060'):
        at,words=capture(name);bodies[name]=(at,words);code.update({at+i*4:w for i,w in enumerate(words)})
    programs=g.streams();cases=[Case(seed=seed,flags=seed%64,mutation=seed//16%4,index=seed%28) for seed in range(64)]
    cases += [Case(seed=i,flags=63,gate=gate) for i in range(3) for gate in (1,2)]
    cases += [Case(seed=i,flags=0x10|(4 if i&4 else 0)|(8 if i&8 else 0),extra=i,index=i) for i in range(16)]
    coverage=set();backend=0;rendered=False
    for c in cases:
        models=[]
        for words in programs:
            m=Machine(words,code,c).run()
            assert m.r[16:24]==m.before[16:24] and m.r[28:31]==m.before[28:31] and m.f[20:]==m.before_f[20:]
            assert g.OUTPUT<=m.r[2]<=g.OUTPUT+2032
            coverage|=m.visits;models.append(m)
        assert state(models[0])==state(models[1])==state(models[2]),c
        assert g.state(models[0])==g.state(models[2])
        backend+=len(models[0].backend_calls)
        rendered |= any(g.read(models[0].memory,g.OUTPUT+i*8)>>24==0xe4 for i in range((models[0].r[2]-g.OUTPUT)//8))
    assert backend and rendered
    result=dict(passed=True,cases=len(cases),executions=len(cases)*3,original_lower_tile_encoder_calls=backend,
        complete_original_four_providers_executed=True,complete_original_selector_and_source_descriptor_helper_executed=True,
        complete_root_arguments_and_nested_texture_descriptors_independently_checked=True,
        actual_primitive_texture_rectangle_commands_emitted=True,
        public_memory_full_arguments_saved_GP_FP_and_final_cursors_equal=True,
        helper_words={n:len(w) for n,(at,w) in bodies.items()},
        unvisited_helper_indices={n:[i for i in range(len(w)) if at+i*4 not in coverage] for n,(at,w) in bodies.items()},
        only_lower_tile_encoder_150950D4_is_bounded=True,finite_safe_connected_division_and_texture_extent_domain=True,
        no_full_transitive_graphics_or_gameplay_acceptance_claim=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
