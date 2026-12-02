"""Original ISA, escaped color outputs, mutable provider state and caller ABI."""
from dataclasses import dataclass
import itertools,json,struct
from tools.experiments import game_timed_packet_renderer_1515bbf0_compile as r
from tools.experiments import game_timed_packet_renderer_1515bbf0_packet as target_packet
from tools.tests.game_registered_model_renderer_15157420_guest import color_values,helper_data
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY=0x1515BBF0
FLAGS,ECOLOR,PCOLOR,PRIM,ENV,MATERIAL,TEXTURE,LIGHT=0x15142B7C,0x151441A4,0x151442FC,0x15142C10,0x15142CF0,0x1513F4E4,0x15142FBC,0x151462C8
OWNER,OUTPUT,TABLE,GLOBAL,TEXTURES=0x30000,0x80000,0x800A4AC8,0x800D2C9C,0x80090B60
UPLOAD=0x15142E24
MATRIX=0x15200000
u32=lambda n:n&0xFFFFFFFF
s8=lambda n:((n&255)^128)-128
s16=lambda n:((n&65535)^32768)-32768
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
put=lambda m,p,v,n=4:m.update(zip(range(p,p+n),(v&((1<<(8*n))-1)).to_bytes(n,'big')))
get=lambda m,p,n=4:int.from_bytes(data(m,p,n),'big')
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
@dataclass(frozen=True)
class Case:
    view:int=0;flags:int=0;env:int=0;prim:int=0;scale:int=255;texture:int=0;bank:int=0
    mutation:int=0;seed:int=0;phase:int=0;alias:int=0
def output(c):return OWNER+0x50 if c.alias else OUTPUT
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
    for p,n in((OWNER,512),(OUTPUT,1024),(TABLE,2048),(GLOBAL,4)):
        m.update({p+i:(i*29+c.seed*37+91)&255 for i in range(n)})
    m[OWNER+16]=c.texture;m[OWNER+17]=c.flags
    for off,value in((24,0xABCD1234),(48,0x11),(52,0x22)):put(m,OWNER+off,value)
    for i in range(8):m[OWNER+32+i]=(i*23+c.seed*17+9)&255
    for off,value in((40,c.scale),(41,c.env),(42,c.prim),(43,c.bank),(44,c.seed&255)):m[OWNER+off]=value
    put(m,GLOBAL,0x1234|c.seed<<16)
    return m
def expose(roles,t,a):
    if t==ECOLOR:roles.update({f'e{i}':(p,2)for i,p in enumerate(a[:4])})
    elif t==PCOLOR:roles.update({f'p{i}':(p,2)for i,p in enumerate(a[:4])})
    elif t in(PRIM,ENV,MATERIAL,TEXTURE,UPLOAD):roles['sync']=(a[9]if t==UPLOAD else a[-1],1)
def snapshot(m,roles,t):
    return tuple((key,p,n,get(m,p,n))for key,(p,n)in sorted(roles.items())if key=='sync'or key.startswith('e')and t!=ECOLOR or key.startswith('p')and t!=PCOLOR)
def provider(m,c,t,a,ordinal,roles,connected=False):
    if t in(ECOLOR,PCOLOR):
        for p,v in zip(a[:4],color_values(t,a)):put(m,p,v,2)
        if connected:return
    if c.mutation&1:
        for key,(p,n)in roles.items():put(m,p,(ordinal+c.seed)&1 if n==1 else (0x8000 if ordinal&1 else 0)+ordinal*37+c.seed,n)
    if c.mutation&2:
        m[OWNER+17]^=2;m[OWNER+44]^=0x55;m[OWNER+35]^=0x80;m[OWNER+39]^=0x40
        m[OWNER+16]=(m[OWNER+16]+1)&255;m[OWNER+40]^=0xFF
        m[OWNER+41]=(m[OWNER+41]+1)&255;m[OWNER+42]=(m[OWNER+42]+3)&255
        m[OWNER+43]=(m[OWNER+43]+1)&255
        put(m,TABLE+m[OWNER+43]*8+4,0xA5000000+ordinal)
        put(m,GLOBAL,get(m,GLOBAL)^0x00210040)
    if t not in(ECOLOR,PCOLOR):put(m,a[0],0xA0000000|ordinal);put(m,a[0]+4,0xB0000000|t&65535)
    return u32(a[0]+8)if t not in(ECOLOR,PCOLOR)else 0xDEADBEEF
