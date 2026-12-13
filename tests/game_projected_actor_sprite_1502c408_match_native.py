"""SDK32 root and real projector with explicit, bounded provider contracts."""
from tools.tests.game_projected_actor_sprite_1502c408_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
import re
W=len(KEYS)

def function(s,name):
    m=re.search(r'^(?:Gfx\s*\*|s32\s+|void\s+)'+name+r'\([^;{}]*\)\s*\{',s,re.M);assert m,name
    start=m.start();opening=s.index('{',start);depth=0
    for i in range(opening,len(s)):
        if s[i]=='{':depth+=1
        elif s[i]=='}':
            depth-=1
            if not depth:return s[start:i+1]+'\n'
    raise AssertionError(name)

def typedef(s,name):
    m=re.search(r'typedef struct\s*\{[^}]*\}\s*'+name+r';',s);assert m,name;return m[0]

HEADER=r'''#ifndef CBFD_PROJECTED_ACTOR_NATIVE20_H
#define CBFD_PROJECTED_ACTOR_NATIVE20_H
#include <ultra64.h>
#include <stddef.h>
typedef u32 uintptr_t;
TYPEDEFS
enum {WIRE_SIZE=WIRE};
enum {T_INDEX=0x1502C3BCu,T_PREPARE=0x15094F70u,T_DESCRIBE=0x15095060u,T_EMIT=0x150950D4u,T_RENDER=0x15095760u,T_PROJECT=0x1509563Cu,T_TRANSFORM=0x150A7A00u,T_DRAW=0x15095A90u};
typedef struct {u8 pre[16];ProjectedActorC40858F80 rows[26];u8 post[16];} Actors;
typedef struct {u8 pre[16];u8 *rows[70];u8 post[16];} Table;
typedef struct {u8 pre[16];structC1D70Source rows[70];u8 post[16];} Sources;
typedef struct {u8 pre[16];u32 rows[256];u8 post[16];} Frames;
typedef struct {u8 pre[16];Gfx rows[512];u8 post[16];} Output;
typedef struct {u8 pre[16];structC1D70Descriptor value;u8 post[4];} Descriptor;
typedef struct {u8 pre[4];s32 value;u8 post[8];} WordCell;
typedef struct {u8 pre[4];u8 *value;u8 post[8];} PointerCell;
typedef struct {u8 pre[4];f32 value;u8 post[8];} FloatCell;
typedef struct {u8 pre[4];u8 value;u8 post[11];} ByteCell;
typedef struct {u8 lower[16];Actors actors;Table table;Sources sources;Frames frames;Output output;Descriptor desc;ProjectedViewFrame95760 views[2];f32 matrices[2][4][4];WordCell frame;PointerCell viewBase;ByteCell viewIndex;FloatCell near;ByteCell enable;u8 mark[16],upper[16];} Banks;
typedef struct {u32 seed,phase,slot,gate,alpha,width,active,definition,frame,position,asset,projection,mutation,index,ncalls;const u8 *calls,*snapshots;ProjectedPacket95B08 *packet;f32 *outs[4];} Context;
extern Banks banks;extern Context context;
#define D_800CC2D0 (banks.actors.rows)
#define D_800CC406 ((u8*)banks.actors.rows+0x136)
#define D_800BEAC0 (banks.enable.value)
#define D_8008CA4C (banks.table.rows)
#define D_800873D0 ((u8*)(uintptr_t)0x800873D0u)
#define D_80087408 ((u8*)(uintptr_t)0x80087408u)
#define D_800D2CA8 (banks.matrices)
#define D_80082FA4 (banks.frame.value)
#define D_800BE628 (banks.viewBase.value)
#define D_800BE9C0 (banks.viewIndex.value)
#define D_800D9B20 (banks.near.value)
_Static_assert(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(Gfx)==8,"SDK32");
_Static_assert(sizeof(Actors)==21144&&sizeof(Table)==312&&sizeof(Sources)==872&&sizeof(Frames)==1056&&sizeof(Output)==4128&&sizeof(Descriptor)==32,"wire banks");
_Static_assert(sizeof(ProjectedViewFrame95760)==384&&sizeof(ProjectedActorC40858F80)==812&&sizeof(ProjectedPacket95B08)==20,"actual SDK views");
Gfx *func_1502C408(Gfx*,s32);s32 func_1502C3BC(s32);
s32 func_15094F70(s32,structC1D70Source*,s32,u8*,s32,s32,s32,s32,s32);
Gfx *func_15095760(Gfx*,s16*);
s32 func_1509563C(f32,f32,f32,f32*,f32*,f32*,f32*,f32);
void func_150A7A00(f32[4][4],f32,f32,f32,f32*,f32*,f32*,f32*);
s32 func_15095A90(s32,s32,f32,f32,f32,s32,s32,s32,s32);
void cbfd_die(int);void cbfd_copy(void*,const void*,u32);void cbfd_encode(u8*);
u32 cbfd_word(f32);u32 cbfd_cursor(const void*);u32 cbfd_source(const void*);
u32 cbfd_packet(const void*);u32 cbfd_out(unsigned);void cbfd_observe(u32,u32,const u32*);
Gfx *cbfd_run(unsigned,Gfx*,s32);
#endif
'''

