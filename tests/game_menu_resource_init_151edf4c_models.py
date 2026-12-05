"""Independent thirty-resource, display-list and byte-color reference."""
from pathlib import Path
from dataclasses import dataclass
import json,struct,sys
from tools.experiments import game_menu_resource_init_151edf4c_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=p.ENTRY;ALLOC=p.SYMBOLS['allocate_memory'];LOAD=p.SYMBOLS['func_1502B6BC'];TEXTURE=p.SYMBOLS['func_1510CE60'];ARITY={ALLOC:4,LOAD:6,TEXTURE:5};U=lambda n:n&0xffffffff
TABLE=p.SYMBOLS['D_80090138'];BASE=p.SYMBOLS['D_800E0C7C'];FLAGS=tuple(p.SYMBOLS['D_800E0C8'+str(i)]for i in range(5));OWNERS=(0x80030000,0x80032000);TABLES=tuple(a+64 for a in OWNERS);RESOURCES=tuple(0x80050000+0x1000*i for i in range(30));REGIONS=((TABLE,4),(BASE,4),*((a,1)for a in FLAGS),*((a,424)for a in OWNERS),*((a,2048)for a in RESOURCES));OBS_BYTES=861
@dataclass(frozen=True)
class Case:
    failure:int=0;pattern:int=0;effects:int=0;alias:int=0;phase:int=0;seed:int=0
def fixture(c):
    m={STACK+c.phase+j:(j*17+c.seed*13+165)&255 for j in range(-2048,256)}
    for a,n in REGIONS:m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    put(m,TABLE,TABLES[1]);put(m,BASE,OWNERS[1])
    for group,owner in enumerate(OWNERS):
        for i,r in enumerate(RESOURCES):put(m,owner+64+12*i,r+0x100+0x100*group);put(m,owner+68+12*i,0);put(m,owner+72+12*i,0x5a000000+i)
    for i,r in enumerate(RESOURCES):
        put(m,r,r+0x100)
        for group in range(2):
            source=r+0x100+0x100*group;ops=[1]+list((0xfc,0xef,0xd9,0xfd,0x01 if c.pattern==5 and c.alias!=2 else 0xe7)[(j+c.pattern+group)%5]for j in range(5))+[0xdf]
            for j,op in enumerate(ops):
                first=(op<<24)|0x130001|((c.seed+i+j)&255);second=U((r+0x400 if c.alias==0 else OWNERS[0]if c.alias==1 else source-8)-r)if op==1 else 0xa5000000|i*256|j;put(m,source+8*j,first);put(m,source+8*j+4,second)
    return m
