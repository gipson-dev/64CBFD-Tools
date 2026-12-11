"""SDK32 strict-aliasing/LTO bounds checks with defined ordinary failure controls."""
from tools.tests.game_framebuffer_bounds_150ce200_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command

def defined(c):
    if not(c.state and c.identity==c.owner_identity and c.matrix and c.project):return True
    m=fixture(c);mutation(m,c,TRANSFORM);mutation(m,c,PROJECT);x,y=floating(c.x),floating(c.y);inv=floating(c.inverse);dx=F(floating(read(m,DATA+8))*inv);dy=F(floating(read(m,DATA+12))*inv)
    return all(math.isfinite(v)and -2147483648.0<=v<2147483648.0 for v in(F(x-dx),F(y-dy),F(x+dx),F(y+dy)))

def prepare():
    cases=[c for c in corpus()if defined(c)];rows=[]
    for c in cases:
        m,_,answer=reference(c,fixture(c));inputs=[c.state,c.identity,c.owner_identity,c.matrix,c.project,c.flags,c.x,c.y,c.radius_x,c.radius_y,c.inverse,c.selector,c.mutation,c.seed];expected=[answer,read(m,SELECTOR),read(m,OWNER_ADDRESS),m[OWNER_ADDRESS+59],read(m,DATA+8),read(m,DATA+12),m[DATA+20],*[read(m,DATA+24+4*i)for i in range(4)]];rows.append('{'+','.join('0x%Xu'%U(v)for v in inputs+expected[:7])+',{'+','.join('0x%Xu'%U(v)for v in expected[7:])+'}}')
    s=SELECTED.read_text();head=s[:s.index('/* Allocate an owner-linked record')]+s[s.index('extern f32 D_800A07F0[3]'):s.index('/* Validate the owner')];root=definition(s,FN)
    support='''
struct TestCase {u32 state,identity,owner_identity,matrix,project,flags,x,y,radius_x,radius_y,inverse,selector,mutation,seed,answer,wantSelector,wantState,wantIdentity,wantRadiusX,wantRadiusY,wantFlags,corners[4];};
static const struct TestCase cases[]={
'''+',\n'.join(rows)+'''\n};\n'''+r'''
typedef struct {u8 header[24];LargeOwnerPayloadFB600 payload;u8 tail[32];} RecordStorage;
static struct {u8 prefix[32];RecordStorage record;} storage;
static struct {u8 prefix[32];struct127 owner;u8 tail[32];} ownerStorage;
static u8 matrixStorage[0xD40] __attribute__((aligned(8)));
static const struct TestCase *active;
static u32 error,callCount;
f32 D_800A07F0[3]={0.0f,-49.0f,-2.0f};s32 D_80082FA4;
static f32 fromBits(u32 value){union{u32 u;f32 f;}v;v.u=value;return v.f;}
static u32 toBits(f32 value){union{u32 u;f32 f;}v;v.f=value;return v.u;}
static void fill(void *p,u32 size,u32 seed){u32 i;for(i=0;i<size;i++)((u8*)p)[i]=(u8)(i*13+seed*19+165);}
static void mutate(u32 stage){LargeOwnerPayloadFB600*p=&storage.record.payload;
 if(stage==1&&(active->mutation&1)){ownerStorage.owner.interaction_state=0;ownerStorage.owner.unique_id^=90;p->owner=0;p->first=5.25f;p->second=-7.5f;D_80082FA4=(s32)(active->selector^0x13572469u);}
 if(stage==2&&(active->mutation&2)){p->first=2.25f;p->second=3.5f;p->enabled=91;D_80082FA4=(s32)((u32)D_80082FA4^0x24681357u);}
}
void func_15143134(f32 *point,f32 *output,u8 *matrix){
 if(callCount!=0||point!=D_800A07F0||matrix!=matrixStorage+0xD00||toBits(point[0])!=0||toBits(point[1])!=0xC2440000u||toBits(point[2])!=0xC0000000u)error=11;
 callCount++;output[0]=1.25f;output[1]=-2.5f;output[2]=3.75f;mutate(1);
}
s32 func_15144CEC(struct17 *point,f32 *xy,f32 *z,f32 *w,f32 *inverse,volatile u8 selector){
 u32 want=active->selector;if(active->mutation&1)want^=0x13572469u;
 if(callCount!=1||xy!=storage.record.payload.projected||z==w||z==inverse||w==inverse||!z||!w||!inverse||selector!=(u8)want||toBits(point->unk0)!=0x3FA00000u||toBits(point->unk4)!=0xC0200000u||toBits(point->unk8)!=0x40700000u)error=11;
 callCount++;xy[0]=fromBits(active->x);xy[1]=fromBits(active->y);*z=37.0f;*w=46.0f;*inverse=fromBits(active->inverse);mutate(2);return(s32)active->project;
}
static s32 run(void){u32 n,i,good,rect,skip;LargeOwnerPayloadFB600*p;const struct TestCase*c;s32 result;
 for(n=0;n<sizeof(cases)/sizeof(cases[0]);n++){
  c=&cases[n];active=c;error=callCount=0;fill(&storage,sizeof(storage),c->seed);fill(&ownerStorage,sizeof(ownerStorage),c->seed);fill(matrixStorage,sizeof(matrixStorage),c->seed);p=&storage.record.payload;
  ownerStorage.owner.interaction_state=(s32)c->state;ownerStorage.owner.unique_id=(u8)c->owner_identity;ownerStorage.owner.unk1D4=c->matrix?(struct255*)matrixStorage:0;
  p->owner=(u8*)&ownerStorage.owner;p->identity=(u8)c->identity;p->enabled=(u8)c->flags;p->first=fromBits(c->radius_x);p->second=fromBits(c->radius_y);D_80082FA4=(s32)c->selector;
  good=c->state&&c->identity==c->owner_identity&&c->matrix;rect=good&&c->project;
  result=func_150CE200((u8*)&storage.record);
  if(error||(u32)result!=c->answer||callCount!=(good?2u:0u)||(u32)D_80082FA4!=c->wantSelector||(u32)ownerStorage.owner.interaction_state!=c->wantState||ownerStorage.owner.unique_id!=c->wantIdentity||p->enabled!=c->wantFlags||toBits(p->first)!=c->wantRadiusX||toBits(p->second)!=c->wantRadiusY)return 11;
  if(p->owner!=(good&&(c->mutation&1)?0:(u8*)&ownerStorage.owner)||p->identity!=(u8)c->identity||ownerStorage.owner.unk1D4!=(c->matrix?(struct255*)matrixStorage:0))return 11;
  if(rect&&((u32)p->firstX!=c->corners[0]||(u32)p->firstY!=c->corners[1]||(u32)p->lastX!=c->corners[2]||(u32)p->lastY!=c->corners[3]))return 11;
  if(good&&(toBits(p->projected[0])!=c->x||toBits(p->projected[1])!=c->y))return 11;
  for(i=0;i<sizeof(storage);i++){
   skip=(i>=56&&i<61)||(i>=64&&i<72)||i==76||(rect&&i>=80&&i<96)||(good&&i>=96&&i<104);
   if(!skip&&((u8*)&storage)[i]!=(u8)(i*13+c->seed*19+165))return 12;
  }
  for(i=0;i<sizeof(ownerStorage);i++){
   skip=(i>=32&&i<36)||i==91||(i>=500&&i<504);
   if(!skip&&((u8*)&ownerStorage)[i]!=(u8)(i*13+c->seed*19+165))return 13;
  }
  for(i=0;i<sizeof(matrixStorage);i++)if(matrixStorage[i]!=(u8)(i*13+c->seed*19+165))return 14;
 }
 return 0;
}
void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
    return head,root,support,len(cases)

def build_run(head,root,support,label,opt):
    p=O/(label+'.c');exe=O/(label+'.bin');assert not p.exists()and not exe.exists();p.write_text(head+'\n'+root+'\n'+support);args=native_command(opt)+['-fstrict-aliasing','-flto','-fno-builtin','-fmax-errors=3','-fno-diagnostics-show-caret','-o',str(exe),str(p)];q=subprocess.run(args,cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr;q=subprocess.run([str(exe)],capture_output=True,text=True,timeout=60);assert not(q.stdout or q.stderr);return dict(profile=opt,exit=q.returncode,source_SHA256=sha(p),executable_SHA256=sha(exe))
