"""Independent renderer state model, escaped output lifetimes and original ISA."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_registered_model_renderer_15157420_compile as r
from tools.experiments import game_registered_model_renderer_15157420_packet as target_packet
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ENTRY=0x15157420
FLAGS,ECOLOR,PCOLOR,PRIM,ENV,MATERIAL,TEXTURE,LIGHT=0x15142B7C,0x151441A4,0x151442FC,0x15142C10,0x15142CF0,0x1513F4E4,0x15142FBC,0x151462C8
OWNER,ATTACH,VIS,LISTS,VERTEX,ACTOR,OUTPUT,TABLE,PAGE=0x30000,0x90000,0x50000,0x60000,0x70000,0x71000,0x80000,0x800A4AC8,0x800BE9C0
PRE,POST,PRETABLE,POSTTABLE=0x15200000,0x15200100,0x8008ADBC,0x8008ADCC
u32=lambda n:n&0xFFFFFFFF
s8=lambda n:((n&255)^128)-128
s16=lambda n:((n&65535)^32768)-32768
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
put=lambda m,p,v,n=4:m.update(zip(range(p,p+n),(v&((1<<(8*n))-1)).to_bytes(n,'big')))
get=lambda m,p,n=4:int.from_bytes(data(m,p,n),'big')
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
@dataclass(frozen=True)
class Case:
    view:int=0;flags:int=0;pre:int=-1;post:int=-1;accepted:int=1;visibility:int=0;mask:int=15
    env_mode:int=-1;prim_mode:int=4;alpha:int=255;alpha2:int=255;count:int=2;page:int=0;mutation:int=0;seed:int=0;phase:int=0;alias:int=0
def list_pointer(c):return OUTPUT+80 if c.alias else LISTS
def fixture(c):
    assert all(p+n<=STACK-4096 or p>=STACK+4096 for p,n in((OWNER,288),(ATTACH,1016),(VIS,4),(LISTS,1024),(VERTEX,16),(ACTOR,16),(OUTPUT,4096),(TABLE,2048)))
    m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
    for p,n in((OWNER,288),(ATTACH,0x3F8),(VIS,4),(LISTS,1024),(VERTEX,16),(ACTOR,16),(OUTPUT,4096),(TABLE,2048)):
        m.update({p+i:(i*29+c.seed*37+91)&255 for i in range(n)})
    m[PAGE]=c.page
    for i in range(4):put(m,PRETABLE+i*4,PRE+i*4);put(m,POSTTABLE+i*4,POST+i*4)
    m[OWNER+16]=c.flags;m[OWNER+19]=c.pre&255;m[OWNER+20]=c.post&255
    for off,value in((32,0x40),(36,0x11),(40,0x22),(44,c.seed%256),(52,0x80),(56,0x100),
                      (76,ACTOR),(96,VIS if c.visibility else 0),(104,ATTACH),(108,list_pointer(c)),(116,VERTEX)):
        put(m,OWNER+off,value)
    m[OWNER+51]=c.seed&255;m[OWNER+60]=c.env_mode&255;m[OWNER+61]=c.prim_mode&255
    for i in range(8):m[OWNER+64+i]=(i*23+c.seed*17+9)&255
    m[OWNER+67]=c.alpha;m[OWNER+71]=c.alpha2;m[OWNER+80]=c.seed&255;m[OWNER+81]=(c.seed>>2)&255;m[OWNER+112]=c.count
    for i in range(3):put(m,OWNER+84+i*4,0x3F800000+i*0x100000)
    put(m,VIS+2,c.mask,2)
    for i in range(4):put(m,ATTACH+0x3E8+4*i,0x72000+i*0x100)
    for i in range(256):put(m,list_pointer(c)+4*i,0x0F000000+i*0x20)
    return m
def color_values(target,args):
    inp=args[4:8];direct=args[8:12];scale=args[12]&255;mode=args[13]&255
    if target==ECOLOR:
        if mode==2:return direct
        if mode==0:return(0,0,0,0)
        if mode==1:return(0,0,0,direct[3])
        return tuple((v*scale)>>8 for v in inp[:3])+(0,)
    if mode in(2,3):return inp
    if mode==13:return inp[:3]+(0,)
    if mode==0:return(0,0,0,0)
    if mode==1:return(scale,scale,scale,0)
    if mode in(7,12):return(0,0,0,direct[3])
    if mode==8:return(0,0,0,inp[3])
    if mode==6:return inp[:3]+(direct[3],)
    if mode==10:return direct
    if mode==11:return direct[:3]+(inp[3],)
    if mode==9:return(scale,scale,scale,direct[3])
    return(scale,scale,scale,(inp[3]*direct[3])>>8)
def helper_role(t):return'pre'if PRE<=t<PRE+16 else'post'if POST<=t<POST+16 else t
def expose(roles,t,a):
    role=helper_role(t)
    if role=='pre':roles.update(sync=(a[3],1),accepted=(a[4],1))
    elif t==ECOLOR:roles.update({f'e{i}':(p,2)for i,p in enumerate(a[:4])})
    elif t==PCOLOR:roles.update({f'p{i}':(p,2)for i,p in enumerate(a[:4])})
    elif t in(PRIM,ENV,MATERIAL,TEXTURE):roles['sync']=(a[-1],1)
    elif role=='post':roles['sync']=(a[3],1)
def provider(m,c,t,a,ordinal,roles,connected=False):
    role=helper_role(t)
    if t in(ECOLOR,PCOLOR):
        for p,value in zip(a[:4],color_values(t,a)):put(m,p,value,2)
        if connected:return
    # All later providers can retain and rewrite every previously escaped object.
    if c.mutation&1:
        for key,(p,n)in roles.items():
            if key=='accepted':value=c.accepted
            elif n==1:value=(ordinal+c.seed)&1
            else:value=(0x8000 if ordinal&1 else 0)+ordinal*37+c.seed
            put(m,p,value,n)
    if role=='pre':put(m,a[4],c.accepted,1)
    if c.mutation&2:
        # Change public inputs after every relevant helper. All accesses remain valid.
        m[OWNER+16]^=0x46;m[OWNER+51]^=0x55
        m[OWNER+67]^=0x80;m[OWNER+71]^=0x40
        put(m,OWNER+44,(get(m,OWNER+44)+1)&255)
        put(m,TABLE+get(m,OWNER+44)*8+4,0xA5000000+ordinal)
        m[PAGE]=(m[PAGE]+1)&3
        put(m,ATTACH+0x3E8+4*m[PAGE],0x73000+ordinal*0x10)
    if role not in('pre','post')and t not in(ECOLOR,PCOLOR):
        put(m,a[0],0xA0000000|ordinal);put(m,a[0]+4,0xB0000000|t&0xFFFF)
    return u32(a[0]+8)if role in('pre','post')or t not in(ECOLOR,PCOLOR)else 0xDEADBEEF
def reference(initial,c,connected=False,home=None):
    m=dict(initial);home=STACK+c.phase if home is None else home;sync=home-5;accepted=home-23
    env=tuple(home-i for i in(8,10,12,14));prim=tuple(home-i for i in(16,18,20,22))
    roles={};calls=[];snapshots=[];out=OUTPUT;ordinal=0
    put(m,sync,1,1)
    def call(t,a):
        nonlocal ordinal
        a=tuple(map(u32,a));expose(roles,t,a);calls.append((t,a));ordinal+=1
        # Newly exposed uninitialized output bytes are not native C observations.
        snapshots.append(tuple((key,p,n,get(m,p,n))for key,(p,n)in sorted(roles.items())if key=='sync'or(key=='accepted'and helper_role(t)!='pre')or key.startswith('e')and t!=ECOLOR or key.startswith('p')and t!=PCOLOR))
        return provider(m,c,t,a,ordinal,roles,connected)
    pre=s8(m[OWNER+19])
    if pre!=-1:
        out=call(get(m,PRETABLE+pre*4),(out,OWNER,s16(c.view),sync,accepted))
        if m[accepted]==0:return m,calls,out,snapshots
    if m[OWNER+16]&8:
        visibility=get(m,OWNER+96)
        if visibility and not(get(m,visibility+2,2)&(1<<(s16(c.view)&31))):return m,calls,out,snapshots
    out=call(FLAGS,(out,get(m,OWNER+36),get(m,OWNER+40)))
    call(ECOLOR,(*env,*[m[OWNER+64+i]for i in range(8)],255,s8(m[OWNER+60])))
    call(PCOLOR,(*prim,*[m[OWNER+64+i]for i in range(8)],255,s8(m[OWNER+61])))
    out=call(PRIM,(out,*[s16(get(m,p,2))for p in prim],sync))
    out=call(ENV,(out,0,0,*[s16(get(m,p,2))for p in env],sync))
    out=call(MATERIAL,(out,m[OWNER+51],sync))
    index=get(m,OWNER+44);flags=get(m,OWNER+32)|0x82C00|get(m,OWNER+52)|get(m,OWNER+56)
    out=call(TEXTURE,(out,flags,get(m,TABLE+index*8+4)|get(m,TABLE+index*8),sync))
    flags=m[OWNER+16]
    if flags&2:out=call(LIGHT,(out,OWNER+252,m[OWNER+81],get(m,OWNER+76),m[OWNER+80],s16(c.view),OWNER+84,1 if flags&4 else 0,0))
    def emit(a,b):
        nonlocal out
        put(m,out,a);put(m,out+4,b);out=u32(out+8)
    emit(0xE7000000,0);emit(0xF8000000,255)
    put(m,out,0xDB06000C);put(m,out+4,get(m,get(m,OWNER+104)+0x3E8+m[PAGE]*4));out+=8
    emit(0xDB060004,get(m,OWNER+116))
    translucent=m[OWNER+67]<255 or m[OWNER+71]<255
    put(m,out,0xDB060020);flags=m[OWNER+16]
    segment=(0x80083A40 if flags&64 else 0x80083740)if translucent else(0x80083BC0 if flags&64 else 0x800838C0)
    put(m,out+4,segment);out+=8
    index=0
    while index<m[OWNER+112]:
        put(m,out,0xDE000000);put(m,out+4,get(m,get(m,OWNER+108)+index*4));out+=8;index+=1
        assert index<=255
    post=s8(m[OWNER+20])
    if post!=-1:out=call(get(m,POSTTABLE+post*4),(out,OWNER,s16(c.view),sync))
    return m,calls,out,snapshots
class Oracle(FactoryOracle):
    def __init__(self,words,m,c,entry=ENTRY,connected=None):
        self.roles={};self.snapshots=[];self.ordinal=0
        super().__init__(words,m,c,entry=entry,s={},connected=connected,arguments=(OUTPUT,OWNER,c.view))
    def record_call(self,t):
        role=helper_role(t);count=5 if role=='pre'else 4 if role=='post'else{ENTRY:3,FLAGS:3,ECOLOR:14,PCOLOR:14,PRIM:6,ENV:8,MATERIAL:3,TEXTURE:4,LIGHT:9}[t]
        a=tuple(map(u32,self.arguments(count)));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==ENTRY:return
        expose(self.roles,t,a);self.ordinal+=1
        self.snapshots.append(tuple((key,p,n,get(self.memory,p,n))for key,(p,n)in sorted(self.roles.items())if key=='sync'or(key=='accepted'and role!='pre')or key.startswith('e')and t!=ECOLOR or key.startswith('p')and t!=PCOLOR))
    def hook(self,t):
        a=self.calls[-1][1];value=provider(self.memory,self.case,t,a,self.ordinal,self.roles)
        for i in range(4):self.put(self.r[29]+i*4,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi=self.lo=0xA5000010;self.r[2]=u32(value)
@lru_cache(None)
def helper_data():
    rom=(r.R/'conker/conker.us.bin').read_bytes();return dict(zip(range(0x80082B20,0x80082B20+189088),rom[0x2275E0:0x2275E0+189088]))
def truth():return struct.unpack('>272I',(r.O/'original-func_15157420.bin').read_bytes())
def load(label='selected'):
    b,refs=r.payload((target_packet.ROOT/target_packet.MANIFEST['object']if label=='production'else r.O/(label+'-owner.o')),r.FN);syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    return tuple(r.bound_blob(b,refs,syms))
def corpus():
    for seed in range(512):
        yield Case(view=seed&3,flags=(seed>>2)&0xFF,pre=(-1,0,1,3)[seed>>3&3],post=(-1,0,2,3)[seed>>5&3],accepted=seed%5!=0,
            visibility=seed>>4&1,mask=(0,1,5,15)[seed>>2&3],env_mode=(seed%16)-1,prim_mode=(seed//4%16)-1,
            alpha=seed&255,alpha2=(seed*73)&255,count=(0,1,2,7)[seed>>1&3],page=seed>>3&3,mutation=seed>>5&3,seed=seed,phase=(seed&1)*8)
    for seed,(view,flags,pre,post,alpha,alpha2,count,mutation)in enumerate(itertools.product((0,3),(0,6,72),(-1,0),(-1,1),(254,255),(254,255),(0,1,255),(0,3))):
        yield Case(view=0xABCD0000|view,flags=flags,pre=pre,post=post,alpha=alpha,alpha2=alpha2,count=count,mutation=mutation,seed=seed+512)
def compare(c,images,connected=False):
    initial=fixture(c);expected,calls,answer,snapshots=reference(initial,c,connected);code={}
    if connected:
        # Original color jump tables live in protected Game data.
        for p,v in helper_data().items():
            if 0x800A5648<=p<0x800A56A0:initial[p]=expected[p]=v
        for fn in('func_151441A4','func_151442FC'):
            va=int(fn[5:],16);blob=(r.O/('original-'+fn+'.bin')).read_bytes();code.update(zip(range(va,va+len(blob),4),struct.unpack('>'+str(len(blob)//4)+'I',blob)))
    models=[]
    for label,words in images:
        m=Oracle(words,initial,c,connected=code).run()
        assert m.calls==calls,('Calls',label,c,m.calls,calls)
        assert m.snapshots==snapshots,('Escaped snapshots',label,c,m.snapshots,snapshots)
        assert m.r[2]==answer,('Return',label,c,m.r[2],answer)
        assert public(m.memory)==public(expected),('Public',label,c,[(hex(p),v,expected.get(p))for p,v in public(m.memory).items()if v!=expected.get(p)][:8])
        models.append(m)
    traces=[[e for e in m.trace if not STACK-4096<=e[1]<STACK+4096]for m in models]
    assert all(t==traces[0]for t in traces),('Access order',c)
    return models
def caller_screen(images):
    rom=(r.R/'conker/conker.us.bin').read_bytes();windows=((0x151677D8,0x15167800),(0x15167894,0x151678B8));count=0
    for offset in(0x230A68,0x230EE0,0x2311EC):assert struct.unpack_from('>I',rom,offset)[0]==ENTRY
    for kind,view,mutation,column in itertools.product(range(2),(0,3),(0,3),(54,76,91)):
        c=Case(view=view,mutation=mutation,pre=0,post=1,seed=count);initial=fixture(c);slot=0xB0000;initial.update({slot+i:0 for i in range(4)})
        descriptor=0x8008B4A8+column*52;put(initial,descriptor+8,ENTRY);expected,calls,answer,snapshots=reference(initial,c);put(expected,slot,get(initial,OWNER+8))
        pc,end=windows[kind];body=struct.unpack_from('>'+str((end-pc)//4)+'I',rom,pc-0x15000000+0x2D4B0)
        for label,words in images:
            code=dict(zip(range(ENTRY,ENTRY+1088,4),words));code[end]=0;m=Oracle(body,initial,c,entry=pc,connected=code)
            m.r[16]=OWNER;m.r[17]=slot;m.r[19]=OUTPUT;m.r[20]=descriptor;m.r[22]=view;m.code=WindowCode(m.code,m);m.code.ends=(end,)
            try:m.run()
            except WindowBoundary:pass
            else:raise AssertionError('Missing dispatcher boundary')
            assert(public(m.memory),m.calls,m.r[2],m.snapshots)==(public(expected),[(ENTRY,(OUTPUT,OWNER,view))]+calls,answer,snapshots),(kind,c,column,label)
        count+=1
    return count
def main():
    target_packet.prepare()
    label='production'if target_packet.installed()else'selected'
    images=[('original',truth()),(label,load(label))];count=0
    for c in corpus():compare(c,images);count+=1
    connected=0
    for mode,view in itertools.product(range(16),(0,3)):
        compare(Case(view=view,env_mode=mode,prim_mode=mode,seed=mode),images,True);connected+=2
    aliases=0
    for list_count in(1,7,255):compare(Case(alias=1,count=list_count),images);aliases+=1
    callers=caller_screen(images);controls=[]
    for label,i,w in(('wrong-color-field',49,truth()[49]^1),('wrong-material',123,truth()[123]^1),('wrong-segment',176,truth()[176]^4),('wrong-display-list',243,truth()[243]^4)):
        bad=list(truth());bad[i]=w
        try:compare(Case(flags=6,pre=0,post=1,mutation=3,seed=17),[(label,bad)])
        except(AssertionError,KeyError,ValueError):controls.append(label)
        else:raise AssertionError(('Ineffective control',label,i))
    report=dict(function=r.FN,cases=count,executions=count*2,connected_original_color86_and120_executions=connected,original_dispatcher_windows=2,registered_resource_types=[54,76,91],caller_cases=callers,guest_alias_cases=aliases,
        all_public_bytes_calls_returns_access_order_and_initialized_escaped_snapshots=True,all256_alpha_values=True,loop_count255=True,
        valid_views0_through3_and_upper_register_bits=True,callback_rejection_and_visibility_gates=True,
        late_owner_texture_page_and_escaped_output_mutations=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