PROVIDERS=r'''#include "native-v20.h"
static void store32(u8*p,u32 v){p[0]=(u8)(v>>24);p[1]=(u8)(v>>16);p[2]=(u8)(v>>8);p[3]=(u8)v;}
static void store16(u8*p,u32 v){p[0]=(u8)(v>>8);p[1]=(u8)v;}
static void source_wire(const void*p,u8*out){
 if(p==(const void*)&banks.desc.value){const structC1D70Descriptor*d=&banks.desc.value;cbfd_copy(out,d,12);store32(out,d->unk0);store16(out+4,d->unk4);store16(out+6,d->unk6);}
 else {const structC1D70Source*s=p;(void)cbfd_source(p);cbfd_copy(out,s,12);store32(out,s->unk0);store16(out+6,s->unk6);store16(out+8,s->unk8);}
}
static u32 source_read(const void*p,unsigned at,unsigned n){u8 bytes[12];u32 v=0;source_wire(p,bytes);if(at+n>12)cbfd_die(4);for(unsigned i=0;i<n;i++)v=(v<<8)|bytes[at+i];return v;}
static void source_change(void*p){
 if(p==(void*)&banks.desc.value){banks.desc.value.unk4^=0x5500u;banks.desc.value.unk6=0xFFFEu;}
 else {structC1D70Source*s=p;(void)cbfd_source(p);s->unk4^=0x55u;s->unk6=0xFFFEu;}
}
static void effect(u32 target){
 ProjectedActorC40858F80*a=&banks.actors.rows[context.slot];
 store32(banks.mark,target);
 if(target==T_EMIT){
  if(context.mutation==1){
   static const f32 positions[5][3]={{17.75f,-91.25f,255.5f},{32767.75f,32768.25f,65535.75f},{-32768.75f,-32769.5f,-65536.75f},{-0.0f,0.0f,-0.5f},{2147483520.0f,-2147483008.0f,16384.99f}};
   const f32*p=positions[(context.position+1)%5];a->x=p[0];a->y=p[1];a->z=p[2];a->alpha=3;a->width=255;a->active=3;a->frame=-1;
  }else if(context.mutation==2){unsigned index=context.definition<70?context.definition:11;source_change(banks.table.rows[index]);}
  else if(context.mutation==3)banks.output.rows[0x300/8].words.w0=0x12345678u;
  else if(context.mutation==4)banks.enable.value=255;
 }else if(target==T_TRANSFORM){
  if(context.mutation==5){banks.frame.value^=1;banks.viewIndex.value=banks.viewIndex.value==0?3:0;}
  else if(context.mutation==6)banks.near.value=1.25f;
 }else if(target==T_DRAW){
  if(context.mutation==7){context.packet->flipFlags=0xA7;a->active=0;}
  else if(context.mutation==8){banks.desc.value.unk4=0xBEEF;banks.output.rows[0x308/8].words.w0=0x89ABCDEFu;}
 }
}
INDEX_BODY
s32 func_1502C3BC(s32 slot){u32 a[]={ (u32)slot };cbfd_observe(T_INDEX,1,a);return actual_1502C3BC(slot);}
s32 func_15094F70(s32 commands,structC1D70Source *source,s32 frame,u8 *packet,s32 v4,s32 v5,s32 v6,s32 v7,s32 v8){
 u32 a[]={cbfd_cursor((void*)(uintptr_t)commands),cbfd_source(source),(u32)frame,cbfd_packet(packet),(u32)v4,(u32)v5,(u32)v6,(u32)v7,(u32)v8};
 cbfd_observe(T_PREPARE,9,a);
 {u32 d[]={a[1],(u32)frame,a[3]};cbfd_observe(T_DESCRIBE,3,d);}
 /* Fixture boundary: seed ONLY the four bytes left indeterminate by the root
    and original descriptor helper. Never inspect native preinitialization bytes. */
 for(unsigned i=0;i<4;i++){unsigned at=(unsigned[]){11,12,14,15}[i];packet[at]=(u8)((context.phase-20u+at)*17u+context.seed*13u+0xA5u);}
 context.packet->descriptor=&banks.desc.value;
 {u32 value=source_read(source,0,4);if(value>=0x10000000u){s32 index=(s32)((value-0x80400000u)/4u)+(frame>>8);if(value!=0x80400200u||index<0||index>=256)cbfd_die(4);value=banks.frames.rows[index];}banks.desc.value.unk0=value;}
 /* Read each source field after preceding stores: source may be descriptor. */
 banks.desc.value.unk4=(u16)source_read(source,6,2);
 banks.desc.value.unk6=(u16)source_read(source,8,2);
 banks.desc.value.unk8=(u8)source_read(source,10,1);
 banks.desc.value.unk9=(u8)source_read(source,11,1);
 banks.desc.value.unkA=(u8)source_read(source,4,1);
 {u32 e[]={a[0],0x800D2C90u,(u32)v4,(u32)v5,0,(u32)v6,(u32)v7,256,256,(u32)v8};cbfd_observe(T_EMIT,10,e);}
 effect(T_EMIT);return commands+(context.mutation==9?0:(s32)(8u*(1u+context.seed%2u)));
}
PROJECT_BODY
s32 func_1509563C(f32 x,f32 y,f32 z,f32*sx,f32*sy,f32*d,f32*w,f32 maximum){
 f32*p[]={sx,sy,d,w};u32 a[]={cbfd_word(x),cbfd_word(y),cbfd_word(z),cbfd_out(0),cbfd_out(1),cbfd_out(2),cbfd_out(3),cbfd_word(maximum)};
 for(unsigned i=0;i<4;i++){if(!p[i]||((uintptr_t)p[i]&3u))cbfd_die(4);for(unsigned j=0;j<i;j++)if(p[i]==p[j])cbfd_die(4);context.outs[i]=p[i];}
 cbfd_observe(T_PROJECT,8,a);return actual_1509563C(x,y,z,sx,sy,d,w,maximum);
}
RENDER_BODY
Gfx*func_15095760(Gfx*out,s16*packet){u32 a[]={cbfd_cursor(out),cbfd_packet(packet)};cbfd_observe(T_RENDER,2,a);return actual_15095760(out,packet);}
void func_150A7A00(f32 matrix[4][4],f32 x,f32 y,f32 z,f32*sx,f32*sy,f32*d,f32*w){
 unsigned i=(unsigned)banks.frame.value;f32*p[]={sx,sy,d,w};u32 a[]={0x800D2CA8u+i*64u,cbfd_word(x),cbfd_word(y),cbfd_word(z),cbfd_out(0),cbfd_out(1),cbfd_out(2),cbfd_out(3)};
 if(i>1||matrix!=banks.matrices[i])cbfd_die(4);for(i=0;i<4;i++)if(p[i]!=context.outs[i])cbfd_die(4);cbfd_observe(T_TRANSFORM,8,a);
 *sx=17.25f;*sy=-91.5f;*d=0.25f;*w=(const f32[]){0.5f,1.0f,1.5f,2.0f,3999.0f,4000.0f,4096.0f}[context.projection%7];effect(T_TRANSFORM);
}
s32 func_15095A90(s32 out,s32 packet,f32 x,f32 y,f32 w,s32 v5,s32 v6,s32 v7,s32 v8){u32 a[]={cbfd_cursor((void*)(uintptr_t)out),cbfd_packet((void*)(uintptr_t)packet),cbfd_word(x),cbfd_word(y),cbfd_word(w),(u32)v5,(u32)v6,(u32)v7,(u32)v8};cbfd_observe(T_DRAW,9,a);effect(T_DRAW);return out+(context.mutation==10?24:8);}
'''

