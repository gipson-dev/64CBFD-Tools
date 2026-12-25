"""Independent complete actor-scan contract and original helper executions."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_actor_resource_hit_scan_151becb8_match as p
from tools.tests.game_actor_resource_hit_scan_151becb8_programs import streams
from tools.tests import game_actor_corner_quad_1506e2cc_reference as old
from tools.tests import game_actor_corner_quad_1506e2cc_fp32 as fp32
ENTRY=p.ENTRY;PRED=0x151bee94;BOUNDS=0x1515c1a0;DISTANCE=0x15143e64;SET=0x15085710;SOUND=0x10010f30;SELECT=0x151bf340;POSITION=0x151bf0c8;FACTORY=0x151beee0
OWNER,ACTORS,END,MARK,PAGE=0x30000,0x800cc2d0,0x800d1548,0x50000,0x50010
STACK,put,read,bits=old.STACK,old.put,old.read,fp32.bits
signed16=lambda n:((n&65535)^32768)-32768
MASKS=(0,1,1<<25,(1<<26)-1,0x2aaaaaa,0x1555555)
VALUES=(0,0x80000000,1,0x80000001,0x3e5b6db7,0xbf000000,0x7f800000,0x7fc12345)
@dataclass(frozen=True)
class Case(old.Case):active:int=0;mode:int=0;preserve_v1:bool=False;distance_override:int=-1
def prepare(*, installed=False):
    source=p.TOOLROOT/'tests/fixtures/game_actor_corner_quad_1506e2cc_f32_sse.c';assert p.sha(source)==json.loads((p.TOOLROOT/'experiments/game_actor_resource_hit_scan_151becb8_manifest.json').read_bytes())['fixture_files'][source.relative_to(p.TOOLROOT).as_posix()]
    if fp32._library is None:
        fp32.O=p.O/'fp-backend';fp32.O.mkdir(exist_ok=True);dst=fp32.O/'f32_sse.c'
        if dst.exists():assert dst.read_bytes()==source.read_bytes()
        else:dst.write_bytes(source.read_bytes())
        receipt=fp32.O/'native64/backend.json';library=fp32.O/'native64/fp32.so'
        if receipt.exists():
            record=json.loads(receipt.read_bytes());assert record['source_sha256']==p.sha(dst)and record['library_sha256']==p.sha(library);fp32._library=fp32.ctypes.CDLL(str(library));fp32._library.f32_operation.argtypes=[fp32.ctypes.c_uint32]*4;fp32._library.f32_operation.restype=fp32.ctypes.c_uint64
        else:fp32.prepare()
    rom = p.R / 'conker/conker.us.bin'
    if installed:
        # The installed-source replay has no private baseline directory.
        manifest = p.TOOLROOT / 'experiments/game_actor_resource_hit_scan_151becb8_manifest.json'
        expected, = json.loads(manifest.read_bytes())['live_inputs']['conker/conker.us.bin']
    else:
        expected = json.loads((p.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    assert p.sha(rom) == expected
    blob = rom.read_bytes()
    for name,entry,count in(('caller',0x151572d0,84),('predicate',PRED,19),('bounds',BOUNDS,41),('distance',DISTANCE,12)):
        at=entry-0x15000000+0x2d4b0;data=blob[at:at+count*4];dst=p.O/('original-'+name+'.bin')
        if dst.exists():assert dst.read_bytes()==data
        else:dst.write_bytes(data)
def fixture(c):
    h=STACK+c.phase;m={h+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for base,size in((OWNER-16,0x170),(ACTORS,26*812),(MARK,17)):m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(size)})
    for i in range(26):
        actor=ACTORS+812*i;active=bool(MASKS[c.active]>>i&1);put(m,actor,1 if active else 0);m[actor+4]=(i*17)%256 if active else 255;m[actor+0x127]=i%4 if active else 255
        for j,off in enumerate((0x14,0x18,0x1c)):put(m,actor+off,VALUES[(c.pattern+j+i)%8]if c.pattern>=4 else bits(float((i*7+j*3)%91-45)))
        for off,value in((0xd2,1+i%4),(0xd4,2+i%3),(0xd6,(i%5)-2)):put(m,actor+off,value,2)
    m[OWNER+1]=(c.pattern*67)&255;m[OWNER+0xc]=(c.pattern*19)&255;m[OWNER+0x10]=0x10 if c.pattern&1 else 0x90;m[OWNER+0x48]=c.mode;m[OWNER+0x11b]=(c.pattern*53)&255;m[OWNER+0x130]=(c.pattern*37)&255
    for i,off in enumerate((0x54,0x58,0x5c,0x120,0x124,0x128,0x12c)):put(m,OWNER+off,bits(float(i*3))if c.pattern<4 else VALUES[(c.pattern+i)%8])
    put(m,OWNER+0x60,0x80000001+c.pattern);put(m,OWNER+0xfc,0xdeada000+c.seed);m[PAGE]=197;return m
def public(m,c):
    h=STACK+c.phase;return{a:v for a,v in m.items()if not h-2048<=a<h+512}
def calc(fn,a,b,csr):
    value,flags=fp32.operation(a,b,fn,csr&3);return value,fp32.update_fcsr(csr,flags)
def predicate(m,actor):return int(m[actor+0x127]!=255 and read(m,actor)!=0 and m[actor+4]!=255)
def gather(m,actor,position,radius,height,csr):
    if m[actor+4]<187 and m[actor+4]!=255:
        r,csr=calc(32,signed16(read(m,actor+0xd2,2))&0xffffffff,0,csr);put(m,radius,r);v,csr=calc(32,signed16(read(m,actor+0xd4,2))&0xffffffff,0,csr);put(m,height,v);put(m,position,read(m,actor+0x14));v,csr=calc(32,signed16(read(m,actor+0xd6,2))&0xffffffff,0,csr);y,csr=calc(0,read(m,actor+0x18),v,csr);put(m,position+4,y);put(m,position+8,read(m,actor+0x1c))
    else:
        put(m,radius,bits(1.));put(m,height,bits(1.))
        for i,off in enumerate((0x14,0x18,0x1c)):put(m,position+4*i,read(m,actor+off))
    return csr
def length(m,vector,csr):
    x,y,z=[read(m,vector+4*i)for i in range(3)];x,csr=calc(2,x,x,csr);y,csr=calc(2,y,y,csr);z,csr=calc(2,z,z,csr);x,csr=calc(0,x,y,csr);x,csr=calc(0,x,z,csr);return calc(4,x,0,csr)
def effects(m,c,n,index,outputs=()):
    if c.effects&1:
        for j,off in enumerate((0x54,0x58,0x5c,0x120,0x124,0x128,0x12c)):put(m,OWNER+off,bits(float((n+j)%23-11)))
        m[OWNER+0x130]=(n*37)&255
    if c.effects&2:
        m[OWNER+0x48]=(0,1,2,3,4,127,255)[n%7];m[OWNER+1]=(n*71)&255;m[OWNER+0xc]=(n*53)&255;m[OWNER+0x11b]=(n*19)&255;m[OWNER+0x10]^=0x10;put(m,OWNER+0xfc,0x80000000+n);put(m,OWNER+0x60,n*17)
    if c.effects&4 and index<25:
        actor=ACTORS+(index+1)*812;put(m,actor,1);m[actor+4]=7;m[actor+0x127]=(n*11)&127
    if c.effects&8:
        for i,address in enumerate(outputs):put(m,address,bits(float((n+i)%9)))
def reference(initial,c,home=None):
    m=dict(initial);h=STACK+c.phase if home is None else home;frame=h-176;csr=c.fcsr;calls=[];obs=[];outputs=[];n=0;noHit=1
    def call(target,args,index,snapshot=()):
        nonlocal n,csr
        n+=1;calls.append((target,args));obs.append((m[PAGE],csr,snapshot))
        if not c.connected or target not in(PRED,BOUNDS,DISTANCE):effects(m,c,n,index,outputs)
        if target in(SET,SOUND,SELECT,POSITION,FACTORY):
            slot=MARK+4*(n&3);put(m,slot,read(m,slot)^(target+sum(args))&0xffffffff);m[PAGE]=n&255
        return n
    for index in range(26):
        actor=ACTORS+index*812;call(PRED,(actor,),index);active=predicate(m,actor)
        if not c.connected:csr=old.csr_effect(c,csr,n)
        if not active:continue
        args=(actor,frame+140,frame+156,frame+152);outputs=list(dict.fromkeys(outputs+list(range(frame+140,frame+152,4))+[frame+156,frame+152]));call(BOUNDS,args,index);csr=gather(m,*args,csr)
        if not c.connected:csr=old.csr_effect(c,csr,n)
        for i in range(3):value,csr=calc(1,read(m,frame+140+4*i),read(m,OWNER+0x124+4*i),csr);put(m,frame+128+4*i,value)
        args=(frame+128,);outputs=list(dict.fromkeys(outputs+list(range(frame+128,frame+140,4))));snapshot=tuple(read(m,frame+128+4*i)for i in range(3));call(DISTANCE,args,index,snapshot);distance,csr=length(m,frame+128,csr)
        if not c.connected:csr=old.csr_effect(c,csr,n)
        if not c.connected and c.distance_override>=0:distance=c.distance_override
        difference,csr=calc(1,distance,read(m,frame+156),csr);hit,csr=calc(60,difference,bits(43.),csr);csr=(csr&~0x800000)|(0x800000 if hit else 0)
        if not hit:continue
        noHit=0;call(SET,(m[actor+0x127],3,m[OWNER+0x130]),index);csr=old.csr_effect(c,csr,n);call(SOUND,(0x511,32000,64,0,0),index);csr=old.csr_effect(c,csr,n);call(SELECT,(m[OWNER+0xc],m[OWNER+1]),index);csr=old.csr_effect(c,csr,n);call(POSITION,(OWNER+0x124,),index,tuple(read(m,OWNER+0x124+4*i)for i in range(3)));csr=old.csr_effect(c,csr,n);mode=m[OWNER+0x48];mode=mode if mode in(1,2)else 0
        args=(read(m,OWNER+0x120),OWNER+0x54,read(m,OWNER+0xfc),m[OWNER+0x11b],mode,m[OWNER+0x10]&0x10,read(m,OWNER+0x60),m[OWNER+0xc],m[OWNER+1]);call(FACTORY,args,index,tuple(read(m,OWNER+0x54+4*i)for i in range(3)));csr=old.csr_effect(c,csr,n)
    return dict(public=public(m,c),calls=calls,observations=obs,fcsr=csr,result=noHit,scratch={frame+off:read(m,frame+off)for off in range(128,160,4)})
@lru_cache(None)
def helper(name,count):return tuple(struct.unpack('>'+str(count)+'I',(p.O/('original-'+name+'.bin')).read_bytes()))
class Oracle(old.Oracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None):
        code={}if connected is None else dict(connected)
        if c.connected:
            for name,at,count in(('predicate',PRED,19),('bounds',BOUNDS,41),('distance',DISTANCE,12)):code.update(zip(range(at,at+4*count,4),helper(name,count)))
        super().__init__(words,replace(c,connected=False),memory=fixture(c)if memory is None else memory,entry=entry,connected=code,arguments=(OWNER,)if arguments is None else arguments);self.c=self.case=c;self.ordinal=0;self.actor_index=0;self.outputs=[]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and(fmt==16 and fn in(0,1,2,4,60)or fmt==20 and fn==32):
            a,b=self.f[fs],self.f[ft];value,self.fcsr=calc(fn,a,b,self.fcsr)
            if fn==60:self.condition=bool(value);self.fcsr=(self.fcsr&~0x800000)|(0x800000 if value else 0)
            else:self.f[fd]=value
            self.fp.append((fn,a,b));self.r[0]=0
        else:super().execute(w)
    def record_call(self,target):
        assert target in(PRED,BOUNDS,DISTANCE,SET,SOUND,SELECT,POSITION,FACTORY),hex(target);count={PRED:1,BOUNDS:4,DISTANCE:1,SET:3,SOUND:5,SELECT:2,POSITION:1,FACTORY:9}[target];args=tuple(self.arguments(count));args=(self.f[12],*args[1:])if target==FACTORY else args;self.calls.append((target,args));self.events.append(('CALL',target,args));self.ordinal+=1
        if target==PRED:self.actor_index=(args[0]-ACTORS)//812;assert 0<=self.actor_index<26
        if target==BOUNDS:self.outputs=list(dict.fromkeys(self.outputs+list(range(args[1],args[1]+12,4))+[args[2],args[3]]))
        if target==DISTANCE:self.outputs=list(dict.fromkeys(self.outputs+list(range(args[0],args[0]+12,4))))
        snapshot=tuple(read(self.memory,args[0]+4*i)for i in range(3))if target in(DISTANCE,POSITION)else tuple(read(self.memory,args[1]+4*i)for i in range(3))if target==FACTORY else();self.call_observations.append((self.memory[PAGE],self.fcsr,snapshot))
    def hook(self,target):
        args=self.calls[-1][1];n=self.ordinal;effects(self.memory,self.c,n,self.actor_index,self.outputs);answer=0;floating=None
        if target==PRED:answer=predicate(self.memory,args[0])
        elif target==BOUNDS:self.fcsr=gather(self.memory,*args,self.fcsr)
        elif target==DISTANCE:
            floating,self.fcsr=length(self.memory,args[0],self.fcsr)
            if self.c.distance_override>=0:floating=self.c.distance_override
        else:
            slot=MARK+4*(n&3);put(self.memory,slot,read(self.memory,slot)^(target+sum(args))&0xffffffff);self.memory[PAGE]=n&255;answer=n&65535 if target==SOUND else 0
        self.fcsr=old.csr_effect(self.c,self.fcsr,n)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):
            if j==3 and self.c.preserve_v1:continue
            self.r[j]=0xa5000000+j+n*256
        self.r[2]=answer;self.f[:20]=[0x3f000000+j+n*31 for j in range(20)]
        if floating is not None:self.f[0]=floating
        self.hi=0xa5000010+n;self.lo=0xa5000011+n;self.condition=bool(self.fcsr&0x800000)
def ABI_state(m):return(m.r[2],tuple(m.r[i]for i in(*range(16,24),26,27,28,29,30,31)),m.f[20:],m.fcsr,m.calls,m.call_observations)
def check(words,c):
    m=Oracle(words,c).run();want=reference(m.initial,c);assert public(m.memory,c)==want['public'],(c,'public');assert m.calls==want['calls'],(c,'calls',m.calls,want['calls']);assert m.call_observations==want['observations'],(c,'context');assert all(read(m.memory,at)==value for at,value in want['scratch'].items()),(c,'escaped scratch homes');assert m.fcsr==want['fcsr']and m.r[2]==want['result'],(c,'result/FP',hex(m.fcsr),hex(want['fcsr']));assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:];return m
def cases():
    for i,(connected,active,pattern,rm,effect)in enumerate(itertools.product((False,True),range(6),range(8),range(4),(0,3,8,15))):yield Case(connected=connected,active=active,pattern=pattern,fcsr=rm,mode=(0,1,2,3,4,127,254,255)[i%8],effects=effect,seed=i%7,phase=8*(i&1),preserve_v1=bool(i&1))
    for active,rm,effect,distance in itertools.product((1,2),range(4),(8,15),(43.,49.,50.)):yield Case(active=active,fcsr=rm,effects=effect,pattern=1,mode=2,preserve_v1=True,distance_override=bits(distance))
def main():
    prepare();programs=streams();count=0;covered=set();helpers={PRED:set(),BOUNDS:set(),DISTANCE:set()};volatile_differences=0
    for c in cases():
        a,b,n=[check(w,c)for w in programs];assert ABI_state(a)==ABI_state(b)==ABI_state(n);assert a.memory==b.memory==n.memory,(c,'physical final RAM');assert a.trace==n.trace,(c,'normalized literal trace');assert a.r==n.r and a.f==n.f and a.hi==n.hi and a.lo==n.lo;volatile_differences+=int(a.r!=b.r);covered|={v for v in a.visits if ENTRY<=v<ENTRY+476}
        for at,size in((PRED,76),(BOUNDS,164),(DISTANCE,48)):helpers[at]|={v for v in a.visits if at<=v<at+size}
        count+=1
    assert len(covered)==119;report=dict(cases=count,executions=count*3,all119_leaf_words_reached=True,original_helper_words_reached={hex(k):len(v)for k,v in helpers.items()},raw_complete_C_ABI_result_public_RAM_callbacks_and_modeled_FP_equal=True,raw_complete_physical_final_memory_equal=True,raw_volatile_return_state_difference_cases=volatile_differences,concrete_callee_retaining_unpassed_V1_exercised=True,normalized_complete_literal_states_and_access_traces_equal=True,all26_actor_slots_and_all9_factory_lanes=True,source_installed=False,matching_credit=0);(p.O/'guest-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
