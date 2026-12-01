"""Finite SDK triangle semantics, provider effects and original cache/call windows."""
from dataclasses import dataclass,replace
import itertools,json,math,struct
from tools.experiments import game_tapered_triangle_renderer_151564f8_compile as r
from tools.experiments import game_tapered_triangle_renderer_151564f8_packet as target_packet
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.game_paired_float_approach_1505a250_oracle import bits,floating,rounded
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY,ALLOC,COPY,FLAGS,PRIM,ENV,MATERIAL,TEXTURE,MALLOC=0x151564F8,0x151D5D60,0x10022EC0,0x15142B7C,0x15142C10,0x15142CF0,0x1513F4E4,0x15142FBC,0x10003C40
OWNER,BUFFER,ALT,OUTPUT,VIEWS,OTHER=0x30000,0x70000,0x71000,0x80000,0x90000,0xA0000
VIEW_GLOBAL,TABLE,PAGE=0x800DBFF0,0x800A4AC8,0x800BE9C0
u32=lambda n:n&0xFFFFFFFF
half=lambda n:((n&65535)^32768)-32768
put=lambda m,p,v,n=4:m.update(zip(range(p,p+n),(v&((1<<(8*n))-1)).to_bytes(n,'big')))
data=lambda m,p,n:bytes(m[p+i]for i in range(n))
get=lambda m,p,n=4:int.from_bytes(data(m,p,n),'big')
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
fb=lambda v:floating(bits(v))
add=lambda a,b:fb(a+b)
sub=lambda a,b:fb(a-b)
mul=lambda a,b:fb(a*b)
vec=lambda m,p:tuple(floating(get(m,p+i*4))for i in range(3))
def store(m,p,values):
    for i,v in enumerate(values):put(m,p+4*i,bits(v))

@dataclass(frozen=True)
class Case:
    view:int=2;flags:int=6;fresh:int=1;page:int=0;shape:int=0;mutation:int=0;phase:int=0;seed:int=0
    width:float=2.0;buffer:int=BUFFER

def initial_vectors(shape):
    rows=(((4.25,-2.5,6.125),(1.,2.,-3.),(8.,-4.,3.)),
          ((1.,2.,3.),(1.,2.,3.),(4.,5.,6.)),
          ((4.,5.,6.),(1.,2.,3.),(4.,5.,6.)),
          ((3.,6.,9.),(1.,2.,3.),(5.,10.,15.)),
          ((1e-20,-2e-20,3e-20),(0.,0.,0.),(4e-20,5e-20,-1e-20)),
          ((32767.75,-32768.25,123.),(-32769.1,32768.5,-10.),(500.,-600.,700.)))
    return rows[shape%len(rows)]

def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
    for p,n in((OWNER,160),(BUFFER,256),(ALT,256),(OUTPUT,512),(TABLE,2048)):
        m.update({p+i:(i*29+c.seed*11+91)&255 for i in range(n)})
    start,end,camera=initial_vectors(c.shape);store(m,OWNER+0x10,start);store(m,OWNER+0x28,end)
    m[OWNER+0x40]=c.flags;put(m,OWNER+0x44,((c.seed*17+0x87)&255)<<8|((c.seed*13+5)&255),2)
    put(m,OWNER+0x48,bits(c.width));m[OWNER+0x4C]=(c.seed*31+0xE1)&255
    for view in range(4):put(m,OWNER+0x88+view*4,0 if c.fresh else c.buffer)
    for base in(VIEWS,OTHER):
        for view in range(4):store(m,base+view*0x9A0+0x2F8,tuple(v+(1.25 if base==OTHER else 0.)for v in camera))
    put(m,VIEW_GLOBAL,VIEWS);m[PAGE]=c.page
    return m