CALLER=r'''#include "native-v20.h"
Gfx *cbfd_run(unsigned mode,Gfx*p,s32 slot){if(mode==0)return func_1502C408(p,slot);if(mode==1){Gfx*(*f)(Gfx*,s32)=func_1502C408;return f(p,slot);}else {Gfx*(*volatile f)(Gfx*,s32)=func_1502C408;return f(p,slot);}}
'''

DRIVER=r'''#include "native-v20.h"
Banks banks;Context context;static u8 scratch[WIRE_SIZE];
static void*regions[]={&banks.actors,&banks.table,&banks.sources,&banks.frames,&banks.output,&banks.desc,banks.views,banks.matrices,&banks.frame,&banks.viewBase,&banks.viewIndex,&banks.near,&banks.enable,banks.mark};
static const u32 sizes[]={21144,312,872,1056,4128,32,768,128,16,16,16,16,16,16};
static const u32 offsets[]={0,21144,21456,22328,23384,27512,27544,28312,28440,28456,28472,28488,28504,28520};
static u32 little(const u8*p){return(u32)p[0]|((u32)p[1]<<8)|((u32)p[2]<<16)|((u32)p[3]<<24);}
static u32 big(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void store32(u8*p,u32 v){p[0]=(u8)(v>>24);p[1]=(u8)(v>>16);p[2]=(u8)(v>>8);p[3]=(u8)v;}
void cbfd_copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static void fill(void*d,u32 v,u32 n){u8*p=d;while(n--)*p++=(u8)v;}
static int cmp(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 1;return 0;}
static s32 syscall3(s32 n,s32 a,s32 b,s32 c){s32 v;__asm__ volatile("int $0x80":"=a"(v):"0"(n),"b"(a),"c"(b),"d"(c):"memory","cc");return v;}
void cbfd_die(int n){syscall3(1,n,0,0);__builtin_unreachable();}
u32 cbfd_word(f32 f){u32 v;cbfd_copy(&v,&f,4);return v;}
u32 cbfd_cursor(const void*p){uintptr_t b=(uintptr_t)banks.output.rows,v=(uintptr_t)p;if(v<b||v>b+4096u||(v-b)%8u)cbfd_die(4);return 0x60000u+v-b;}
u32 cbfd_source(const void*p){uintptr_t b=(uintptr_t)banks.sources.rows,v=(uintptr_t)p;if(p==(const void*)&banks.desc.value)return 0x800D2C90u;if(v<b||v>=b+840u||(v-b)%12u)cbfd_die(4);return 0x80500000u+v-b;}
u32 cbfd_packet(const void*p){if(!p)cbfd_die(4);if(!context.packet)context.packet=(ProjectedPacket95B08*)p;if(p!=(const void*)context.packet)cbfd_die(4);return 0x40000u+context.phase-20u;}
u32 cbfd_out(unsigned i){return 0x40000u+context.phase-200u+(const u32[]){68,64,60,56}[i];}
static void reverse(u8*p,unsigned n){for(unsigned i=0;i<n/2;i++){u8 x=p[i];p[i]=p[n-1-i];p[n-1-i]=x;}}
/* Byte representation conversion never evaluates arbitrary unused float bits. */
static void field(u8*wire,unsigned region,void*at,unsigned n){u32 d=(u32)((u8*)at-(u8*)regions[region]);if(d+n>sizes[region])cbfd_die(2);reverse(wire?wire+offsets[region]+d:at,n);}
static void fields(u8*wire){unsigned i,j,k;
 for(i=0;i<26;i++){ProjectedActorC40858F80*a=&banks.actors.rows[i];field(wire,0,&a->active,4);field(wire,0,&a->x,4);field(wire,0,&a->y,4);field(wire,0,&a->z,4);field(wire,0,&a->frame,2);}
 for(i=0;i<70;i++){structC1D70Source*s=&banks.sources.rows[i];field(wire,2,&s->unk0,4);field(wire,2,&s->unk6,2);field(wire,2,&s->unk8,2);}
 for(i=0;i<256;i++)field(wire,3,&banks.frames.rows[i],4);
 for(i=0;i<512;i++){field(wire,4,&banks.output.rows[i].words.w0,4);field(wire,4,&banks.output.rows[i].words.w1,4);}
 field(wire,5,&banks.desc.value.unk0,4);field(wire,5,&banks.desc.value.unk4,2);field(wire,5,&banks.desc.value.unk6,2);
 for(i=0;i<2;i++){for(j=12;j<=56;j+=4)field(wire,6,(u8*)&banks.views[i]+j,4);for(j=0;j<20;j++)for(k=0;k<8;k++)field(wire,6,(u8*)&banks.views[i].viewports[j]+2*k,2);for(j=0;j<16;j++)field(wire,7,(u8*)&banks.matrices[i]+4*j,4);}
 field(wire,8,&banks.frame.value,4);field(wire,11,&banks.near.value,4);
}
static void decode(const u8*p){fill(&banks,0xA5,sizeof(banks));for(unsigned i=0;i<14;i++)cbfd_copy(regions[i],p+offsets[i],sizes[i]);fields(NULL);for(unsigned i=0;i<70;i++){u32 a=big(p+offsets[1]+16+4*i);if(a==0x800D2C90u)banks.table.rows[i]=(u8*)&banks.desc.value;else {if(a<0x80500000u||a>=0x80500348u||(a-0x80500000u)%12u)cbfd_die(2);banks.table.rows[i]=(u8*)&banks.sources.rows[(a-0x80500000u)/12u];}}if(big(p+offsets[9]+4)!=0x50000u)cbfd_die(2);banks.viewBase.value=(u8*)banks.views;}
void cbfd_encode(u8*p){for(unsigned i=0;i<14;i++)cbfd_copy(p+offsets[i],regions[i],sizes[i]);fields(p);for(unsigned i=0;i<70;i++)store32(p+offsets[1]+16+4*i,cbfd_source(banks.table.rows[i]));if(banks.viewBase.value!=(u8*)banks.views)cbfd_die(5);store32(p+offsets[9]+4,0x50000u);}
static void packet_wire(u8*p){ProjectedPacket95B08*q=context.packet;cbfd_copy(p,q,20);for(unsigned i=0;i<5;i++)reverse(p+2*i,2);if(q->descriptor!=&banks.desc.value)cbfd_die(4);store32(p+16,0x800D2C90u);}
void cbfd_observe(u32 target,u32 argc,const u32*a){const u8*p;if(context.index>=context.ncalls||argc>10)cbfd_die(4);p=context.calls+68u*context.index;if(little(p)!=target||little(p+4)!=argc)cbfd_die(4);for(unsigned i=0;i<10;i++)if(little(p+8+4*i)!=(i<argc?a[i]:0))cbfd_die(4);cbfd_encode(scratch);if(cmp(scratch,context.snapshots+(size_t)context.index*WIRE_SIZE,WIRE_SIZE))cbfd_die(5);if(target==T_RENDER||target==T_DRAW){u8 q[20];packet_wire(q);if(cmp(q,p+48,20))cbfd_die(6);}context.index++;}
static u8 vector_storage[128u*1024u*1024u];
__attribute__((used,externally_visible)) int cbfd_native_run(void){const u8*p,*end;u32 total=0,length,count=0,runs=0;s32 fd,got;
 fd=syscall3(5,(s32)(uintptr_t)"VECTOR_PATH",0,0);if(fd<0)return 2;got=syscall3(19,fd,0,2);if(got<=0||(u32)got>sizeof(vector_storage))return 2;length=(u32)got;if(syscall3(19,fd,0,0)<0)return 2;
 while(total<length){got=syscall3(3,fd,(s32)(uintptr_t)(vector_storage+total),(s32)(length-total));if(got<=0)return 2;total+=(u32)got;}if(syscall3(6,fd,0,0)<0)return 2;p=vector_storage;end=p+length;
 while(p<end){u32 frame,ncalls;const u8*initial,*want;size_t expected;if((size_t)(end-p)<64)return 2;frame=little(p);ncalls=little(p+60);expected=64u+68u*ncalls+(size_t)(ncalls+2u)*WIRE_SIZE;if(frame!=expected||frame>(size_t)(end-p))return 2;initial=p+64u+68u*ncalls;want=initial+WIRE_SIZE;
  for(unsigned mode=0;mode<3;mode++){Gfx*result;u32 values[13];fill(&context,0,sizeof(context));for(unsigned i=0;i<13;i++)values[i]=little(p+4+4*i);cbfd_copy(&context,values,sizeof(values));context.ncalls=ncalls;context.calls=p+64;context.snapshots=want+WIRE_SIZE;decode(initial);result=cbfd_run(mode,banks.output.rows,(s32)context.slot);if(context.index!=ncalls||cbfd_cursor(result)!=little(p+56))cbfd_die(4);cbfd_encode(scratch);if(cmp(scratch,want,WIRE_SIZE))cbfd_die(5);for(unsigned i=0;i<16;i++)if(banks.lower[i]!=0xA5||banks.upper[i]!=0xA5)cbfd_die(5);runs++;}
  p+=frame;count++;
 }return count==VECTOR_COUNT&&runs==3u*VECTOR_COUNT&&p==end?0:2;
}
__asm__(".text\n.globl _start\n.type _start,@function\n_start:\nandl $-16,%esp\ncall cbfd_native_run\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n.size _start,.-_start\n");
'''

