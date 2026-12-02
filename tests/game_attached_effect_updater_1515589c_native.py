"""Run the recovered typed SDK32 body at O0/O2/O3 with UBSan and mutations."""
import hashlib,json,struct,subprocess
from tools.experiments import game_attached_effect_updater_1515589c_compile as r
from tools.experiments import game_attached_effect_updater_1515589c_packet as target_packet
from tools.tests import game_attached_effect_updater_1515589c_guest as g
from tools.experiments.game_attached_effect_updater_1515589c_compile import DECL,BODY
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
RUNTIME=r'''
typedef struct {u32 target,count,args[10];} Call;
typedef struct {u32 slot,mutation,seed,outcome,delta,flag,wantedDelta,wantedFlag,count;u8 initialOwner[160],wantedOwner[160],initialActor[812],wantedActor[812],initialKind[512],wantedKind[512],initialChild[64],wantedChild[64],initialOther[64],wantedOther[64];Call call;} Row;
extern const Row rows[];
struct127 D_800CC2D0[26];s32 D_800BE9E4;u8 D_800D2E68;
static union {struct126 state;u8 bytes[512];} kind;
static union {AttachedChild1515589C pos;u8 bytes[64];} child,other;
static AttachedEffect15155CFC owner;
static const Row*current;static u32 ordinal,error;
static void copybytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 word(const void*p){u32 v;copybytes(&v,p,4);return v;}
static f32 number(u32 v){f32 f;copybytes(&f,&v,4);return f;}
static u32 address(const void*p){if(p==&child.pos)return 0x40000u;if(p==&other.pos)return 0x42000u;if(p==&kind.state)return 0x50000u;return(u32)p;}
static u32 width(u32 k,u32 i){if(k==0)return i==14?2:(i>=20&&i<24)||(i>=152&&i<156)?4:1;if(k==1)return(i>=20&&i<32)||(i>=796&&i<800)?4:1;if(k==3)return i>=14&&i<20?2:1;return 1;}
static void nativeize(u8*p,u32 k,u32 size){u32 i,n,j;u8 t;for(i=0;i<size;i+=n){n=width(k,i);for(j=0;j<n/2;j++){t=p[i+j];p[i+j]=p[i+n-1-j];p[i+n-1-j]=t;}}}
static u8 canonical(const u8*p,u32 k,u32 i){u32 n=width(k,i),v,base;if(k==0&&i==15)n=2;if(n==1)return p[i];if(n==2){base=i&~1u;return p[base+(1-(i&1))];}base=i&~3u;v=word(p+base);if((k==0&&base==20)||(k==1&&base==796))v=address((void*)v);return(u8)(v>>(8*(3-(i&3))));}
static int failure(u32 code,u32 row,u32 offset,u32 actual,u32 wanted){u32 info[5]={code,row,offset,actual,wanted};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(info),"d"(20):"memory");return code;}
static void record(u32 t,u32 n,u32*a){u32 i;const Call*c=&current->call;if(ordinal||c->target!=t||c->count!=n){error=1;return;}for(i=0;i<n;i++)if(c->args[i]!=a[i])error=2;ordinal++;}
static void effect(void){struct127*a=&D_800CC2D0[current->slot];if(current->mutation&1){owner.actorSlot=(current->slot+1)&255;owner.state=9;owner.phase=(owner.phase+73)&255;owner.child=&other.pos;}if(current->mutation&2){a->x_position=41.f;a->y_position=-17.5f;a->z_position=53.f;owner.height=-7.f;kind.state.unk75=current->initialKind[117]==5?4:5;D_800BE9E4=7;D_800D2E68=255;}}
u16 func_10010F30(s32 a,u16 b,u8 c,s16 d,u8 e){u32 args[5]={(u32)a,b,c,(u32)(s32)d,e};record(0x10010F30u,5,args);effect();return 0x1234;}
void func_1515F10C(void*p){u32 args[1]={address(p)};record(0x1515F10Cu,1,args);effect();}
AttachedChild1515589C*func_1515D5F8(s32 a,s32 b,s32 c,s32 d,s32 e,s32 f,s32 h,s32 i,s32 j,u8 k){u32 args[10]={(u32)a,(u32)b,(u32)c,(u32)d,(u32)e,(u32)f,(u32)h,(u32)i,(u32)j,k};record(0x1515D5F8u,10,args);effect();return current->outcome?&child.pos:0;}
f32 func_15048A40(u8 phase){static const u32 waves[7]={0,0x80000000u,0x3F000000u,0x3F800000u,0xBF800000u,0x3F3504F3u,0xBEAAAAABu};u32 args[1]={phase};record(0x15048A40u,1,args);effect();return number(waves[current->seed%7]);}
static int check(const u8*p,const u8*w,u32 k,u32 n,u32 row,u32 code){u32 i;for(i=0;i<n;i++)if(canonical(p,k,i)!=w[i])return failure(code,row,i,canonical(p,k,i),w[i]);return 0;}
static int run(void){u32 n,result;for(n=0;n<ROW_COUNT;n++){struct127*a;current=rows+n;ordinal=error=0;copybytes(&owner,current->initialOwner,160);nativeize((u8*)&owner,0,160);owner.child=word(current->initialOwner+20)==0?0:&child.pos;a=&D_800CC2D0[current->slot];copybytes(a,current->initialActor,812);nativeize((u8*)a,1,812);a->unk31C=&kind.state;copybytes(kind.bytes,current->initialKind,512);copybytes(child.bytes,current->initialChild,64);nativeize(child.bytes,3,64);copybytes(other.bytes,current->initialOther,64);nativeize(other.bytes,3,64);D_800BE9E4=(s32)current->delta;D_800D2E68=current->flag;
func_1515589C(&owner);if(error||ordinal!=current->count)return failure(20,n,ordinal,error,current->count);
if((result=check((u8*)&owner,current->wantedOwner,0,160,n,31)))return result;if((result=check((u8*)a,current->wantedActor,1,812,n,32)))return result;if((result=check(kind.bytes,current->wantedKind,2,512,n,33)))return result;if((result=check(child.bytes,current->wantedChild,3,64,n,34)))return result;if((result=check(other.bytes,current->wantedOther,3,64,n,35)))return result;if((u32)D_800BE9E4!=current->wantedDelta||D_800D2E68!=current->wantedFlag)return failure(36,n,0,(u32)D_800BE9E4,current->wantedDelta);
}return 0;}
'''
def row(c):
 initial=g.fixture(c);wanted,calls=g.reference(initial,c);assert len(calls)<=1
 b=bytearray(struct.pack('<9I',c.slot,c.mutation,c.seed,c.outcome,g.u32(c.delta),c.flag,g.read(wanted,g.DELTA),g.read(wanted,g.FLAGS,1),len(calls)))
 for base,n in((g.OWNER,160),(g.actor(c),812),(g.KIND,512),(g.CHILD,64),(g.OTHER,64)):b+=g.data(initial,base,n)+g.data(wanted,base,n)
 t,a=calls[0]if calls else(0,());b+=struct.pack('<12I',t,len(a),*a,*([0]*(10-len(a))))
 assert len(b)==3308,len(b);return b
