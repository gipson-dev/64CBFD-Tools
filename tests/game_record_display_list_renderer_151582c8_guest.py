"""Original ISA, escaped color outputs, mutable provider state and caller ABI."""
from dataclasses import dataclass
import itertools,json,struct
from tools.experiments import game_record_display_list_renderer_151582c8_compile as r
from tools.experiments import game_record_display_list_renderer_151582c8_packet as target_packet
from tools.tests.game_registered_model_renderer_15157420_guest import color_values,helper_data
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY=0x151582C8
FLAGS,ECOLOR,PCOLOR,PRIM,ENV,MATERIAL,TEXTURE,LIGHT=0x15142B7C,0x151441A4,0x151442FC,0x15142C10,0x15142CF0,0x1513F4E4,0x15142FBC,0x151462C8
OWNER,OUTPUT,ACTOR,TABLE,PAGE,LISTS,CALLBACKS=0x30000,0x80000,0x71000,0x800A4AC8,0x800BE9C0,0x8008AFB8,0x8008AE0C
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
    view:int=0;flags:int=0;callback:int=-1;accepted:int=1;env:int=-1;prim:int=4
    page:int=0;mutation:int=0;seed:int=0;phase:int=0;alias:int=0
def output(c):return OWNER+0x58 if c.alias else OUTPUT
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
    for p,n in((OWNER,512),(OUTPUT,1024),(ACTOR,16),(TABLE,2048),(LISTS,24)):
        m.update({p+i:(i*29+c.seed*37+91)&255 for i in range(n)})
    m[PAGE]=c.page
    for i in range(3):put(m,CALLBACKS+4*i,MATRIX+4*i)
    for i in range(6):put(m,LISTS+4*i,0x0F000000+i*0x20)
    m[OWNER+16]=c.flags;m[OWNER+19]=c.callback&255;m[OWNER+22]=c.seed%6
    for off,value in((24,0x40),(28,0x11),(32,0x22),(36,c.seed%256),(44,0x80),(48,0x100),(64,ACTOR)):
        put(m,OWNER+off,value)
    m[OWNER+43]=c.seed&255;m[OWNER+52]=c.env&255;m[OWNER+53]=c.prim&255
    for i in range(8):m[OWNER+56+i]=(i*23+c.seed*17+9)&255
    m[OWNER+68]=c.seed&255;m[OWNER+69]=(c.seed>>2)&255
    return m
def matrix(t):return MATRIX<=t<MATRIX+12
def expose(roles,t,a):
    if t==ECOLOR:roles.update({f'e{i}':(p,2)for i,p in enumerate(a[:4])})
    elif t==PCOLOR:roles.update({f'p{i}':(p,2)for i,p in enumerate(a[:4])})
    elif t in(PRIM,ENV,MATERIAL,TEXTURE):roles['sync']=(a[-1],1)
def snapshot(m,roles,t):
    return tuple((key,p,n,get(m,p,n))for key,(p,n)in sorted(roles.items())if key=='sync'or key.startswith('e')and t!=ECOLOR or key.startswith('p')and t!=PCOLOR)
def provider(m,c,t,a,ordinal,roles,connected=False):
    if t in(ECOLOR,PCOLOR):
        for p,v in zip(a[:4],color_values(t,a)):put(m,p,v,2)
        if connected:return
    if c.mutation&1:
        for key,(p,n)in roles.items():put(m,p,(ordinal+c.seed)&1 if n==1 else (0x8000 if ordinal&1 else 0)+ordinal*37+c.seed,n)
    if c.mutation&2:
        m[OWNER+16]^=6;m[OWNER+43]^=0x55;m[OWNER+59]^=0x80;m[OWNER+63]^=0x40
        m[OWNER+22]=(m[OWNER+22]+1)%6;put(m,OWNER+36,(get(m,OWNER+36)+1)&255)
        put(m,TABLE+get(m,OWNER+36)*8+4,0xA5000000+ordinal);m[PAGE]^=1
    if matrix(t):
        for i in range(16):put(m,a[0]+4*i,0xC0000000+ordinal*0x100+i)
        return c.accepted
    if t not in(ECOLOR,PCOLOR):put(m,a[0],0xA0000000|ordinal);put(m,a[0]+4,0xB0000000|t&65535)
    return u32(a[0]+8)if t not in(ECOLOR,PCOLOR)else 0xDEADBEEF