def vectors():
    dest=O/'native-vectors-v20.bin';assert not dest.exists();rows=cases();truth=struct.unpack('>128I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v5-owner.o',FN),SYMBOLS))
    with dest.open('wb')as f:
        for j,c in enumerate(rows):
            initial=fixture(c);m=compare(truth,c);compare(raw,c);packets={t:b for t,p,b in m.packet_observations};calls=b''.join(struct.pack('<12I',t,len(a),*(list(a)+[0]*(10-len(a))))+(packets[t]if t in(RENDER,DRAW)else bytes(20))for t,a in m.calls);body=calls+wire(initial)+wire(m.memory)+b''.join(b for _,_,b in m.observations);head=struct.pack('<16I',64+len(body),*(U(v)for v in c.__dict__.values()),m.r[2],len(m.calls));f.write(head+body)
            if j%50==0:print('NATIVE_VECTORS',j,flush=True)
    (O/'vectors-v20.json').write_text(json.dumps(dict(passed=True,vectors=len(rows),fresh_original_and_raw_guest_runs=2*len(rows),public_wire_bytes=W,SHA256=sha(dest)),indent=2)+'\n');return dest,rows

def compile_one(source,obj,opt,label):
    flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-fsanitize=float-cast-overflow']
    if opt!='-O0':flags+=['-flto','-Werror=lto-type-mismatch']
    q=subprocess.run([*flags,'-I',O.relative_to(R).as_posix(),'-c',source.relative_to(R).as_posix(),'-o',obj.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return flags

def link(objects,exe,flags,label):
    q=subprocess.run([*flags,'-Werror=lto-type-mismatch',*[p.relative_to(R).as_posix()for p in objects],'-o',exe.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr)

def main():
    dest=O/'native-v20.json';assert not dest.exists()
    for n in('selected-source-v5','model-v10','owner-sdk-v11','proof-v13','objects-v17','callers-v19'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    s=(O/'candidate-v5.c').read_text();other=(B/'conker/src/game/generated_C1D70.c').read_text();root='#include "native-v20.h"\n'+function(s,FN)
    header=HEADER.replace('TYPEDEFS','\n'.join(typedef(s,n)for n in('structC1D70Source','structC1D70Descriptor','ProjectedPacket95B08','ProjectedActorC40858F80'))+'\n'+typedef(other,'ProjectedViewFrame95760')).replace('WIRE_SIZE=WIRE','WIRE_SIZE='+str(W))
    providers=PROVIDERS.replace('INDEX_BODY',function(s,'func_1502C3BC').replace('s32 func_1502C3BC(','static s32 actual_1502C3BC(')).replace('PROJECT_BODY',function(other,'func_1509563C').replace('s32 func_1509563C(','static s32 actual_1509563C(')).replace('RENDER_BODY',function(other,'func_15095760').replace('Gfx *func_15095760(','static Gfx *actual_15095760('))
    vector,rows=vectors();files={'native-v20.h':header,'native-v20-root.c':root,'native-v20-providers.c':providers,'native-v20-caller.c':CALLER,'native-v20-driver.c':DRIVER.replace('VECTOR_PATH',vector.relative_to(R).as_posix()).replace('VECTOR_COUNT',str(len(rows)))}
    for name,text in files.items():p=O/name;assert not p.exists();p.write_text(text)
    finish(root,rows)

def finish(root,rows):
    profiles={};built={}
    for opt in('-O0','-O2','-O3'):
        label='native-v20-'+opt[1:];objects=[]
        for role in('root','providers','caller','driver'):
            obj=O/(label+'-'+role+'.o');flags=compile_one(O/('native-v20-'+role+'.c'),obj,opt,label+'-'+role);objects.append(obj)
        exe=O/label;link(objects,exe,flags,label+'-link');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);(O/(label+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.returncode,q.stdout+q.stderr);profiles[opt]=dict(passed=True,root_calls=3*len(rows),translation_units=4,exe_SHA256=sha(exe));built[opt]=(objects,flags);print(label,'PASS',flush=True)
    controls=[];mutations=[('gate','if (D_800BEAC0 != 0)','if (D_800BEAC0 == 0)'),('alpha','if (alpha == 0)','if (alpha != 0)'),('signed-width','width = actor->width;','width = (s8)actor->width;'),('unsigned-frame','frame, (u8 *)&packet','(u16)frame, (u8 *)&packet'),('extent19','width * 19','width * 18'),('extent15','width * 15','width * 14'),('half-width','(width / 2)','(width / 4)'),('alpha-output','packet.alpha = alpha;','packet.alpha = 1;'),('flip','packet.flipFlags = 0;','packet.flipFlags = 1;'),('discard-render-cursor','commands = func_15095760(commands, packet.coordinates);','(void)func_15095760(commands, packet.coordinates);'),('return-cursor','return commands;\n}','return commands - 1;\n}')]
    objects,flags=built['-O2']
    for name,a,b in mutations:
        assert a in root,(name,a);p=O/('native-v20-bad-'+name+'.c');p.write_text(root.replace(a,b));obj=p.with_suffix('.o');compile_one(p,obj,'-O2','native-v20-bad-'+name+'-compile');exe=p.with_suffix('');link([obj,*objects[1:]],exe,flags,'native-v20-bad-'+name+'-link');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);(O/('native-v20-bad-'+name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode in(4,5,6),(name,q.returncode,q.stdout+q.stderr);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,vectors=len(rows),total_root_calls=9*len(rows),profiles=profiles,translation_units=4,public_wire_bytes=W,all_public_bytes_helper_arguments_boundary_snapshots_and_returned_cursor_equal=True,all20_defined_packet_bytes_at_RENDER_and_DRAW_equal=True,no_output_masks=True,canonical_big_endian_Source_Descriptor_alias_sequence=True,three_actual_C_fragments_INDEX_PROJECT_RENDER=True,native_PREPARE_DESCRIBE_are_explicit_typed_contract_providers=True,all_five_literal_original_helpers_execute_in_guest=True,fixture_seeds_only_originally_indeterminate_packet_bytes=[11,12,14,15],no_native_preinitialization_private_packet_read_or_physical_stack_parity_claim=True,strict_aliasing_UBSan_and_float_cast_overflow_traps_fatal_LTO=True,shared_readonly_vector_no_embedding=True,defined_C_negative_controls=controls,source_installed=False,new_matching_credit=0)
    (O/'native-v20.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
