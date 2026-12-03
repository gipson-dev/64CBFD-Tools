"""N198 SDK32 C in separate translation units, strict aliasing and trapping UBSan."""
from dataclasses import astuple
import struct,subprocess
from tools.experiments import game_actor_record_launch_15071fdc_compile as q
from tools.tests import game_actor_record_launch_15071fdc_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
def digest(m,c):
 h=2166136261
 for base,n in g.regions(c):
  for i in range(-4,n+4):h=g.U((h^m[base+i])*16777619)
 return h
def ohash(values):
 h=2166136261
 for v in values:h=g.U((h^v)*16777619)
 return h
def main():
 cases=list(g.corpus());blob=bytearray()
 for c in cases:
  m,calls,obs=g.reference(g.fixture(c),c)
  values=(*astuple(c),digest(m,c),ohash(obs[0]if obs else()),len(calls),calls[0][1][1]if calls else 0)
  blob.extend(struct.pack('<'+str(len(values))+'I',*map(g.U,values)))
 rows=q.O/'native-rows.bin';rows.write_bytes(blob);asm=q.O/'native-rows.S'
 asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+rows.relative_to(q.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 header='''#include <ultra64.h>
#include "proposed-structs.h"
struct Players{u8 pre[4];struct127 value[26];u8 post[4];};
struct Actor{u8 pre[4];struct127 value;u8 post[4];};
struct Attachment{u8 pre[4];struct126 value;u8 post[4];};
struct Camera{u8 pre[4];struct108 value;u8 post[4];};
struct Slot{u8 pre[4];struct127*value;u8 post[4];};
struct Word{u8 pre[4];s32 value;u8 post[4];};
struct Float{u8 pre[4];f32 value;u8 post[4];};
struct Byte{u8 pre[4];u8 value;u8 post[4];};
extern struct Players players;extern struct Actor actor_store;
extern struct Attachment attachment,attachment2;extern struct Camera camera_store,camera2;
extern struct Slot slot_store;extern struct Word mode_store;extern struct Float constant_store;extern struct Byte tag_store;
#define D_800CC2D0 (players.value)
#define D_800D154C (slot_store.value)
#define D_800D1580 (mode_store.value)
#define D_800C3E78 (tag_store.value)
#define D_80099F48 (constant_store.value)
#define D_800CC2E8 (&players.value[0].y_position)
#define D_800CC2F0 (players.value[0].y_velocity)
#define D_800CC2F4 (players.value[0].gravity)
#define D_800CC30C (&players.value[0].xz_velocity)
#define D_800CC346 (players.value[0].unk76)
#define D_800CC351 (players.value[0].unk81)
#define D_800CC49C (players.value[0].unk1CC)
#define D_800CC544 (players.value[0].unk274)
#define D_800CC5E8 (players.value[0].camera)
#define D_800CC5EC (players.value[0].unk31C)
void func_1505E650(struct127*,u16,f32,f32,f32,f32,s32);
void func_15071FDC(void);
'''
 (q.O/'native-view.h').write_text(header)
 fixture=r'''#include "native-view.h"
struct Row{u32 mode,tag,selected,marker,counter,aux,angle,f0,f1,f2,height,camera,mutation,alias,seed,phase,duplicate,digest,obs,calls,request;};
extern const struct Row fixture_rows[];
struct Players players;struct Actor actor_store;struct Attachment attachment,attachment2;
struct Camera camera_store,camera2;struct Slot slot_store;struct Word mode_store;struct Float constant_store;struct Byte tag_store;
static const struct Row*c;static u32 ordinal,observation,error;
static u32 fieldbits(const void*p){const u8*b=p;return b[0]|((u32)b[1]<<8)|((u32)b[2]<<16)|((u32)b[3]<<24);}
static void setword(void*p,u32 v){u8*b=p;u32 i;for(i=0;i<4;i++)b[i]=(u8)(v>>(8*i));}
static void fill(void*p,u32 n){u32 i;u8*b=p;for(i=0;i<n+8;i++)b[i]=(u8)(((s32)i-4)*29+c->seed*11u+90u);}
static void swap(void*p,u32 n){u32 i;u8*b=p,t;for(i=0;i<n/2;i++){t=b[i];b[i]=b[n-i-1];b[n-i-1]=t;}}
static const u32 wordoffs[]={0x18,0x20,0x24,0x3c,0x1cc,0x2d8,0x2dc,0x2e0,0x2e4,0x2e8,0x318,0x31c};
static void endian(struct127*p){u32 i;u8*b=(u8*)p;swap(b+0x76,2);for(i=0;i<sizeof(wordoffs)/4;i++)swap(b+wordoffs[i],4);}
static struct127*act(void){return c->alias?&players.value[c->alias==1?0:25]:&actor_store.value;}
static u32 guestptr(u32 v){u32 p=(u32)players.value;if(v>=p&&v<p+26*812)return @@PLAYERS@@+(v-p);
 if(v==(u32)&actor_store.value)return 0x50000u;if(v==(u32)&attachment.value)return 0x60000u;if(v==(u32)&attachment2.value)return 0x61000u;
 if(v==(u32)&camera_store.value)return 0x80000u;if(v==(u32)&camera2.value)return 0x90000u;return v;}
static void setup(void){u32 i;struct127*a;
 fill(&players,26*812);fill(&actor_store,812);fill(&attachment,428);fill(&attachment2,428);fill(&camera_store,0x9a0);fill(&camera2,0x9a0);fill(&slot_store,4);fill(&mode_store,4);fill(&tag_store,1);fill(&constant_store,4);
 for(i=0;i<4;i++)players.post[i]=slot_store.pre[i];
 for(i=0;i<26;i++){endian(&players.value[i]);players.value[i].unk65=(u8)(c->tag+2);}endian(&actor_store.value);
 if((s32)c->selected>=0)players.value[c->selected].unk65=(u8)(c->tag+1);
 if(c->duplicate&&(s32)c->selected>=0&&c->selected<24)players.value[c->selected+1].unk65=(u8)(c->tag+1);
 slot_store.value=act();mode_store.value=(s32)c->mode;tag_store.value=(u8)c->tag;setword(&constant_store.value,@@CONST@@);
 a=act();setword(&a->unk2D8,c->f0);setword(&a->unk2DC,c->f1);setword(&a->unk2E0,c->f2);a->unk2E8=(s32)c->counter;a->unk76=(u16)c->angle;a->unk251=(u8)c->aux;
 players.value[0].unk274=(u8)c->marker;setword(&players.value[0].y_position,c->height);
 players.value[0].camera=c->camera==0?0:c->camera==1?&camera_store.value:&camera2.value;players.value[0].unk31C=&attachment.value;
 camera_store.value.unk5F0=(s32)((u32[]){0,0x400,0x80000001,0xffffffff})[c->seed%4];camera2.value.unk5F0=(s32)0x81234567u;
 ordinal=error=0;observation=2166136261u;}
static u32 hvalue(u32 h,u32 v){return (h^v)*16777619u;}
static u32 digest(void){u32 h=2166136261u,r,i,n,off,k,j,b,w;const u8*p;const struct127*a;
 for(r=0;r<10;r++){n=r==0?26*812:r==1?812:r==2||r==3?428:r==4||r==5?0x9a0:r==8?1:4;
  p=r==0?(const u8*)&players:r==1?(const u8*)&actor_store:r==2?(const u8*)&attachment:r==3?(const u8*)&attachment2:r==4?(const u8*)&camera_store:r==5?(const u8*)&camera2:r==6?(const u8*)&slot_store:r==7?(const u8*)&mode_store:r==8?(const u8*)&tag_store:(const u8*)&constant_store;
  for(i=0;i<n+8;i++){b=p[i];if(i>=4&&i<n+4){off=i-4;
   if(r<2){k=off%812;a=r==0?&players.value[off/812]:&actor_store.value;
    if(k==0x76||k==0x77)b=(u8)(a->unk76>>(8*(0x77-k)));
    else for(j=0;j<sizeof(wordoffs)/4;j++)if(k>=wordoffs[j]&&k<wordoffs[j]+4){w=fieldbits((const u8*)a+wordoffs[j]);if(r==0&&off/812==0&&(wordoffs[j]==0x318||wordoffs[j]==0x31c))w=guestptr(w);b=(u8)(w>>(24-8*(k-wordoffs[j])));break;}}
   else if((r==4||r==5)&&off>=0x5f0&&off<0x5f4){w=(u32)(r==4?camera_store.value.unk5F0:camera2.value.unk5F0);b=(u8)(w>>(24-8*(off-0x5f0)));}
   else if(r==6){w=guestptr((u32)slot_store.value);b=(u8)(w>>(24-8*off));}
   else if(r==7||r==9){w=fieldbits(p+4);b=(u8)(w>>(24-8*off));}
  }h=hvalue(h,(u8)b);}}
 return h;}
void func_1505E650(struct127*a,u16 id,f32 one,f32 two,f32 six,f32 zero,s32 last){u32 v[6],i;
 if(a!=players.value||id!=c->request||one!=1.f||two!=2.f||six!=6.f||fieldbits(&zero)!=0||last!=0)error=1;ordinal++;
 v[0]=fieldbits(&a->y_velocity);v[1]=fieldbits(&a->gravity);v[2]=fieldbits(&a->xz_velocity);v[3]=a->unk81;v[4]=fieldbits(&a->unk1CC);v[5]=a->unk76;
 for(i=0;i<6;i++)observation=hvalue(observation,v[i]);
 if(c->mutation&1){a->unk31C=&attachment2.value;a->camera=c->camera?&camera2.value:&camera_store.value;}
 if(c->mutation&2){slot_store.value=&players.value[25];setword(&act()->unk2D8,0xdeadbeefu);setword(&a->y_velocity,0xcafebabeu);}}
int run_fixture(void){u32 row;
 if(sizeof(void*)!=4||sizeof(struct127)!=812||sizeof(struct126)!=428||sizeof(struct108)!=0x9a0||sizeof(players)!=26*812+8||sizeof(tag_store)!=9||__builtin_offsetof(struct127,unk2D8)!=0x2d8||__builtin_offsetof(struct127,unk2DC)!=0x2dc||__builtin_offsetof(struct127,unk2E0)!=0x2e0)return 30;
 for(row=0;row<@@CASES@@;row++){c=&fixture_rows[row];setup();func_15071FDC();if(error||ordinal!=c->calls||observation!=c->obs||digest()!=c->digest){u32 d[8]={row,error,ordinal,c->calls,observation,c->obs,digest(),c->digest};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(d),"d"(sizeof(d)):"memory");return 20;}}return 0;}
__attribute__((naked,noreturn))void _start(void){__asm__ volatile("andl $-16,%esp\n\tcall run_fixture\n\tmovl %eax,%ebx\n\tmovl $1,%eax\n\tint $0x80");}
'''.replace('@@PLAYERS@@',hex(g.PLAYERS)+'u').replace('@@CONST@@',hex(g.CONST_BITS)+'u').replace('@@CASES@@',str(len(cases)))
 harness=q.O/'native-fixture.c';harness.write_text(fixture);body=q.body()
 controls={
 'scan-26':body.replace('index < 25','index < 26'),
 'missing-no-match-marker-zero':body.replace('if (selected_index + 1 != D_800CC544)','if (selected_index < 0 || selected_index + 1 != D_800CC544)'),
 'narrow-tag':body.replace('D_800C3E78 + 1','(u8)(D_800C3E78 + 1)'),
 'wrong-counter-boundary':body.replace('>= 0x71','> 0x71'),
 'wrong-angle':body.replace('+ 0x8000','+ 0x4000'),
 'wrong-height':body.replace('+ 800.0f','+ 801.0f'),
 'missing-zero':body.replace('actor->unk2E0 = 0.0f;',''),
 'wrong-counter-store':body.replace('actor_counter = 0x32','actor_counter = 0x33'),
 'wrong-parameter':body.replace('(*actor_slot)->unk2DC','(*actor_slot)->unk2D8'),
 'wrong-request':body.replace('request_id = 0x2E5','request_id = 0x2E4'),
 'wrong-postcall-byte':body.replace('unk31 = request_flag','unk31 = !request_flag'),
 'wrong-camera-bit':body.replace('|= 0x400','|= 0x200')}
 assert all(v!=body for v in controls.values());results=[]
 for opt,label,text in [(o,'selected',body)for o in('O0','O2','O3')]+[('O2',k,v)for k,v in controls.items()]:
  source=q.O/('native-'+label+'-'+opt+'.c');source.write_text('#include "native-view.h"\n'+text);binary=source.with_suffix('')
  q.run(native_command('-'+opt)+['-fstrict-aliasing','-Wl,-e,_start','-o',str(binary),str(source),str(harness),str(asm)],q.R,binary.name+'-compile.log')
  result=subprocess.run([str(binary)],capture_output=True,timeout=30)
  assert result.returncode in((0,)if label=='selected'else(20,-4)),(label,opt,result.returncode,result.stdout.hex(),result.stderr)
  results.append(dict(label=label,profile=opt,exit=result.returncode));print(label,opt,result.returncode,flush=True)
 return q.report('native-screen',dict(function=q.FN,cases=len(cases),executions=3*len(cases),profiles=['O0','O2','O3'],negative_controls=len(controls),results=results,separate_translation_units=True,SDK32_layout_asserted=True,all26_real_declared_objects=True,legal_actor_player_aliases=True,all_public_bytes_and_guards_projected=True,strict_aliasing=True,trapping_UBSan=True,helper_seven_arguments_and_pre_call_observations=True,post_call_pointer_mutation=True,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
