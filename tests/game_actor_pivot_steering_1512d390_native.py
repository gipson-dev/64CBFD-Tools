"""Run the direct C against the independent model using a typed SDK32 actor."""
import hashlib,json,struct,subprocess
from tools.experiments import game_actor_pivot_steering_1512d390_compile as r
from tools.experiments import game_actor_pivot_steering_1512d390_packet as target_packet
from tools.tests import game_actor_pivot_steering_1512d390_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
RUNTIME=r'''
typedef struct {u8 pad0[0x2C];u32 lock;u8 pad30[0x54];u32 flags;u8 pad88[0x21C];f32 pivot[3];u8 pad2B0[0x48];f32 point[3];u8 pad304[0x68];u16 *controls;u8 pad370[0x328];u32 busy;PivotSteering1512D390 state;u8 pad6C8[0x138];} Actor;
typedef char SizeCheck[sizeof(Actor)==2048&&sizeof(void*)==4?1:-1];
typedef char ControlsOffset[__builtin_offsetof(Actor,controls)==0x36C?1:-1];
typedef char StateOffset[__builtin_offsetof(Actor,state)==0x69C?1:-1];
typedef char PointOffset[__builtin_offsetof(Actor,point)==0x2F8?1:-1];
typedef char PivotOffset[__builtin_offsetof(Actor,pivot)==0x2A4?1:-1];
typedef char StateSize[sizeof(PivotSteering1512D390)==44?1:-1];
typedef char AngleOffset[__builtin_offsetof(PivotSteering1512D390,angle)==0x28?1:-1];
typedef char SignatureCheck[__builtin_types_compatible_p(__typeof__(&func_1512D390),void(*)(u8*))?1:-1];
typedef struct {u32 mutation,step,damp,wantedStep,wantedDamp,wantedCalls,wantedHash;u16 controls,pad;u8 before[2048],after[2048];} Row;
extern const Row rows[];
static Actor actor __attribute__((section(".test_actor")));
static u16 controls __attribute__((section(".test_controls")));
f32 D_800BE9A4,D_800A36E0;
static const Row *row;static u32 calls,hash,error;
static f32 real(u32 b){union{u32 b;f32 f;}v;v.b=b;return v.f;}
static u32 word(f32 f){union{u32 b;f32 f;}v;v.f=f;return v.b;}
static void note(u32 v){hash=(hash^v)*16777619u;}
void func_1508EF80(f32 *point,f32 *pivot,f32 degrees,f32 *output){
calls++;note(0x1508EF80u);note((u32)point);note((u32)pivot);note(word(degrees));note((u32)output);
if(point!=actor.point||pivot!=actor.pivot||output!=actor.point||calls>1)error=1;
if(row->mutation&1){actor.point[0]=23.;actor.point[2]=-29.;D_800BE9A4=3.;}
if(row->mutation&2){actor.state.angle=31.;actor.state.ticks=0xFEDCBA98u;actor.lock=(actor.lock&0xFFFFFF00u)|0x66u;D_800A36E0=.25f;}}
static int failure(u32 code,u32 n,u32 offset,u32 actual,u32 wanted){u32 info[5]={code,n,offset,actual,wanted};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(info),"d"(20):"memory");return code;}
static int run(void){u32 n,i;u8 *bytes=(u8*)&actor;
if(sizeof(Row)!=4128||(u32)&actor!=0x30000u||(u32)&controls!=0x50000u)return 10;
for(n=0;n<ROW_COUNT;n++){row=rows+n;for(i=0;i<2048;i++)bytes[i]=row->before[i];controls=row->controls;D_800BE9A4=real(row->step);D_800A36E0=real(row->damp);calls=error=0;hash=2166136261u;
func_1512D390(bytes);
if(error||calls!=row->wantedCalls||hash!=row->wantedHash)return failure(20,n,calls,hash,row->wantedHash);
if(word(D_800BE9A4)!=row->wantedStep||word(D_800A36E0)!=row->wantedDamp||controls!=row->controls)return failure(21,n,0,word(D_800BE9A4),row->wantedStep);
for(i=0;i<2048;i++)if(bytes[i]!=row->after[i])return failure(30,n,i,bytes[i],row->after[i]);
}return 0;}
'''
FIELDS=(0x2c,0x84,0x2a4,0x2a8,0x2ac,0x2f8,0x2fc,0x300,0x36c,0x698,0x6b0,0x6c0,0x6c4)
def actor_bytes(m):
 blob=bytearray(g.data(m,g.ACTOR,g.SIZE))
 for i in FIELDS:blob[i:i+4]=blob[i:i+4][::-1]
 return bytes(blob)
def packed(c):
 initial=g.fixture(c);want,calls=g.reference(initial,c);h=2166136261
 for target,args in calls:
  for value in (target,*args):h=((h^value)*16777619)&0xffffffff
 return struct.pack('<7I2H',c.mutation,g.read(initial,g.STEP),g.read(initial,g.DAMP),g.read(want,g.STEP),g.read(want,g.DAMP),len(calls),h,c.buttons,0)+actor_bytes(initial)+actor_bytes(want)
def main():
 target_packet.prepare()
 body=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();assert body==r.BODY;cases=[c for c in g.corpus()if not c.alias];blob=b''.join(packed(c)for c in cases);assert len(blob)==len(cases)*4128
 fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob);asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 variants=[('selected',body)]
 for label,old,new in (('wrong-input-mask','buttons & 3','buttons & 1'),('wrong-busy-gate','actor + 0x698','actor + 0x694'),('wrong-direction','? 1 : -1','? -1 : 1'),('wrong-clamp','> 10.0f ? 10.0f','> 9.0f ? 9.0f'),('wrong-damping','state->angle * D_800A36E0 * D_800BE9A4','state->angle * D_800A36E0'),('wrong-lock-count','state->ticks = 20','state->ticks = 19')):
  assert old in body;variants.append((label,body.replace(old,new)))
 results=[]
 for label,source in variants:
  for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
   src=r.O/('replay-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text(source+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
   cmd=native_command(opt,True)+['-fstrict-aliasing','-fno-inline','-Wl,--section-start=.test_actor=0x30000','-Wl,--section-start=.test_controls=0x50000',str(src),str(asm),'-o',str(exe)]
   q=subprocess.run(cmd,cwd=r.R,capture_output=True,text=True);(r.O/('replay-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not q.stderr,(label,opt,q.stderr)
   assert (q.returncode==0)==(label=='selected'),(label,opt,q.returncode,struct.unpack('<5I',q.stdout)if len(q.stdout)==20 else q.stdout)
   if label=='selected':assert not q.stdout
   results.append(dict(variant=label,optimization=opt,exit=q.returncode))
 q=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,typed_actual_SDK32_C=True,UBSan_strict_aliasing_no_inline=True,real_actor_and_u16_controls_at_guest_addresses=True,actor_state_offsets_sizes_and_signature_statically_checked=True,all2048_actor_bytes_and_two_globals_checked=True,call_arguments_and_count_checked=True,effective_C_controls=6,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0,scope='Finite binary32 steering on a typed actor with external typed u16 controls; mixed-type guest aliases are excluded from native execution')
 (r.O/'replay-native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
