"""Independent allocation/cleanup and streaming word-copy model; real identity helper."""
from pathlib import Path
from dataclasses import dataclass,replace
import json,struct,sys
from tools.experiments import game_display_list_resource_151ed90c_match as p
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=p.ENTRY;ALLOC=p.SYMBOLS['allocate_memory'];PARSE=p.SYMBOLS['func_1503F62C'];FREE=p.SYMBOLS['func_10004074'];IDENT=p.SYMBOLS['guMtxIdentF'];UPDATE=p.SYMBOLS['func_1503F5B8'];ARITY={ALLOC:4,PARSE:7,FREE:1,IDENT:1,UPDATE:6}
OWNER=0x50000;NODE=0x52000;TABLES=(0x54000,0x54100);HEADERS=(0x55000,0x56000);SOURCES=tuple(0x60000+0x1000*j for j in range(8));OUTPUTS=tuple(0x70000+0x1000*j for j in range(4));U=lambda v:v&0xffffffff
assert all(not STACK-2048<=a<STACK+512 for a in(OWNER,NODE,*TABLES,*HEADERS,*SOURCES,*OUTPUTS))
@dataclass(frozen=True)
class Case:
    count:int=0;failure:int=-1;parse_status:int=0;pattern:int=0;effects:int=0;alias:int=0;phase:int=0;seed:int=0;kind:int=164;selector:int=23;mode:int=0;scale:int=0x3f800000;fcsr:int=0;connected:bool=False
