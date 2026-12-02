"""Actual SDK32 C with initialized full-state fixtures and strong provider mutations."""
import hashlib,json,struct,subprocess
from tools.experiments import game_attached_effect_renderer_15155cfc_compile as r
from tools.experiments import game_attached_effect_renderer_15155cfc_packet as target_packet
from tools.tests import game_attached_effect_renderer_15155cfc_guest as g
from tools.experiments.game_attached_effect_renderer_15155cfc_compile import DECL,BODY
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
RUNTIME=r'''
typedef struct {u32 target,count,args[10];} Call;
typedef struct {u32 state,slot,view,frame,mutation,seed,wantedFrame,returned,count,wantedTable,wantedFlag,wantedHeading,wantedKind,initialHeading,initialKind;u8 initialOwner[160],wantedOwner[160],initialActor[812],wantedActor[812],initialOutput[128],wantedOutput[128];Call calls[3];} Row;
extern const Row rows[ROW_COUNT];
typedef char ABI[(sizeof(void*)==4&&sizeof(AttachedEffect15155CFC)==160&&__builtin_offsetof(AttachedEffect15155CFC,matrices)==24&&__builtin_offsetof(AttachedEffect15155CFC,height)==152&&sizeof(struct127)==812&&sizeof(struct108)==2464&&sizeof(Call)==48&&sizeof(Row)==2404)?1:-1];
struct127 D_800CC2D0[26];static struct108 players[5];struct108 *D_800DBFF0=players+1;
u8 D_800BE9C0;static u8 flag;static struct126 kind;static Gfx *lists[5];Gfx **D_800E03E0=lists;
static AttachedEffect15155CFC owner;static Gfx commands[16];static const Row*current;static u32 ordinal,error;
static void copybytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 word(const void*p){u32 v;copybytes(&v,p,4);return v;}
static f32 number(u32 v){f32 f;copybytes(&f,&v,4);return f;}
static u32 address(const void*p){u32 a=(u32)p;if(a>=(u32)&owner&&a<(u32)&owner+160)return 0x30000u+a-(u32)&owner;if(a>=(u32)commands&&a<(u32)commands+128)return 0x70000u+a-(u32)commands;if(p==&kind)return 0x50000u;if(a>=(u32)lists&&a<(u32)lists+20)return 0x60000u+a-(u32)lists;return a;}
static u32 width(u32 kindId,u32 i){return kindId==0?((i>=24&&i<156)?4:1):kindId==1?((i>=20&&i<32)||(i>=796&&i<800)?4:1):4;}
static void nativeize(u8*p,u32 kindId,u32 size){u32 i,n,j;u8 t;for(i=0;i<size;i+=n){n=width(kindId,i);for(j=0;j<n/2;j++){t=p[i+j];p[i+j]=p[i+n-1-j];p[i+n-1-j]=t;}}}
static u8 canonical(const u8*p,u32 kindId,u32 i){u32 n=width(kindId,i),v;if(n==1)return p[i];v=word(p+(i&~3u));if(kindId==1&&i>=796&&i<800)v=address((void*)v);if(kindId==2&&i>=12&&i<16&&(current->state==1||current->state==3))v=address((void*)v);return(u8)(v>>(8*(3-(i&3))));}
static int failure(u32 code,u32 row,u32 offset,u32 actual,u32 wanted){u32 info[5]={code,row,offset,actual,wanted};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(info),"d"(20):"memory");return code;}
static void record(u32 target,u32 n,u32*a){u32 i;const Call*c;if(ordinal>=current->count){error=1;return;}c=current->calls+ordinal;if(c->target!=target||c->count!=n)error=2;for(i=0;i<n;i++)if(c->args[i]!=a[i])error=3;ordinal++;}
static void effect(u32 t){struct127*a=&D_800CC2D0[current->slot];if(t==0x15096934u&&(current->mutation&1)){owner.actorSlot=(current->slot+1)&255;owner.state=0;owner.phase=(owner.phase+73)&255;a->x_position=41.f;a->y_position=-17.5f;a->z_position=.25f;kind.unk75=current->wantedKind;owner.height=-7.f;D_800DBFF0[(s16)current->view].unk380=-123.f;}
 if(t==0x15048A40u&&(current->mutation&2)){a->x_position=-101.f;a->y_position=.125f;a->z_position=53.f;owner.height=23.f;D_800BE9C0^=1;}
 if(t==0x15043D90u&&(current->mutation&4)){D_800BE9C0^=1;D_800E03E0=lists+4;}}
u8*func_15096934(u8*p){u32 args[1]={address(p)};record(0x15096934u,1,args);((Gfx*)p)->words.w0=0xDE000000u;((Gfx*)p)->words.w1=0x80087408u;flag=0;effect(0x15096934u);return p+8;}
f32 func_15048A40(u8 phase){static const u32 waves[7]={0,0x80000000u,0x3F000000u,0x3F800000u,0xBF800000u,0x3F3504F3u,0xBEAAAAABu};u32 args[1]={phase};record(0x15048A40u,1,args);effect(0x15048A40u);return number(waves[current->seed%7]);}
void func_15043D90(Mtx*m,f32 rx,f32 ry,f32 rz,f32 sx,f32 sy,f32 sz,f32 x,f32 y,f32 z){u32 args[10]={address(m),word(&rx),word(&ry),word(&rz),word(&sx),word(&sy),word(&sz),word(&x),word(&y),word(&z)},i;record(0x15043D90u,10,args);for(i=0;i<16;i++){u32 v=0xA7000000u|(current->seed<<8)|i;copybytes((u8*)m+4*i,&v,4);}effect(0x15043D90u);}
static int run(void){u32 n,i;for(n=0;n<ROW_COUNT;n++){Gfx*end;struct127*a;current=rows+n;ordinal=error=0;copybytes(&owner,current->initialOwner,160);nativeize((u8*)&owner,0,160);a=&D_800CC2D0[current->slot];copybytes(a,current->initialActor,812);nativeize((u8*)a,1,812);a->unk31C=&kind;kind.unk75=current->initialKind;D_800DBFF0[(s16)current->view].unk380=number(current->initialHeading);D_800BE9C0=current->frame;D_800E03E0=lists;lists[0]=(Gfx*)0x06001000u;lists[4]=(Gfx*)0x06002000u;flag=91;copybytes(commands,current->initialOutput,128);nativeize((u8*)commands,2,128);
 end=func_15155CFC(commands,&owner,(s16)current->view);if(error)return failure(20+error,n,ordinal,0,0);if(ordinal!=current->count||address(end)!=current->returned)return failure(30,n,ordinal,address(end),current->returned);
 for(i=0;i<160;i++)if(canonical((u8*)&owner,0,i)!=current->wantedOwner[i])return failure(31,n,i,canonical((u8*)&owner,0,i),current->wantedOwner[i]);
 for(i=0;i<812;i++)if(canonical((u8*)a,1,i)!=current->wantedActor[i])return failure(32,n,i,canonical((u8*)a,1,i),current->wantedActor[i]);
 for(i=0;i<128;i++)if(canonical((u8*)commands,2,i)!=current->wantedOutput[i])return failure(33,n,i,canonical((u8*)commands,2,i),current->wantedOutput[i]);
 if(D_800BE9C0!=current->wantedFrame||address(D_800E03E0)!=current->wantedTable||flag!=current->wantedFlag||word(&D_800DBFF0[(s16)current->view].unk380)!=current->wantedHeading||kind.unk75!=current->wantedKind)return failure(34,n,0,0,0);
 }return 0;}
'''
def row(c):
 initial=g.fixture(c);wanted,calls,answer=g.reference(initial,c);g.compare(c,[g.streams()[0]]);assert len(calls)<=3
 h=g.PLAYERBASE+g.s16(c.view)*0x9A0+0x380
 b=bytearray(struct.pack('<15I',c.state,c.slot,g.u32(c.view),c.frame,c.mutation,c.seed,g.read(wanted,g.FRAME,1),answer,len(calls),g.read(wanted,g.TABLEPTR),g.read(wanted,g.FLAG,1),g.read(wanted,h),g.read(wanted,g.KIND+0x75,1),g.read(initial,h),c.kind))
 for base,n in((g.OWNER,160),(g.actor(c),812),(g.OUTPUT,128)):b+=g.data(initial,base,n)+g.data(wanted,base,n)
 for j in range(3):
  t,args=calls[j]if j<len(calls)else(0,());b+=struct.pack('<12I',t,len(args),*args,*([0]*(10-len(args))))
 assert len(b)==2404,len(b);return b
def main():
 target_packet.prepare()
 cases=list(g.corpus());blob=b''.join(row(c)for c in cases);fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob);asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 selected=DECL+BODY;current=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();assert selected.rstrip()in current
 variants=[('selected',selected)]
 for name,old,new in(('wrong-state','state == 3','state == 2'),('wrong-height','+ 160.0f','+ 161.0f'),('wrong-wave','wave * 15.0f','wave * 14.0f'),('wrong-owner-height','+ owner->height','+ actor->y_position'),('wrong-live-matrix','gSPMatrix(commands++, &owner->matrices[D_800BE9C0]','gSPMatrix(commands++, &owner->matrices[0]'),('wrong-geometry','G_ZBUFFER','G_SHADE')):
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
 q=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,actual_typed_C=True,SDK32_UBSan_strict_aliasing_no_inline=True,all_original_ISA_validated_rows=True,all_owner_actor_output_bytes_and_globals_checked=True,live_helper_mutations_and_cached_initial_inputs=True,effective_C_controls=6,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
