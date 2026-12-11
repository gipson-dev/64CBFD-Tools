"""Qualify the actual six-byte Header neighbor; no extra matching credit."""
from tools.tests.game_callback_effect_pair_15070d24_match_native import build_run,fmt
from tools.tests.game_callback_effect_pair_15070d24_match_guest import *
from tools.tests.game_callback_effect_pair_15070d24_match_interfaces import prefix
NEIGHBOR=0x15070224


@dataclass(frozen=True)
class NeighborCase(Case):
    pass


def cases(native=False):
    n=0
    positions=((1.25,-2.5,3.75),(-17.9,32767.75,-32768.5),(2147483520.,-2147483648.,0.))
    for mutation,r,pos,outcome in itertools.product(range(8),(0,1,2,3,4,5,6,200,201,0x7fffffff,0x80000000,0xffffffff),positions,(0,1)):
        yield NeighborCase(index=n,opcode=U(n*0x80000001),randoms=(r,U(r+0x80000001),0,0),position=tuple(bits(v)for v in pos),mutation=mutation,outcome=outcome,phase=(n&1)*8,seed=n);n+=1
    if not native:
        for axis,v in itertools.product(range(3),SPECIAL):
            p=list(Case().position);p[axis]=v;yield NeighborCase(index=n,position=tuple(p),mutation=n%8,phase=(n&1)*8,seed=n);n+=1


def initial(c):
    m=fixture(c)
    for actor,values in((ACTOR,c.position),(OTHER,tuple(bits(v)for v in(-4.5,5.5,-6.5)))):
        for i,v in enumerate(values):put(m,actor+20+4*i,v)
    return m


def changes(m,c,n):
    if c.mutation&1 and n==0:put(m,CURRENT,OTHER)
    if c.mutation&2 and n==0:
        a=read(m,CURRENT)
        for i,v in enumerate((17.75,-29.5,31.25)):put(m,a+20+4*i,bits(v))
    if c.mutation&4 and n==1:
        a=read(m,CURRENT)
        for i,v in enumerate((123.5,-321.5,222.5)):put(m,a+20+4*i,bits(v))


class NeighborMachine(Machine):
    def __init__(self,w,c):
        super().__init__(w,c,initial(c),entry=NEIGHBOR)
    def record_call(self,t):
        assert t in(RNG,FACTORY);a=tuple(map(U,self.arguments(0 if t==RNG else 11)));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==FACTORY:self.observations.append((bytes(self.memory[a[0]+i]for i in range(6)),vector(self.memory,a[1])))
    def hook(self,t):
        n=len(self.calls)-1;a=self.calls[-1][1];changes(self.memory,self.case,n)
        if t==FACTORY:
            for i in range(6):self.memory[OUTPUT+i]=self.memory[a[0]+i]
            for i in range(12):self.memory[OUTPUT+8+i]=self.memory[a[1]+i]
        for i in range(max(4,len(a))):put(self.memory,self.r[29]+4*i,0xb5000000+n*256+i)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=OUTPUT+32 if self.case.outcome else 0
        if t==RNG:self.r[2]=self.case.randoms[n]


def expected(c):
    m=initial(c);changes(m,c,0);actor=read(m,CURRENT);pos=tuple(trunc(floating(v))for v in vector(m,actor+20));changes(m,c,1)
    return m,pos,c.randoms[0]%5+4,c.randoms[1]%3+4