def effect(m,c,t,copy_ordinal=0,roles=None):
    view=half(c.view)
    if t==ALLOC and c.mutation&1:
        m[OWNER+0x40]^=6;put(m,OWNER+0x44,get(m,OWNER+0x44,2)^0xFF55,2);put(m,VIEW_GLOBAL,OTHER)
    if t==COPY and copy_ordinal==1 and c.mutation&2:
        put(m,OWNER+0x88+view*4,ALT);put(m,VIEW_GLOBAL,OTHER)
    if t==FLAGS and c.mutation&4:
        m[OWNER+0x4C]^=0x55;m[OWNER+0x40]^=6;put(m,OWNER+0x44,get(m,OWNER+0x44,2)^0xAA33,2);put(m,VIEW_GLOBAL,OTHER)
    if t==PRIM and c.mutation&8:
        put(m,OWNER+0x48,bits(-1.5));store(m,OWNER+0x10,(7.25,-3.5,4.75));store(m,OWNER+0x28,(2.,1.,-2.))
        for base in(VIEWS,OTHER):
            for i in range(4):store(m,base+i*0x9A0+0x2F8,(3.,-2.,7.))
    if t==MATERIAL and c.mutation&16:
        for i in range(512):put(m,TABLE+i*4,0x10203040^(i*0x01010101))
    if t==TEXTURE and c.mutation&32 and roles is not None:put(m,roles['cursor'],ALT+96)

def emit(m,t,p):put(m,p,0xAA000000|(t&0xFFFFFF));put(m,p+4,0x12345678);return p+8

def reference(initial,c,connected=False):
    m=dict(initial);calls=[];home=STACK+c.phase;view=half(c.view);roles={'cursor':home-60,'fresh':home-63,'sync':home-49}
    calls.append((ALLOC,(OWNER+0x88,u32(view),48,roles['cursor'],roles['fresh'])))
    if c.fresh:
        if connected:calls.append((MALLOC,(96,1,2,1)))
        put(m,OWNER+0x88+view*4,c.buffer)
    cur=c.buffer+(48 if c.page==0 else 0);put(m,roles['cursor'],cur);put(m,roles['fresh'],c.fresh,1)
    effect(m,c,ALLOC,roles=roles)
    if c.fresh:
        for i in range(2):
            dest=get(m,OWNER+0x88+view*4)+i*48;source=OWNER+0x58
            calls.append((COPY,(dest,source,48)))
            for j in range(48):m[dest+j]=m[source+j]
            effect(m,c,COPY,i+1,roles)
    camera=get(m,VIEW_GLOBAL)+view*0x9A0+0x2F8;sync=roles['sync'];m[sync]=1
    flags=m[OWNER+0x40]&6;material=get(m,OWNER+0x44,2);high,low=material>>8,material&255
    mode=0x200005|(0x200 if flags&2 else 0)|(0x400 if flags&4 else 0);out=OUTPUT
    signatures=[(FLAGS,lambda:(out,mode,0x1F0600)),(PRIM,lambda:(out,0,0,0,m[OWNER+0x4C],sync)),
        (ENV,lambda:(out,0,0,0,0,0,0,sync)),(MATERIAL,lambda:(out,high,sync)),
        (TEXTURE,lambda:(out,0x82CA0,get(m,TABLE+low*8+4)|get(m,TABLE+low*8),sync))]
    for target,arguments in signatures:
        calls.append((target,arguments()));effect(m,c,target,roles=roles);out=emit(m,target,out)
        if target!=FLAGS:m[sync]=(m[sync]+1)&255
    start=vec(m,OWNER+0x10);end=vec(m,OWNER+0x28);eye=vec(m,camera)
    delta=tuple(sub(a,b)for a,b in zip(start,end));ray=tuple(sub(a,b)for a,b in zip(start,eye))
    x=sub(mul(delta[1],ray[2]),mul(ray[1],delta[2]));y=sub(mul(delta[2],ray[0]),mul(ray[2],delta[0]));z=sub(mul(delta[0],ray[1]),mul(ray[0],delta[1]))
    square=add(add(mul(x,x),mul(y,y)),mul(z,z))
    if square==0.:offset=(0.,0.,0.)
    else:
        length=fb(math.sqrt(square));scale=fb(floating(get(m,OWNER+0x48))/length);offset=tuple(mul(v,scale)for v in(x,y,z))
    cur=get(m,roles['cursor'])
    put(m,cur,math.trunc(end[0]),2)
    for axis in(1,2):put(m,cur+axis*2,math.trunc(floating(get(m,OWNER+0x28+axis*4))),2)
    for vertex,sign in((1,1),(2,-1)):
        for axis in range(3):
            coordinate=floating(get(m,OWNER+0x10+axis*4));value=add(coordinate,offset[axis])if sign==1 else sub(coordinate,offset[axis])
            put(m,cur+vertex*16+axis*2,math.trunc(value),2)
    put(m,out,0x01003006);put(m,out+4,cur);put(m,out+8,0x05000204);put(m,out+12,0)
    return m,calls,out+16

