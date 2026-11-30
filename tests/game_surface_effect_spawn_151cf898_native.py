from tools.experiments import game_surface_effect_spawn_151cf898_packet as target_packet
"""SDK32 source against independent, guest-qualified provider boundary vectors."""
import json,subprocess
from tools.tests import game_surface_effect_spawn_151cf898_guest as g
from tools.experiments import game_surface_effect_spawn_151cf898_compile as m
from tools.tests.test_game_projected_packet_draw import native_command
O=m.O;R=m.R
PREFIX='''#include <ultra64.h>
f32 func_150ADA68(void);
void *func_15149130(s16,s8,s8,s8,u8,u8,s32,u8,s32);
void *memcpy(void *,const void *,u32);
'''
HARNESS=r'''
typedef struct {u32 target,argc,args[9],before,vector[3],packet[4],flags,writeStart,writeCount,answer;} Step;
typedef struct {u32 address,value;} Write;
typedef struct {u32 seed,id,attached,mode,alias,height,lower,first,count,finalHash;} Row;
TABLES
typedef struct {u8 pre[16],padding[0x318];u8 *attachment;u8 tail[0x24],post[16];} NativeOwner;
typedef struct {u8 pre[16];f32 values[4];u8 post[16];} NativeOrigin;
static NativeOwner object;static NativeOrigin origin;
static u8 attachment[0x280],alternate[0x280],output[128],descriptor[16];
f32 D_800AB020,D_800AB024;HeightResult71820 D_800D9860;
static u32 rowIndex,stepIndex,bad,shadowPointer;static f32 *point;static u8 const*packet;
typedef struct {u32 address,n;} Field;static Field fields[64];static u32 fieldCount;
#define OWNER 0x100000u
#define ATT 0x110000u
#define ALT 0x120000u
#define ORIGIN 0x130000u
#define OUTPUT 0x140000u
#define DESC 0x150000u
#define GATE 0x800AB020u
#define FACTOR 0x800AB024u
#define SURFACE 0x800D9860u
#define POINT 0x3FFF0u
#define PACKET 0x3FFD0u
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(f32)==4,"SDK32 ABI");
_Static_assert(sizeof(SurfaceSpawnPoint151CF898)==12&&sizeof(SurfaceSpawnPayload151CF898)==16,"payload ABI");
_Static_assert(sizeof(HeightResult71820)==36&&__builtin_offsetof(HeightResult71820,value)==32,"surface ABI");
_Static_assert(sizeof(NativeOwner)==0x360&&__builtin_offsetof(NativeOwner,attachment)==0x328,"owner ABI");
static u32 bits(f32 f){union{f32 f;u32 u;}v;v.f=f;return v.u;}
static f32 floating(u32 u){union{f32 f;u32 u;}v;v.u=u;return v.f;}
static u32 outaddr(void){return rows[rowIndex].alias==0?OUTPUT:rows[rowIndex].alias==1?OWNER+0x100:ATT+0x100;}
static u8 *address(u32 a){
if(a>=OWNER-16&&a<OWNER+0x350)return(u8*)&object+(a-(OWNER-16));
if(a>=ATT-16&&a<ATT+0x270)return attachment+(a-(ATT-16));
if(a>=ALT-16&&a<ALT+0x270)return alternate+(a-(ALT-16));
if(a>=ORIGIN-16&&a<ORIGIN+32)return(u8*)&origin+(a-(ORIGIN-16));
if(a>=OUTPUT-16&&a<OUTPUT+112)return output+(a-(OUTPUT-16));
if(a>=DESC&&a<DESC+16)return descriptor+(a-DESC);
if(a>=GATE&&a<GATE+4)return(u8*)&D_800AB020+(a-GATE);
if(a>=FACTOR&&a<FACTOR+4)return(u8*)&D_800AB024+(a-FACTOR);
if(a>=SURFACE&&a<SURFACE+36)return(u8*)&D_800D9860+(a-SURFACE);
if(point&&a>=POINT&&a<POINT+12)return(u8*)point+(a-POINT);
bad=1;return descriptor;}
static u32 pointer_value(void){if(object.attachment==attachment+16)return ATT;if(object.attachment==alternate+16)return ALT;if(!object.attachment)return 0;bad=1;return 0xbad0u;}
static void sync_pointer(void){if(shadowPointer==ATT)object.attachment=attachment+16;else if(shadowPointer==ALT)object.attachment=alternate+16;else if(!shadowPointer)object.attachment=NULL;else{bad=1;object.attachment=NULL;}}
static void addfield(u32 a,u32 n){fields[fieldCount].address=a;fields[fieldCount++].n=n;}
static int field(u32 a,u32 *start,u32 *n){u32 i;
if(point&&a>=POINT&&a<POINT+12){*start=POINT+((a-POINT)&~3u);*n=4;return 1;}
for(i=0;i<fieldCount;i++)if(a>=fields[i].address&&a<fields[i].address+fields[i].n){*start=fields[i].address;*n=fields[i].n;return 1;}return 0;}
static u8 byte(u32 a){u32 start,n;
if(a>=OWNER+0x318&&a<OWNER+0x31C)return(u8)(pointer_value()>>(8*(3-(a-OWNER-0x318))));
if(field(a,&start,&n))return*address(start+n-1-(a-start));return*address(a);}
static void writebyte(u32 a,u32 v){u32 start,n;
if(a>=OWNER+0x318&&a<OWNER+0x31C){u32 shift=8*(3-(a-OWNER-0x318));shadowPointer=(shadowPointer&~(255u<<shift))|((v&255u)<<shift);return;}
if(field(a,&start,&n))*address(start+n-1-(a-start))=(u8)v;else*address(a)=(u8)v;}
static void word(u32 a,u32 v){u32 i;for(i=0;i<4;i++)writebyte(a+i,v>>(24-8*i));}
static u32 public_hash(void){static const u32 ranges[][2]={{OWNER-16,0x360},{ATT-16,0x280},{ALT-16,0x280},{ORIGIN-16,48},{OUTPUT-16,128},{DESC,16},{GATE,8},{SURFACE,36}};u32 i,j,h=2166136261u;
for(i=0;i<8;i++)for(j=0;j<ranges[i][1];j++)h=(h^byte(ranges[i][0]+j))*16777619u;return h;}
static void initialize(void){static const u32 ranges[][2]={{OWNER-16,0x360},{ATT-16,0x280},{ALT-16,0x280},{ORIGIN-16,48},{OUTPUT-16,128},{DESC,16},{GATE,8},{SURFACE,36}};const Row*c=rows+rowIndex;u32 i,j;
point=NULL;packet=NULL;fieldCount=0;shadowPointer=0;
addfield(OWNER+0x18,4);for(i=0;i<3;i++)addfield(ORIGIN+4*i,4);addfield(GATE,4);addfield(FACTOR,4);
addfield(SURFACE,4);for(i=4;i<=22;i+=2)addfield(SURFACE+i,2);addfield(SURFACE+24,4);addfield(SURFACE+30,2);addfield(SURFACE+32,4);
addfield(outaddr()+14,2);for(i=0;i<4;i++)addfield(outaddr()+40+4*i,4);
for(i=0;i<8;i++)for(j=0;j<ranges[i][1];j++)writebyte(ranges[i][0]+j,(j*29+c->seed*11+90)&255);
shadowPointer=c->attached?ATT:0;sync_pointer();word(OWNER+0x18,bits(((s32)c->seed-128)*.5f));
writebyte(ATT+0x23D,c->id);writebyte(ALT+0x23D,c->id^85);
word(ORIGIN,bits(((s32)c->seed-128)*.5f));word(ORIGIN+4,bits(20.f));word(ORIGIN+8,bits(((s32)(c->seed%17)-8)*.25f));
word(GATE,c->mode&1?0:DEFAULT_GATE);word(FACTOR,c->mode&1?0:DEFAULT_FACTOR);}
static u32 dispatch(u32 target,u32 argc,u32 const*a){const Row*r=rows+rowIndex;const Step*s;u32 i;
if(stepIndex>=r->count){bad=1;return 0;}s=steps+r->first+stepIndex++;
if(s->target!=target||s->argc!=argc||s->before!=public_hash())bad=1;
for(i=0;i<argc;i++)if(s->args[i]!=a[i])bad=1;
if(s->flags&1){if(!point)bad=1;else for(i=0;i<3;i++)if(bits(point[i])!=s->vector[i])bad=1;}
if(s->flags&2){if(!packet)bad=1;else for(i=0;i<4;i++){union{u8 b[4];u32 u;}v;u32 j;for(j=0;j<4;j++)v.b[j]=packet[4*i+j];if(v.u!=s->packet[i])bad=1;}}
shadowPointer=pointer_value();for(i=0;i<s->writeCount;i++){const Write*w=writes+s->writeStart+i;writebyte(w->address,w->value);}sync_pointer();return s->answer;}
f32 func_150ADA68(void){return floating(dispatch(FRNG,0,NULL));}
s32 func_150ADA20(void){return(s32)dispatch(RNG,0,NULL);}
f32 *func_15144B34(s32 id){u32 a[1]={(u32)id};u32 v=dispatch(POSITION,1,a);if(v!=ORIGIN)bad=1;return origin.values;}
f32 func_15144AA8(s32 id){u32 a[1]={(u32)id};return floating(dispatch(HEADING,1,a));}
f32 sinf(f32 angle){u32 a[1]={bits(angle)};return floating(dispatch(SIN,1,a));}
f32 cosf(f32 angle){u32 a[1]={bits(angle)};return floating(dispatch(COS,1,a));}
s32 func_15046C80(f32*p,u16 selector,f32 lower,HeightResult71820*result){u32 a[4]={POINT,selector,bits(lower),SURFACE};point=p;if(result!=&D_800D9860)bad=1;return(s32)dispatch(QUERY,4,a);}
void *func_15149130(s16 life,s8 first,s8 kind,s8 third,u8 flags,u8 channel,s32 size,u8 priority,s32 context){
u32 a[9]={(u32)(s32)life,(u32)(s32)first,(u32)(s32)kind,(u32)(s32)third,flags,channel,(u32)size,priority,(u32)context};u32 lower[6]={flags&2?95u:35u,(u32)context,(u32)size+40,1,priority,1};u32 v;u8*p;
dispatch(FACTORY,9,a);v=dispatch(ALLOC,6,lower);if(!v)return NULL;if(v!=outaddr())bad=1;p=address(v);
p[14]=(u8)life;p[15]=(u8)((u16)life>>8);p[16]=(u8)first;p[17]=(u8)kind;p[18]=(u8)third;p[13]=flags;p[19]=channel;
{u32 z[2]={v+20,16};dispatch(ZERO,2,z);}return p;}
void *memcpy(void*destination,const void*source,u32 n){u32 a[3]={outaddr()+40,PACKET,n};packet=(const u8*)source;if(destination!=address(a[0]))bad=1;dispatch(COPY,3,a);return destination;}
static int run(void){for(rowIndex=0;rowIndex<sizeof(rows)/sizeof(rows[0]);rowIndex++){
initialize();stepIndex=0;func_151CF898(object.padding,floating(rows[rowIndex].height),floating(rows[rowIndex].lower));
if(stepIndex!=rows[rowIndex].count||public_hash()!=rows[rowIndex].finalHash)bad=1;if(bad)return 1;}return 0;}
void __attribute__((force_align_arg_pointer))_start(void){int status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status));__builtin_unreachable();}
'''
def main():
 target_packet.prepare()
 rows=[];steps=[];writes=[]
 for c in g.cases():
  if c.phase or c.fcsr or c.mode&8 or c.owner!=g.OWNER:continue
  initial=g.fixture(c);expected,service=g.reference(initial,c);first=len(steps)
  for s in service.steps:
   args=list(s['args'])+[0]*(9-len(s['args']));vec=list(s['vector'])or[0]*3;packet=list(s['packet'])or[0]*4
   flags=bool(s['vector'])+2*bool(s['packet']);start=len(writes);writes+=s['writes']
   steps.append((s['target'],len(s['args']),args,s['before_hash'],vec,packet,flags,start,len(s['writes']),s['answer']))
  rows.append((c.seed,c.identity,int(c.attached),c.mode,c.alias,c.height,c.lower,first,len(service.steps),g.public_hash(expected,c)))
 def scalar(v):return '0x%Xu'%(v&0xffffffff)
 def array(values):return'{'+','.join(scalar(v)for v in values)+'}'
 tables='static const Write writes[]={'+','.join(array(w)for w in writes)+'};\n'
 tables+='static const Step steps[]={'+','.join('{'+','.join((scalar(t),scalar(n),array(a),scalar(h),array(v),array(p),scalar(f),scalar(b),scalar(z),scalar(answer)))+'}'for t,n,a,h,v,p,f,b,z,answer in steps)+'};\n'
 tables+='static const Row rows[]={'+','.join(array(r)for r in rows)+'};\n'
 for n in('FRNG','RNG','POSITION','HEADING','SIN','COS','QUERY','FACTORY','ALLOC','ZERO','COPY','DEFAULT_GATE','DEFAULT_FACTOR'):tables+='#define '+n+' '+scalar(getattr(g,n))+'\n'
 live=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(O/'qualified-source.c').read_text();start=live.index('typedef struct { f32 coordinates[3]; } SurfaceSpawnPoint151CF898;');body=live[start:live.index('\ns32 func_151CFA4C',start)].rstrip()+'\n';assert body==(O/'qualified-body.c').read_text();source=PREFIX+body
 text=source+HARNESS.replace('TABLES',tables);root=O/'replay-native';root.mkdir(exist_ok=True)
 def execute(text,label,opt):
  path=root/(label+'.c');exe=root/label;path.write_text(text)
  q=subprocess.run(native_command(opt)+['-fno-inline','-fstrict-aliasing',str(path),'-o',str(exe)],cwd=R,capture_output=True,text=True)
  (root/(label+'-compile.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-4000:]
  return subprocess.run([str(exe)],capture_output=True,timeout=30)
 print(json.dumps(dict(native_cases=len(rows),provider_steps=len(steps),writes=len(writes))),flush=True)
 for opt in('-O0','-O2','-O3'):
  q=execute(text,'sdk32'+opt,opt);assert(q.returncode,q.stdout,q.stderr)==(0,b'',b''),(opt,q.returncode,q.stdout,q.stderr)
 controls={'wrong-gate-direction':('heading < D_800AB020','heading > D_800AB020'),
           'signed-identity':('attachment[0x23D]','(s8)attachment[0x23D]'),
           'wrong-angle-offset':('heading - 40.0f','heading - 41.0f'),
           'wrong-radius':('2000.0f','2001.0f'),
           'wrong-height':('point.coordinates[1] = D_800D9860.height;','point.coordinates[1] = height;'),
           'wrong-modulus':('% 131U','% 130U'),
           'wrong-payload-zero':('packet.zero = 0.0f;','packet.zero = 1.0f;'),
           'short-copy':('memcpy(created + 0x28, &packet, sizeof(packet));','memcpy(created + 0x28, &packet, sizeof(packet)-4);')}
 for label,(a,b)in controls.items():
  assert a in body;q=execute(text.replace(source,PREFIX+body.replace(a,b)),label,'-O2');assert q.returncode==1,(label,q.returncode,q.stderr)
 old=(O/'pre-sequencing-body.c').read_text();q=execute(text.replace(source,PREFIX+old),'unsequenced-provider-loads','-O2')
 assert q.returncode==1,('unsequenced-provider-loads',q.returncode,q.stderr)
 q=dict(cases_per_profile=len(rows),executions=len(rows)*3,profiles=['-O0','-O2','-O3'],actual_SDK32_body=True,
        expected_vectors_from_independent_guest_protocol=True,all256_byte_identities=True,all131_lifetime_remainders=True,
        exact_nine_factory_arguments_and16_payload_bytes=True,all_public_bytes_and_every_provider_boundary_hash=True,
        mutable_origin_identity_gate_factor_query_result_and_retained_point=True,valid_output_aliases=3,
        strict_aliasing_no_inline_UBSan=True,guest_only_private_home_mutations_excluded=True,
        bounded_factory_allocator_surface_math_contracts=True,effective_controls=list(controls)+['unsequenced-provider-loads'],source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