def reference(initial,c,connected=False,home=None):
    m=dict(initial);home=STACK+c.phase if home is None else home
    sync=home-5;env=tuple(home-i for i in(8,10,12,14));prim=tuple(home-i for i in(16,18,20,22))
    roles={};calls=[];snapshots=[];out=output(c);ordinal=0;put(m,sync,1,1)
    def call(t,a):
        nonlocal ordinal
        a=tuple(map(u32,a));expose(roles,t,a);calls.append((t,a));snapshots.append(snapshot(m,roles,t));ordinal+=1
        return provider(m,c,t,a,ordinal,roles,connected)
    call(ECOLOR,(*env,*[m[OWNER+i]for i in range(32,40)],m[OWNER+40],m[OWNER+41]))
    call(PCOLOR,(*prim,*[m[OWNER+i]for i in range(32,40)],m[OWNER+40],m[OWNER+42]))
    out=call(FLAGS,(out,get(m,OWNER+48),get(m,OWNER+52)))
    out=call(PRIM,(out,*[s16(get(m,p,2))for p in prim],sync))
    out=call(ENV,(out,0,0,*[s16(get(m,p,2))for p in env],sync))
    index=m[OWNER+16]
    out=call(UPLOAD,(out,TEXTURES+12*index,get(m,OWNER+24),0,0,0,index,0,0,sync,3))
    out=call(MATERIAL,(out,m[OWNER+44],sync))
    extra=0x100000 if m[OWNER+17]&2 else 0;index=m[OWNER+43]
    out=call(TEXTURE,(out,extra|0x80000|get(m,GLOBAL)|0x2CA0,get(m,TABLE+index*8)|get(m,TABLE+index*8+4),sync))
    put(m,out+4,OWNER+0x50);put(m,out,0x01004008)
    put(m,out+8,0x05000204);put(m,out+12,0);put(m,out+16,0x05000406);put(m,out+20,0)
    return m,calls,out+24,snapshots
class Oracle(FactoryOracle):
    def __init__(self,words,m,c,entry=ENTRY,connected=None):
        self.roles={};self.snapshots=[];self.ordinal=0
        super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(output(c),OWNER,c.view))
    def record_call(self,t):
        count={ENTRY:3,FLAGS:3,ECOLOR:14,PCOLOR:14,PRIM:6,ENV:8,MATERIAL:3,TEXTURE:4,UPLOAD:11}[t]
        a=tuple(map(u32,self.arguments(count)));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==ENTRY:return
        expose(self.roles,t,a);self.ordinal+=1;self.snapshots.append(snapshot(self.memory,self.roles,t))
    def hook(self,t):
        v=provider(self.memory,self.case,t,self.calls[-1][1],self.ordinal,self.roles)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi=self.lo=0xA5000010;self.r[2]=u32(v)
def truth():return struct.unpack('>152I',(r.O/('original-'+r.FN+'.bin')).read_bytes())
def load(label='selected'):
    if label=='selected'and target_packet.installed():label='production'
    blob,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o')),r.FN)
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    return tuple(r.bound_blob(blob,refs,syms))
def corpus():
    for seed in range(512):
        yield Case(view=(0,3,0xABCDFFFF,0xFFFF8000)[seed&3],flags=seed&255,env=seed&255,prim=(seed*73)&255,
            scale=(0,1,254,255)[seed>>2&3],texture=seed&255,bank=seed*37&255,mutation=seed>>6&3,seed=seed,phase=(seed&1)*8,alias=seed%7==0)