def main():
 target_packet.prepare()
 cases=list(g.corpus());blob=b''.join(row(c)for c in cases);fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob);asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 selected=DECL+BODY;current=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();assert selected.rstrip()in current
 variants=[('selected',selected)]
 for name,old,new in(('wrong-state','case 3:','case 4:'),('wrong-height','+ 160.0f','+ 161.0f'),('wrong-wave','wave * 15.0f','wave * 14.0f'),('wrong-timer','owner->timer = 120','owner->timer = 121'),('wrong-removal','owner->child = NULL','owner->child = (void *)1'),('wrong-kind-filter','kind != 0x2A','kind != 0x29')):
  assert old in selected;variants.append((name,selected.replace(old,new)))
 results=[]
 for label,body in variants:
  for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
   src=r.O/('replay-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text('#include <ultra64.h>\n#include "structs.h"\n'+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
   q=subprocess.run(native_command(opt,True)+['-fstrict-aliasing','-fno-inline',str(src),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True);(r.O/('replay-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not q.stderr,(label,opt,q.stderr)
   assert(q.returncode==0)==(label=='selected'),(label,opt,q.returncode,struct.unpack('<5I',q.stdout)if len(q.stdout)==20 else q.stdout)
   if label=='selected':assert not q.stdout
   results.append(dict(variant=label,optimization=opt,exit=q.returncode))
 q=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,actual_typed_C=True,SDK32_UBSan_strict_aliasing_no_inline=True,all_original_ISA_validated_rows=True,all_owner_actor_child_kind_bytes_and_globals_checked=True,live_helper_mutations_and_cached_initial_inputs=True,effective_C_controls=6,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