def reference(initial,c,connected=False,home=None):
    m=dict(initial);home=STACK+c.phase if home is None else home
    sync=home-21;env=tuple(home-i for i in(6,8,10,12));prim=tuple(home-i for i in(14,16,18,20))
    roles={};calls=[];snapshots=[];out=output(c);ordinal=0;put(m,sync,1,1)
    def call(t,a):
        nonlocal ordinal
        a=tuple(map(u32,a));expose(roles,t,a);calls.append((t,a));snapshots.append(snapshot(m,roles,t));ordinal+=1
        return provider(m,c,t,a,ordinal,roles,connected)
    selector=s8(m[OWNER+19])
    if selector!=-1 and call(get(m,CALLBACKS+4*selector),(OWNER+88+m[PAGE]*64,OWNER))==0:return m,calls,out,snapshots
    out=call(FLAGS,(out,get(m,OWNER+28),get(m,OWNER+32)))
    call(ECOLOR,(*env,*[m[OWNER+i]for i in(60,61,62,63,56,57,58,59)],255,s8(m[OWNER+52])))
    call(PCOLOR,(*prim,*[m[OWNER+i]for i in(60,61,62,63,56,57,58,59)],255,s8(m[OWNER+53])))
    out=call(PRIM,(out,*[s16(get(m,p,2))for p in prim],sync))
    out=call(ENV,(out,0,0,*[s16(get(m,p,2))for p in env],sync))
    out=call(MATERIAL,(out,m[OWNER+43],sync))
    index=get(m,OWNER+36);flags=get(m,OWNER+24)|0x82C00|get(m,OWNER+44)|get(m,OWNER+48)
    out=call(TEXTURE,(out,flags,get(m,TABLE+index*8+4)|get(m,TABLE+index*8),sync))
    flags=m[OWNER+16]
    if flags&2:out=call(LIGHT,(out,OWNER+216,m[OWNER+69],get(m,OWNER+64),m[OWNER+68],s16(c.view),OWNER+72,1 if flags&4 else 0,0))
    put(m,out,0xDA380003);put(m,out+4,OWNER+88+m[PAGE]*64);out+=8
    put(m,out,0xDE000000);put(m,out+4,get(m,LISTS+m[OWNER+22]*4));out+=8
    return m,calls,out,snapshots
class Oracle(FactoryOracle):
    def __init__(self,words,m,c,entry=ENTRY,connected=None):
        self.roles={};self.snapshots=[];self.ordinal=0
        super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(output(c),OWNER,c.view))
    def record_call(self,t):
        count=2 if matrix(t)else {ENTRY:3,FLAGS:3,ECOLOR:14,PCOLOR:14,PRIM:6,ENV:8,MATERIAL:3,TEXTURE:4,LIGHT:9}[t]
        a=tuple(map(u32,self.arguments(count)));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==ENTRY:return
        expose(self.roles,t,a);self.ordinal+=1;self.snapshots.append(snapshot(self.memory,self.roles,t))
    def hook(self,t):
        v=provider(self.memory,self.case,t,self.calls[-1][1],self.ordinal,self.roles)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi=self.lo=0xA5000010;self.r[2]=u32(v)
def truth():return struct.unpack('>177I',(r.O/('original-'+r.FN+'.bin')).read_bytes())
def load(label='selected'):
    if label=='selected'and target_packet.installed():label='production'
    blob,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o')),r.FN)
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    return tuple(r.bound_blob(blob,refs,syms))
def corpus():
    for seed in range(384):
        yield Case(view=(0xABCD0000,0xFFFF8000,0xABCDFFFF,3)[seed&3],flags=(seed>>1)&255,callback=(-1,0,1,2)[seed>>2&3],accepted=seed%5!=0,
            env=(seed%16)-1,prim=(seed//4%16)-1,page=seed>>3&1,mutation=seed>>5&3,seed=seed,phase=(seed&1)*8,alias=seed%7==0)
    for seed,(callback,accepted,flags,page,mutation)in enumerate(itertools.product((-1,0,1,2),(0,1),(0,2,4,6),(0,1),(0,3))):
        yield Case(view=0xABCDFFFF,callback=callback,accepted=accepted,flags=flags,page=page,mutation=mutation,seed=seed+384)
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
    for off in(0x230A9C,0x2310B4):
        assert struct.unpack_from('>I',rom,off)[0]==ENTRY
        va=0x8008B4D0+off-0x22FF90;assert (va-0x8008B4A8-8)%52==0;columns.append((va-0x8008B4A8-8)//52)
    for kind,view,mutation,column in itertools.product(range(2),(0,3,0xFFFF),(0,3),columns):
        c=Case(view=view,mutation=mutation,callback=0,seed=count);initial=fixture(c);slot=0xB0000;put(initial,slot,0)
        descriptor=0x8008B4A8+column*52;put(initial,descriptor+8,ENTRY)
        expected,calls,answer,snapshots=reference(initial,c);put(expected,slot,get(initial,OWNER+8))
        pc,end=windows[kind];body=struct.unpack_from('>'+str((end-pc)//4)+'I',rom,pc-0x15000000+0x2D4B0)
        for label,words in images:
            code=dict(zip(range(ENTRY,ENTRY+708,4),words));code[end]=0;m=Oracle(body,initial,c,entry=pc,connected=code)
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
    for mode,callback in itertools.product(range(16),(-1,0,1,2)):
        compare(Case(env=mode,prim=mode,callback=callback,seed=connected,flags=6,page=mode&1),images,True);connected+=1
    callers=caller_screen(images);controls=[]
    for label,index in(('wrong-color-input',32),('wrong-view-halfword',141),('wrong-matrix-buffer',158),('wrong-display-list-pointer',169)):
        bad=list(truth());bad[index]^=1 if index in(32,169)else 2 if index==141 else 0x40
        try:compare(Case(flags=6,callback=0,seed=2,view=0xABCDFFFF,page=1),[('negative',tuple(bad))])
        except(AssertionError,KeyError,TypeError):controls.append(label)
        else:raise AssertionError(('Ineffective control',label))
    q=dict(function=r.FN,cases=count,executions=count*len(images),images=len(images),connected_color_cases=connected,connected_original_color_words=206,
        original_dispatcher=callers,exact_escaped_physical_addresses=True,provider_mutations_and_retained_outputs=True,full_public_memory_checked=True,
        ordered_public_accesses_equal=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