def arguments(c):return tuple(map(U,(c.kind,c.selector,c.mode,c.scale)))
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-2048,256)}
    for base,n in((OWNER,168),(NODE,0x3f8),*( (t,16)for t in TABLES),*((h,32)for h in HEADERS),*((s-16,272)for s in SOURCES),*((s,256)for s in OUTPUTS)):
        m.update({base+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    for at in(0,4,8,12,16,28,32,36):put(m,OWNER+at,0)
    m[OWNER+20]=m[OWNER+21]=0
    for at in(0x3e0,0x3e4):put(m,NODE+at,0)
    for j,base in enumerate(SOURCES):
        # The final command's second word is deliberately not a terminator.
        length=1 if c.alias==3 else 1+(c.pattern+j)%6
        for k in range(length):
            opcode=0xdf if k==length-1 else(0xef,0xfc,0xd9,0x01,0xef)[k%5];put(m,base+4+8*k,0xa5000000|j*256|k);put(m,base+8*k,(opcode<<24)|((c.seed*7+k*0x10001|0x30000)&0xffffff))
    for group,t in enumerate(TABLES):
        for j in range(4):put(m,t+4*j,SOURCES[group*4+j])
    return m
def public(m):return{a:v for a,v in m.items()if not STACK-2048<=a<STACK+512}
def update_identity(m,pointer):
    for j in(1,0,*range(2,16)):put(m,pointer+4*j,0x3f800000 if j in(0,5,10,15)else 0)
def allocate_result(c,n,initial):
    if n==c.failure:return 0
    if n==0:return OWNER
    index=n-1
    if c.alias:
        source=read(initial,read(initial,OWNER)+4*index);return source if c.alias==1 else source-4 if c.alias==2 else source+4
    return OUTPUTS[index]
def effect(m,c,t,n):
    if t==ALLOC and n:
        if c.effects&1:m[OWNER+20]=1 if c.count>=2 else 4
        if c.effects&2:put(m,OWNER,TABLES[1])
    if t==UPDATE and c.effects&4:m[OWNER+20]=c.seed%5;put(m,OWNER,TABLES[c.seed&1])
    if t==FREE and c.effects&8:m[OWNER+20]=255;put(m,OWNER+8,OUTPUTS[3])
def reference(c,memory=None,args=None):
    m=fixture(c)if memory is None else dict(memory);kind,selector,mode,scale=arguments(c)if args is None else args;calls=[];observations=[];allocations=0
    def call(t,a):
        nonlocal allocations
        a=tuple(map(U,a));calls.append((t,a));observations.append(bytes(m[OWNER+j]for j in range(168)));n=allocations
        if t==ALLOC:
            value=allocate_result(c,n,m);allocations+=1;effect(m,c,t,n);return value
        if t==PARSE:
            put(m,a[2],TABLES[0]);m[a[3]]=c.count;put(m,a[4],HEADERS[0]);put(m,a[5],HEADERS[1]);put(m,a[6],NODE);return U(c.parse_status)
        if t==IDENT:update_identity(m,a[0])
        effect(m,c,t,n);return 0
    owner=call(ALLOC,(168,1,0,1))
    if not owner:return dict(memory=public(m),calls=calls,observations=observations,result=0)
    m[owner+21]=1
    if call(PARSE,(kind,selector,owner,owner+20,owner+28,owner+32,owner+36)):
        call(FREE,(owner,));return dict(memory=public(m),calls=calls,observations=observations,result=0)
    call(IDENT,(owner+40,));call(IDENT,(owner+104,));put(m,read(m,owner+36)+0x3e0,owner+40);put(m,read(m,owner+36)+0x3e4,owner+104);call(UPDATE,(read(m,owner+36),1,mode,scale,0,0));index=0
    while index<m[owner+20]:
        source=read(m,read(m,owner)+4*index);length=0
        while True:
            command=read(m,source);source=U(source+8);length=U(length+8)
            if command>>24==0xdf:break
        value=call(ALLOC,(length,1,1,1));put(m,owner+4+4*index,value)
        if not value:
            for prior in range(index):call(FREE,(read(m,owner+4+4*prior),))
            call(FREE,(owner,));return dict(memory=public(m),calls=calls,observations=observations,result=0)
        index+=1
    index=0
    while index<m[owner+20]:
        source=read(m,read(m,owner)+4*index);dest=read(m,owner+4+4*index)
        while True:
            first=read(m,source);source=U(source+8);put(m,dest,first);second=read(m,U(source-4));put(m,dest+4,second);opcode=first>>24
            if opcode==0xef:put(m,dest,first&0xfffeffff);put(m,dest+4,0x005041c8)
            if opcode==0xfc:put(m,dest,0)
            dest=U(dest+8)
            if opcode==0xdf:break
        index+=1
    return dict(memory=public(m),calls=calls,observations=observations,result=owner)
def identity_words():
    rom=(p.R/'conker/conker.us.bin').read_bytes();return struct.unpack_from('>20I',rom,IDENT-0x15000000+0x2d4b0)
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,args=None,connected=None):
        helpers={}if connected is None else dict(connected)
        if c.connected:helpers.update(zip(range(IDENT,IDENT+80,4),identity_words()))
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=arguments(c)if args is None else args,connected=helpers);self.c=c;self.allocations=0;self.observations=[];self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:];self.fcsr=c.fcsr
    def record_call(self,t):
        assert t in ARITY,hex(t);a=tuple(map(U,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(bytes(self.memory[OWNER+j]for j in range(168)))
    def hook(self,t):
        a=self.calls[-1][1];n=self.allocations;value=0
        if t==ALLOC:value=allocate_result(self.c,n,self.memory);self.allocations+=1
        elif t==PARSE:
            put(self.memory,a[2],TABLES[0]);self.memory[a[3]]=self.c.count;put(self.memory,a[4],HEADERS[0]);put(self.memory,a[5],HEADERS[1]);put(self.memory,a[6],NODE);value=U(self.c.parse_status)
        elif t==IDENT:update_identity(self.memory,a[0])
        effect(self.memory,self.c,t,n)
        for j in range(max(4,ARITY[t])):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0xa5000000+j for j in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=U(value)
    def observable(self):return dict(memory=public(self.memory),calls=self.calls,observations=self.observations,result=U(self.r[2]))
    def preserved(self):return all(self.r[j]==self.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.initial_fpr[20:]
def corpus(native=False):
    index=0
    for count in range(5):
        for failure in(-1,0,1,2,3,4):
            for parse_status in(0,1,0xffffffff):
                for effects in(0,1,2,4,8,15):
                    yield Case(count,failure,parse_status,index%6,effects,index%4,8*(index&1),index,kind=U(index*0x9e3779b9),selector=U(index*0x85ebca6b),mode=(0,1,0x80000000,0xffffffff)[index%4],scale=(0,0x80000000,0x3f800000,0x7f7fffff,0x7f800000,0x7fa12345,0x7fc12345,0xffffffff)[index%8],fcsr=index%4);index+=1
    for pattern in range(6):
        for alias in range(4):
            for count in range(1,5):yield Case(count=count,pattern=pattern,alias=alias,seed=pattern,scale=0x3f800001,phase=8*(count&1))
def streams():
    out=[struct.unpack('>147I',(p.O/'original-target.bin').read_bytes())]
    for file in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/file,p.FN);out.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(out)
def main():
    programs=streams();seen=[set(),set(),set()];helpers=set();count=0
    for original_case in corpus():
        for connected in(False,True):
            c=replace(original_case,connected=connected);want=reference(c);ms=[Machine(w,c).run()for w in programs]
            for i,q in enumerate(ms):
                got=q.observable();keys=[k for k,v in got.items()if v!=want[k]];delta=[(hex(a),v,want['memory'].get(a))for a,v in got['memory'].items()if v!=want['memory'].get(a)][:12];assert not keys and q.preserved(),(c,i,keys,delta,got['calls']if 'calls'in keys else'');seen[i]|={a for a in q.visits if ENTRY<=a<ENTRY+588}
            a,b=ms[0],ms[2];assert(a.memory,a.r,a.f,a.hi,a.lo,a.trace,a.calls,a.observations)==(b.memory,b.r,b.f,b.hi,b.lo,b.trace,b.calls,b.observations)
            if connected:helpers|=ms[0].visits&set(range(IDENT,IDENT+80,4))
            count+=1
    assert[len(v)for v in seen]==[147,147,147]and helpers==set(range(IDENT,IDENT+76,4))and identity_words()[-1]==0,([len(v)for v in seen],sorted(helpers))
    row=dict(cases=count,executions=count*3,all_147_words_in_all_streams=True,complete_original_identity_helper_words=20,reached_identity_instructions=19,unreachable_identity_alignment_word=hex(IDENT+76),zero_to_four_lists_and_all_allocation_and_parse_failures=True,all_EF_FC_DF_ordinary_commands_and_source_destination_alias_routes=True,live_count_table_and_cleanup_entry_mutations=True,complete_public_memory_call_words_owner_snapshots_and_preserved_registers_equal=True,normalized_every_physical_state_and_access_equal=True,raw_64_byte_frame_and_incoming_scale_home_qualified=True,allocation_parse_free_and_update_services_typed_opaque=True,hardware_timing_or_gameplay_acceptance_claimed=False,source_installed=False,matching_credit=0);(p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
