"""Full original 119-word hit scan and actual status-reset tail with popup."""
from dataclasses import replace
import itertools,json,struct
from tools.tests import game_number_popup_151bf340_execution as e
from tools.experiments import game_number_popup_151bf340_match as p
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
HIT=0x151becb8;OWNER=0x80000;ACTORS=0x800cc2d0
PRED,BOUNDS,DIST,SET,SOUND,POSITION,FACTORY=0x151bee94,0x1515c1a0,0x15143e64,0x15085710,0x10010f30,0x151bf0c8,0x151beee0
AFTER,FLUSH=0x1509c3a0,0x151d8de8
GATE,SCENE,SAVED=0x800d18a8,0x800be9f0,0x800be9f4
bits=lambda x:struct.unpack('>I',struct.pack('>f',x))[0]
floating=lambda x:struct.unpack('>f',struct.pack('>I',x))[0]
def fixture(c,active,mode):
    m=e.fixture(c)
    for base,n in((OWNER-16,0x170),(ACTORS,26*812),(GATE,1),(SCENE,8)):m.update({base+i:(i*13+91)&255 for i in range(n)})
    for j in range(26):
        e.put(m,ACTORS+812*j,int(j==active));m[ACTORS+812*j+4]=7;m[ACTORS+812*j+0x127]=j
    for off,v in((1,c.owner&255),(12,c.selector),(16,16),(72,mode),(283,19),(304,77)):m[OWNER+off]=v
    for off in(84,88,92,288,292,296,300):e.put(m,OWNER+off,0)
    e.put(m,OWNER+96,0x80000001);e.put(m,OWNER+252,0x92345678);m[GATE]=1;e.put(m,SCENE,1);return m
class Oracle(e.Oracle):
    def __init__(self,body,leaf,c,memory,entry=HIT,arguments=(OWNER,)):
        self.outer=set((PRED,BOUNDS,DIST,SET,SOUND,POSITION,FACTORY,AFTER,FLUSH,e.ENTRY));self.hit=False
        super().__init__(body,c,memory,entry=entry,connected=dict(zip(range(e.ENTRY,e.ENTRY+1244,4),leaf)),arguments=arguments)
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(1,60):
            a,b=floating(self.f[fs]),floating(self.f[ft]);assert a in(-1.,0.,1.,43.)and b in(0.,1.,43.)
            if fn==1:self.f[fd]=bits(a-b)
            else:self.condition=a<b;self.fcsr=(self.fcsr&~0x800000)|(0x800000 if self.condition else 0)
            self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        if t not in self.outer:return super().record_call(t)
        counts={PRED:1,BOUNDS:4,DIST:1,SET:3,SOUND:5,POSITION:1,FACTORY:9,AFTER:0,FLUSH:0,e.ENTRY:2};a=tuple(self.arguments(counts[t]))
        if t==FACTORY:a=(self.f[12],*a[1:])
        self.calls.append((t,a));self.call_observations.append((self.fcsr,b''));self.events.append(('CALL',t,a))
    def hook(self,t):
        if t not in self.outer:return super().hook(t)
        a=self.calls[-1][1];answer=0
        if t==PRED:answer=e.read(self.memory,a[0])
        elif t==BOUNDS:
            for j in range(3):e.put(self.memory,a[1]+4*j,0)
            e.put(self.memory,a[2],bits(1.));e.put(self.memory,a[3],bits(1.))
        for j in range(max(4,len(a))):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.r[2]=answer;self.f[:20]=[0x3f000000+j for j in range(20)]
        if t==DIST:self.f[0]=0
        self.hi,self.lo=0xa5000010,0xa5000011