def public(m):return{a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def observation(m):return b''.join(read(m,a).to_bytes(4,'big')for a in(TABLE,BASE))+bytes(m[a]for a in FLAGS)+bytes(m[a+j]for a in OWNERS for j in range(424))
def effect(m,c,t,i,args):
    if t==LOAD:
        if c.effects&1:put(m,TABLE,TABLES[(i+c.seed)&1])
        if c.effects&8:put(m,RESOURCES[i],RESOURCES[i]+0x100+0x100*((i+c.seed)&1))
    if t==TEXTURE:
        put(m,args[4],0xa5100000+i)
        if c.effects&2:put(m,TABLE,TABLES[(i+c.seed+1)&1])
        if c.effects&4:
            put(m,BASE,OWNERS[1])
            for a in FLAGS:m[a]^=0x63
            put(m,args[0]+8,read(m,args[0]+8)^0x8000)
def reference(c,memory=None):
    m=fixture(c)if memory is None else dict(memory);calls=[];observations=[];index=0
    def call(t,args):
        args=tuple(map(U,args));calls.append((t,args));observations.append(observation(m));effect(m,c,t,index,args)
        return 0 if t==ALLOC and c.failure else OWNERS[0]if t==ALLOC else RESOURCES[index]if t==LOAD else(c.seed&1)
    put(m,TABLE,0);answer=call(ALLOC,(424,1,0,0));put(m,BASE,answer)
    if answer:
        put(m,TABLE,answer+64)
        for index in range(30):
            resource=call(LOAD,(0,1,0,2,9,453+index));put(m,read(m,TABLE)+12*index+4,resource);put(m,read(m,TABLE)+12*index,read(m,resource));table=read(m,TABLE);call(TEXTURE,(read(m,table+12*index),0,1,62,table+12*index+8));command=read(m,read(m,TABLE)+12*index)
            while True:
                opcode=read(m,command)>>24
                if opcode==1:
                    put(m,command+4,U(read(m,command+4)+resource));vertex=read(m,command+4)|0x80000000
                    for offset,value in((12,0),(13,0),(14,0),(15,255),(28,0),(29,0),(30,0),(31,255)):m[U(vertex+offset)]=value
                if opcode==252:put(m,command,0xfc127e05);put(m,command+4,0xfffff3f8)
                if opcode==239:word=read(m,command);put(m,command+4,0x0f0a4000);put(m,command,word|0x100000)
                command=U(command+8)
                if opcode==223:break
        for a in FLAGS[:4]:m[a]=0
        m[read(m,BASE)]=0;m[read(m,BASE)+32]=0;m[FLAGS[4]]=0
    return dict(memory=public(m),calls=calls,observations=observations)
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None):
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=(),connected=connected);self.c=c;self.index=0;self.observations=[];self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:];self.fcsr=0
    def record_call(self,t):
        assert t in ARITY,hex(t);args=tuple(map(U,self.arguments(ARITY[t])));self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(observation(self.memory))
    def hook(self,t):
        args=self.calls[-1][1]
        if t==LOAD:self.index=args[5]-453
        effect(self.memory,self.c,t,self.index,args);value=0 if t==ALLOC and self.c.failure else OWNERS[0]if t==ALLOC else RESOURCES[self.index]if t==LOAD else(self.c.seed&1)
        for j in range(max(4,ARITY[t])):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
    def observable(self):return dict(memory=public(self.memory),calls=self.calls,observations=self.observations)
    def preserved(self):return all(self.r[j]==self.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.initial_fpr[20:]
def corpus(native=False):
    yield Case(failure=1);yield Case(failure=1,seed=31,phase=8,effects=15)
    for pattern in range(6):
        for effects in(0,3,12,15):
            for alias in range(2 if native else 3):
                seed=pattern*12+effects+alias;yield Case(pattern=pattern,effects=effects,alias=alias,seed=seed,phase=8*(seed&1))
def streams():
    out=[struct.unpack('>142I',(p.O/'original-target.bin').read_bytes())]
    for file in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/file,p.FN);out.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(out)
def main():
    programs=streams();seen=[set(),set(),set()];count=0
    for c in corpus():
        want=reference(c);ms=[Machine(w,c).run()for w in programs]
        for i,q in enumerate(ms):
            got=q.observable();keys=[k for k,v in got.items()if v!=want[k]];delta=[(hex(a),v,want['memory'].get(a))for a,v in got['memory'].items()if v!=want['memory'].get(a)][:10];assert not keys and q.preserved(),(c,i,keys,delta);seen[i]|={a for a in q.visits if ENTRY<=a<ENTRY+568}
        a,b=ms[0],ms[2];assert(a.memory,a.r,a.f,a.hi,a.lo,a.trace,a.calls,a.observations)==(b.memory,b.r,b.f,b.hi,b.lo,b.trace,b.calls,b.observations);count+=1
    assert[len(v)for v in seen]==[142,142,142]
    row=dict(cases=count,executions=count*3,all_142_words_in_all_streams=True,exact_30_resource_loop_and_61_success_calls=True,live_table_and_owner_mutations_and_resource_header_updates=True,vertex_header_and_guest_command_word_color_aliases=True,all_public_memory_call_words_and_two_owners_observed_equal=True,void_ABI_and_saved_registers_qualified=True,normalized_every_physical_state_and_access_equal=True,allocation_loader_and_texture_services_typed_opaque=True,whole_callee_hardware_or_gameplay_execution_claimed=False,source_installed=False,matching_credit=0);(p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