def compare(c,images,connected=False):
    initial=fixture(c);expected,calls,answer,snapshots=reference(initial,c,connected);code={}
    if connected:
        for p,v in helper_data().items():
            if 0x800A5648<=p<0x800A56A0:initial[p]=expected[p]=v
        for fn in('func_151441A4','func_151442FC'):
            va=int(fn[5:],16);blob=(r.O/('original-'+fn+'.bin')).read_bytes();code.update(zip(range(va,va+len(blob),4),struct.unpack('>'+str(len(blob)//4)+'I',blob)))
    models=[]
    for label,words in images:
        m=Oracle(words,initial,c,connected=code).run()
        assert(m.calls,m.snapshots,m.r[2],public(m.memory))==(calls,snapshots,answer,public(expected)),('State/calls/return',label,c,m.calls,calls,m.r[2],answer)
        models.append(m)
    traces=[[e for e in m.trace if not STACK-4096<=e[1]<STACK+4096]for m in models]
    assert all(t==traces[0]for t in traces),('Ordered public access',c)
    if len(models)>1:
        assert all(m.memory==models[0].memory and m.r==models[0].r and m.f==models[0].f for m,(_,words)in zip(models[1:],images[1:])if words==images[0][1])
    return models
def caller_screen(images):
    rom=(r.R/'conker/conker.us.bin').read_bytes();windows=((0x151677D8,0x15167800),(0x15167894,0x151678B8));count=0
    columns=[]
    for off in(0x231324,):
        assert struct.unpack_from('>I',rom,off)[0]==ENTRY
        va=0x8008B4D0+off-0x22FF90;assert (va-0x8008B4A8-8)%52==0;columns.append((va-0x8008B4A8-8)//52)
    for kind,view,mutation,column in itertools.product(range(2),(0,3,0xFFFF,0x8000),(0,3),columns):
        c=Case(view=view,mutation=mutation,flags=2,seed=count);initial=fixture(c);slot=0xB0000;put(initial,slot,0)
        descriptor=0x8008B4A8+column*52;put(initial,descriptor+8,ENTRY)
        expected,calls,answer,snapshots=reference(initial,c);put(expected,slot,get(initial,OWNER+8))
        pc,end=windows[kind];body=struct.unpack_from('>'+str((end-pc)//4)+'I',rom,pc-0x15000000+0x2D4B0)
        for label,words in images:
            code=dict(zip(range(ENTRY,ENTRY+608,4),words));code[end]=0;m=Oracle(body,initial,c,entry=pc,connected=code)
            m.r[16]=OWNER;m.r[17]=slot;m.r[19]=output(c);m.r[20]=descriptor;m.r[22]=s16(view)&0xFFFFFFFF;m.code=WindowCode(m.code,m);m.code.ends=(end,)
            try:m.run()
            except WindowBoundary:pass
            else:raise AssertionError('Missing dispatcher boundary')
            assert(public(m.memory),m.calls,m.r[2],m.snapshots)==(public(expected),[(ENTRY,(output(c),OWNER,s16(view)&0xFFFFFFFF))]+calls,answer,snapshots),(kind,c,column,label)
        count+=1
    return dict(cases=count,columns=columns,dispatcher_words=sum((end-pc)//4 for pc,end in windows),signed_halfword_view=True)
def main():
    target_packet.prepare()
    images=[('original',truth()),('raw',load())]
    for label in('selected-generic','selected-generated'):
        if ((target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o'))).exists():images.append((label,load(label)))
    count=0
    for c in corpus():compare(c,images);count+=1
    connected=0
    for mode,scale in itertools.product(range(16),(0,1,254,255)):
        compare(Case(env=mode,prim=mode,scale=scale,seed=connected,flags=2),images,True);connected+=1
    callers=caller_screen(images);controls=[]
    for label,index,mask in(('wrong-color-input',8,1),('wrong-texture-stride',85,0x40),('wrong-sync-address',63,1),('wrong-vertex-address',133,1),('wrong-triangle',137,1)):
        bad=list(truth());bad[index]^=mask
        try:compare(Case(flags=2,seed=2,texture=3),[('negative',tuple(bad))])
        except(AssertionError,KeyError,TypeError):controls.append(label)
        else:raise AssertionError(('Ineffective control',label))
    q=dict(function=r.FN,cases=count,executions=count*len(images),images=len(images),connected_color_cases=connected,connected_original_color_words=206,
        original_dispatcher=callers,exact_escaped_physical_addresses=True,provider_mutations_and_retained_outputs=True,full_public_memory_checked=True,
        ordered_public_accesses_equal=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