class Oracle(FactoryOracle):
    def __init__(self,words,m,c,entry=ENTRY,connected=None):
        self.roles={};self.copy_ordinal=0;self.call_snapshots=[]
        super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(OUTPUT,OWNER,c.view))
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,1,2,3,4,6,13,50):
            a,b=floating(self.f[fs]),floating(self.f[ft])
            if fn==50:self.condition=a==b
            elif fn==6:self.f[fd]=self.f[fs]
            elif fn==13:self.f[fd]=u32(math.trunc(a))
            else:self.f[fd]=bits(a+b if fn==0 else a-b if fn==1 else a*b if fn==2 else a/b if fn==3 else math.sqrt(a))
            self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        counts={ENTRY:3,ALLOC:5,COPY:3,FLAGS:3,PRIM:6,ENV:8,MATERIAL:3,TEXTURE:4,MALLOC:4};assert t in counts,hex(t)
        a=tuple(map(u32,self.arguments(counts[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==ALLOC:self.roles.update(cursor=a[3],fresh=a[4])
        if t in(PRIM,ENV,MATERIAL,TEXTURE):self.roles['sync']=a[-1]
        self.call_snapshots.append((0,0,0)if t in(ALLOC,MALLOC,ENTRY)else(
            get(self.memory,self.roles['cursor']),get(self.memory,self.roles['fresh'],1),
            get(self.memory,self.roles['sync'],1)if 'sync'in self.roles else 0))
    def hook(self,t):
        a=self.calls[-1][1];c=self.case;m=self.memory;answer=0xDEADBEEF
        if t==ALLOC:
            if c.fresh:put(m,OWNER+0x88+half(c.view)*4,c.buffer)
            put(m,a[3],c.buffer+(48 if c.page==0 else 0));put(m,a[4],c.fresh,1);effect(m,c,t,roles=self.roles)
        elif t==COPY:
            assert a[2]==48
            for i in range(48):m[a[0]+i]=m[a[1]+i]
            self.copy_ordinal+=1;effect(m,c,t,self.copy_ordinal,self.roles);answer=a[0]
        elif t==MALLOC:assert a==(96,1,2,1);answer=c.buffer
        else:
            effect(m,c,t,roles=self.roles);answer=emit(m,t,a[0])
            if t!=FLAGS:m[self.roles['sync']]=(m[self.roles['sync']]+1)&255
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi=self.lo=0xA5000010;self.r[2]=u32(answer)

def truth():return struct.unpack('>256I',(r.O/'original-func_151564F8.bin').read_bytes())
def load(label='selected'):
    blob,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o')),r.FN);syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    return tuple(r.bound_blob(blob,refs,syms))
def corpus():
    for seed,(view,flags,fresh,shape,mutation)in enumerate(itertools.product(range(4),(0,2,4,6),range(2),range(6),(0,1,2,4,8,16,32,63))):
        yield Case(view=view,flags=flags,fresh=fresh,shape=shape,mutation=mutation,page=seed&1,phase=(seed&1)*8,seed=seed,width=(0.,.5,-1.5,20.)[seed%4])
    for seed,(upper,view,fresh)in enumerate(itertools.product((0x12340000,0xABCD0000,0xFFFF0000,0x80000000),range(4),range(2))):
        yield Case(view=upper|view,fresh=fresh,seed=seed+1536,mutation=63 if seed&1 else 0,width=-0.0 if seed&2 else 2.)
def compare(c,images,connected=False):
    initial=fixture(c);expected,calls,answer=reference(initial,c,connected);code={}
    if connected:
        blob=(r.O/'original-func_151D5D60.bin').read_bytes();code.update(zip(range(ALLOC,ALLOC+len(blob),4),struct.unpack('>52I',blob)))
        rom=(r.R/'conker/conker.us.bin').read_bytes();code.update(zip(range(COPY,COPY+44,4),struct.unpack('>11I',rom[0x22EC0:0x22EEC])))
    models=[]
    for label,words in images:
        m=Oracle(words,initial,c,connected=code).run()
        assert m.calls==calls,('Calls',label,c,m.calls,calls)
        assert public(m.memory)==public(expected),('Public',label,c,[(hex(p),v,expected.get(p))for p,v in public(m.memory).items()if v!=expected.get(p)][:8])
        assert m.r[2]==answer,('Return',label,c,m.r[2],answer);models.append(m)
    traces=[[t for t in m.trace if not STACK-4096<=t[1]<STACK+4096]for m in models]
    assert all(t==traces[0]for t in traces),('Access order',c)
    return models
def caller_screen(images):
    rom=(r.R/'conker/conker.us.bin').read_bytes();windows=((0x151677D8,0x15167800),(0x15167894,0x151678B8));count=0
    assert struct.unpack_from('>I',rom,0x230860)[0]==struct.unpack_from('>I',rom,0x23104C)[0]==ENTRY
    assert 0x8008B4A8+44*52+8==0x8008BDA0 and 0x8008B4A8+83*52+8==0x8008C58C
    for kind,view,mutation,column in itertools.product(range(2),(0,3),(0,63),(44,83)):
        c=Case(view=view,mutation=mutation,seed=count);initial=fixture(c);slot=0xB0000;initial.update({slot+i:0 for i in range(4)})
        descriptor=0x8008B4A8+column*52;put(initial,descriptor+8,ENTRY)
        expected,calls,answer=reference(initial,c);put(expected,slot,get(initial,OWNER+8));pc,end=windows[kind]
        body=struct.unpack_from('>%dI'%((end-pc)//4),rom,pc-0x15000000+0x2D4B0)
        for label,words in images:
            code=dict(zip(range(ENTRY,ENTRY+1024,4),words));code[end]=0;m=Oracle(body,initial,c,entry=pc,connected=code)
            m.r[16]=OWNER;m.r[17]=slot;m.r[19]=OUTPUT;m.r[20]=descriptor;m.r[22]=view
            m.code=WindowCode(m.code,m);m.code.ends=(end,)
            try:m.run()
            except WindowBoundary:pass
            else:raise AssertionError('Missing caller boundary')
            assert (public(m.memory),m.calls,m.r[2])==(public(expected),[(ENTRY,(OUTPUT,OWNER,view))]+calls,answer),(kind,c,column,label)
        count+=1
    return count
def main():
    target_packet.prepare()
    label='production'if target_packet.installed()else'selected'
    images=[('original',truth()),(label,load(label))];count=0
    for c in corpus():compare(c,images);count+=1
    connected=0
    for view,fresh,page,mutation in itertools.product((0,3),range(2),range(2),(0,4,8,16,32)):
        compare(Case(view=view,fresh=fresh,page=page,mutation=mutation,seed=17),images,True);connected+=2
    aliases=0
    for buffer,phase in itertools.product((OUTPUT,OWNER+0x10),(0,8)):
        compare(Case(buffer=buffer,fresh=0,phase=phase),images);aliases+=1
    callers=caller_screen(images);controls=[]
    for label,index,word in(('wrong-vertex-count',221,0x35EF2004),('wrong-cross-product',137,truth()[137]^2),('wrong-material-high',91,truth()[91]^1),('wrong-vertex-field',216,truth()[216]^2)):
        bad=list(truth());bad[index]=word
        try:compare(Case(mutation=63),[(label,tuple(bad))])
        except(AssertionError,KeyError,ValueError):controls.append(label)
        else:raise AssertionError(('Ineffective guest control',label))
    report=dict(function=r.FN,cases=count,executions=count*2,connected_cache52_memcpy11_executions=connected,
        original_dispatcher_windows=2,registered_resource_types=[44,83],caller_cases=callers,guest_alias_cases=aliases,
        all_public_bytes_calls_return_and_access_order_equal=True,post_provider_owner_camera_texture_and_escaped_cursor_mutations=True,
        initialized_vertex_position_bytes18_and_other_template_bytes_preserved=True,finite_RNE_reference=True,
        FCSR_and_unrestricted_FP_bits_covered_by_separate_symbolic_operation_identity=True,
        effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