def native_prepare():
    rows=[]
    for c in cases(True):
        end,pos,timer,count=expected(c)
        finals=(*vector(end,ACTOR+20),*vector(end,OTHER+20),1 if read(end,CURRENT)==ACTOR else 2)
        rows.append('{'+fmt((c.opcode,c.mutation,c.outcome,c.seed,*c.randoms[:2]))+',{'+fmt(c.position)+'},{'+fmt(pos)+'},'+fmt((timer,count))+',{'+fmt(finals)+'}}')
    support='''
struct TestCase{u32 opcode,mutation,outcome,seed,r0,r1,position[3],want[3],timer,count,finals[7];};
static const struct TestCase cases[]={
'''+',\n'.join(rows)+'''\n};\n'''+r'''
typedef struct{u8 prefix[32];struct127 actor;u8 tail[32];}Storage;
static Storage instances[2],before[2];static struct127*actorA,*actorB;
static const struct TestCase*active;static u32 calls,error;static volatile u32 addressIndex;static struct225 result;
struct127*D_800D154C;
static f32 fromBits(u32 b){union{u32 u;f32 f;}v;v.u=b;return v.f;}
static u32 toBits(f32 f){union{u32 u;f32 f;}v;v.f=f;return v.u;}
static void fill(void*p,u32 n,u32 seed){u32 i;for(i=0;i<n;i++)((u8*)p)[i]=(u8)(i*29+seed*11+90);}
static void setPosition(struct127*a,const u32*p){a->x_position=fromBits(p[0]);a->y_position=fromBits(p[1]);a->z_position=fromBits(p[2]);}
s32 func_150ADA20(void){u32 n=calls++;if(n>1){error=11;return 0;}
 if((active->mutation&1)&&n==0)D_800D154C=actorB;
 if((active->mutation&2)&&n==0){D_800D154C->x_position=17.75f;D_800D154C->y_position=-29.5f;D_800D154C->z_position=31.25f;}
 if((active->mutation&4)&&n==1){D_800D154C->x_position=123.5f;D_800D154C->y_position=-321.5f;D_800D154C->z_position=222.5f;}
 return(s32)(n?active->r1:active->r0);
}
struct225*func_151602C0(Header*h,Header2*p,s32 count,s32 a3,s32 a4,s32 a5,u8 a6,u8 a7,s32 a8,u8 a9,s32 context){
 if(calls++!=2||h->unk0!=3||h->unk1!=-1||(u32)(u16)h->unk2!=active->timer||h->unk4!=0||(u32)count!=active->count||a3!=255||a4!=255||a5!=255||a6!=255||a7!=0||a8!=0||a9!=255||context!=1)error=11;
 if((u32)p->unk0!=active->want[0]||(u32)p->unk4!=active->want[1]||(u32)p->unk8!=active->want[2])error=11;
 return active->outcome?&result:0;
}
static s32 run(void){u32 n,i,j,selected;struct127*a;
 for(n=0;n<sizeof(cases)/sizeof(cases[0]);n++){
  active=&cases[n];addressIndex=n&1;selected=addressIndex;actorA=&instances[selected].actor;actorB=&instances[selected^1].actor;
  for(i=0;i<2;i++)fill(&instances[i],sizeof(instances[i]),active->seed);
  setPosition(actorA,active->position);actorB->x_position=-4.5f;actorB->y_position=5.5f;actorB->z_position=-6.5f;
  before[0]=instances[0];before[1]=instances[1];D_800D154C=actorA;calls=error=0;func_15070224((s32)active->opcode);
  if(error||calls!=3||D_800D154C!=(active->finals[6]==1?actorA:actorB))return 11;
  for(i=0;i<2;i++){a=i?actorB:actorA;if(toBits(a->x_position)!=active->finals[i*3]||toBits(a->y_position)!=active->finals[i*3+1]||toBits(a->z_position)!=active->finals[i*3+2])return 11;}
  for(i=0;i<2;i++)for(j=0;j<sizeof(instances[i]);j++)if(!(j>=52&&j<64)&&((u8*)&instances[i])[j]!=((u8*)&before[i])[j])return 12;
 }
 return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
    return prefix(),definition(SELECTED.read_text(),'func_15070224'),support,len(rows)


def main():
    dest=O/'neighbor-v25.json';assert not dest.exists()
    original=tuple(struct.unpack('>55I',(O/'func_15070224-original-v17.bin').read_bytes()))
    streams=(original,tuple(bound_blob(*payload(RAW,'func_15070224'),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v15-generic.o','func_15070224'),SYMBOLS)))
    assert streams[0]==streams[1]==streams[2]
    count=0;seen=set()
    for c in cases():
        public,pos,timer,amount=expected(c);ms=[NeighborMachine(w,c).run()for w in streams];home=STACK+c.phase-88
        for m in ms:
            assert[m.calls[i][0]for i in range(3)]==[RNG,RNG,FACTORY]
            assert m.calls[-1][1]==(home+80,home+68,amount,255,255,255,255,0,0,255,1)
            header,actualpos=m.observations[0];assert(header[:5],actualpos)==(bytes((3,255,timer>>8,timer&255,0)),pos)
            for a,v in public.items():
                if not STACK-512<=a<STACK+256 and not OUTPUT<=a<OUTPUT+20:assert m.memory[a]==v,(c,hex(a))
        assert full(ms[0])==full(ms[1])==full(ms[2]);seen.update(ms[0].visits);count+=1
    assert len(seen&set(range(NEIGHBOR,NEIGHBOR+220,4)))==55
    cuts=0;c=next(cases());good=NeighborMachine(original,c).run()
    for at in range(good.all_accesses):
        pair=[]
        for w in(streams[0],streams[2]):
            m=NeighborMachine(w,c);m.cut=at
            try:m.run()
            except AccessBoundary:pass
            else:raise AssertionError('Cut did not fire')
            assert m.all_accesses==at;pair.append(m)
        assert full(pair[0])==full(pair[1]);cuts+=1
    head,body,support,nativecount=native_prepare();profiles=[]
    for opt in('-O0','-O2','-O3'):
        row=build_run(head,body,support,'neighbor-v25-'+opt[1:],opt);assert row['exit']==0,row;profiles.append(row)
    controls={'wrong_timer':body.replace('% 5U','% 4U'),'wrong_position':body.replace('(s32)D_800D154C->z_position','(s32)D_800D154C->y_position'),'wrong_factory_range':body.replace('% 3U','% 2U'),'wrong_kind':body.replace('header.unk0 = 3','header.unk0 = 2'),'wrong_context':body.replace('0, 0, 255, 1','0, 0, 255, 0')};negatives=[]
    for name,bad in controls.items():
        assert bad!=body;row=build_run(head,bad,support,'neighbor-v25-bad-'+name,'-O2');assert row['exit']==11,(name,row);negatives.append(name)
    result=dict(passed=True,complete_original_raw_padded_55word_neighbor_identical=True,guest_cases=count,guest_executions=count*3,all55_words_visited=True,original_padded_access_cut_pairs=cuts,native_cases_per_profile=nativecount,profiles=profiles,effective_normal_exit11_controls=negatives,actual_Header6_Header2_12_and_current_actor_positions=True,first_rng_provider_changes_and_integer_snapshot_before_second_rng=True,only_initialized_Header_fields_compared=True,strict_aliasing_LTO_all_UBSan_and_two_actor_canaries=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main()