def literal(m):return(m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.memory,m.calls,m.call_observations,m.trace)
def main():
    e.prepare();programs=e.streams();body=e.helper('caller-hit',119);cases=windows=0;coverage=set()
    for active,mode,view,effect,rm in itertools.product((-1,0,25),(0,1,2,3,255),(0,255),(0,7),range(4)):
        c=e.Case(value=21,selector=0x87,owner=0x91,view=view,effects=effect,fcsr=rm,phase=8*(cases&1),parent=cases&1,model=(cases>>1)&1,glyphs=cases%4)
        initial=fixture(c,active,mode);frame=e.STACK+c.phase-176;calls=[];obs=[];csr=c.fcsr;want_public=e.public(initial,c)
        def call(t,a):calls.append((t,tuple(map(e.U,a))));obs.append((csr,b''))
        for j in range(26):
            actor=ACTORS+812*j;call(PRED,(actor,))
            if j!=active:continue
            call(BOUNDS,(actor,frame+140,frame+156,frame+152));call(DIST,(frame+128,));csr|=0x800000
            call(SET,(j,3,77));call(SOUND,(0x511,32000,64,0,0));call(e.ENTRY,(c.selector,c.owner))
            want=e.reference(initial,replace(c,fcsr=csr),home=e.STACK+c.phase-176);calls.extend(want['calls']);obs.extend(want['observations']);want_public.update(want['public']);csr=want['fcsr']
            call(POSITION,(OWNER+292,));call(FACTORY,(0,OWNER+84,0x92345678,19,mode if mode in(1,2)else 0,16,0x80000001,c.selector,c.owner))
        machines=[Oracle(body,leaf,c,initial).run()for leaf in programs];a,b,n=machines
        for m in machines:
            assert e.public(m.memory,c)==want_public and m.calls==calls and m.call_observations==obs and m.fcsr==csr,(active,mode,view,effect,rm,'caller',m.calls,calls)
            assert m.r[2]==int(active<0);coverage|={v for v in m.visits if HIT<=v<HIT+476}
        assert e.ABI_state(a)==e.ABI_state(b)==e.ABI_state(n)and a.memory==b.memory==n.memory
        assert literal(a)==literal(n);cases+=1
    # Exact original branch/call/delay/continuation tail. Earlier 402 words
    # of this other caller remain outside this bounded integration claim.
    original=e.helper('caller-status',426);start=0x15008184;tail=original[(start-0x15007b3c)//4:];assert len(tail)==24
    for gate,scene,value,view in itertools.product((0,1,255),(1,34),(0,21,101),(0,255)):
        c=e.Case(value=value,selector=255,owner=1,view=view,effects=7);initial=fixture(c,-1,0);initial[GATE]=gate;e.put(initial,SCENE,scene);home=e.STACK-56;e.put(initial,home+20,0xdead0000)
        want=dict(initial);calls=[];obs=[]
        if gate and scene!=34:
            want[GATE]=0;calls.append((e.ENTRY,(255,1)));obs.append((c.fcsr,b''));child=e.reference(want,c,home=home);want.update(child['public']);calls.extend(child['calls']);obs.extend(child['observations'])
        calls.extend(((AFTER,()),(FLUSH,())));obs.extend(((c.fcsr,b''),(c.fcsr,b'')));e.put(want,SAVED,scene)
        machines=[]
        for leaf in programs:
            m=Oracle(tail,leaf,c,initial,entry=start,arguments=(0,));m.r[29]=home;m.before[29]=e.STACK;m.initial_gpr[29]=e.STACK;m.run();machines.append(m)
            assert e.public(m.memory,c)==e.public(want,c)and m.calls==calls and m.call_observations==obs,(gate,scene,value,view,'tail')
        a,b,n=machines;assert e.ABI_state(a)==e.ABI_state(b)==e.ABI_state(n)and a.memory==b.memory==n.memory and literal(a)==literal(n);windows+=1
    report=dict(full_original_hit_scan_cases=cases,full_original_hit_scan_words=119,full_hit_scan_words_reached=len(coverage),status_tail_cases=windows,status_tail_words=24,status_tail_entry=hex(start),incoming_edges=2,original_status_preceding_402_words_not_claimed=True,ignored_result_and_live_u8_s32_arguments_qualified=True,full_leaf_connected_both_callers=True,three_stream_private_public_calls_saved_roles_FP_equal=True,original_normalized_full_literal_states_equal=True,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
