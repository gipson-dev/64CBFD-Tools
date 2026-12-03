"""N195 SDK32 separate-TU aliases, byte projection, O0/O2/O3 and controls."""
from dataclasses import astuple
import struct,subprocess
from tools.experiments import game_vertical_motion_1505a770_compile as q
from tools.tests import game_vertical_motion_1505a770_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
def main():
    blob=bytearray();cases=[]
    for c in g.corpus():
        initial=g.fixture(c)
        if not g.domain(initial,c):continue
        after,written,count=g.reference(initial,c);mask=(1 if 24 in written else 0)|(2 if 32 in written else 0)
        blob.extend(struct.pack('<12I',*(g.U(v) for v in (*astuple(c),g.digest(after,written),mask))));cases.append(c)
    rows=q.O/'native-rows.bin';rows.write_bytes(blob);asm=q.O/'native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+rows.relative_to(q.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
    header='''#include <ultra64.h>
#include "structs.h"
extern f32 *motion_time,*motion_step;
#define D_800D1550 (motion_time)
#define D_800994DC (*motion_step)
void func_1505A770(struct127 *);
'''
    (q.O/'native-view.h').write_text(header)
    fixture=r'''#include "native-view.h"
struct Row{u32 time,step,velocity,gravity,gate,height,time_alias,step_alias,seed,phase,digest,written;};
extern const struct Row fixture_rows[];
struct ActorStore{u8 pre[4];struct127 value;u8 post[4];};
struct FloatStore{u8 pre[4];f32 value;u8 post[4];};
struct PoolStore{u8 pre[4];u8 value[16];u8 post[4];};
static struct ActorStore actor_store,other_store;static struct FloatStore time_store,step_store;static struct PoolStore pool_store;
f32 *motion_time,*motion_step;static const struct Row*c;
static u32 fieldbits(const f32*p){const u8*b=(const u8*)p;return b[0]|((u32)b[1]<<8)|((u32)b[2]<<16)|((u32)b[3]<<24);}
static void setf(f32*p,u32 v){u32 i;u8*b=(u8*)p;for(i=0;i<4;i++)b[i]=(u8)(v>>(8*i));}
static f32*field(u32 off){switch(off){case 24:return &actor_store.value.y_position;case 32:return &actor_store.value.y_velocity;case 36:return &actor_store.value.gravity;default:return &actor_store.value.unk28;}}
static void fill(void*v,u32 n){u32 i;u8*b=v;for(i=0;i<n+8;i++)b[i]=(u8)(((s32)i-4)*29+c->seed*11u+90u);}
static void setup(void){u32 i;static const u8 constants[]={0x3d,0x4c,0xcc,0xcd,0x3d,0x4c,0xcc,0xcd};
 fill(&actor_store,812);fill(&other_store,812);fill(&time_store,4);fill(&step_store,4);fill(&pool_store,16);
 setf(&actor_store.value.y_position,c->height);setf(&actor_store.value.y_velocity,c->velocity);setf(&actor_store.value.gravity,c->gravity);setf(&actor_store.value.unk28,c->gate);
 setf(&time_store.value,c->time);setf(&step_store.value,c->step);
 motion_time=(s32)c->time_alias<0?&time_store.value:field(c->time_alias);motion_step=(s32)c->step_alias<0?&step_store.value:field(c->step_alias);
 setf(motion_time,c->time);setf(motion_step,c->step);for(i=0;i<8;i++)pool_store.value[i]=constants[i];}
static u32 isnanbits(u32 v){return (v&0x7f800000u)==0x7f800000u&&(v&0x7fffffu);}
static u32 digest(void){u32 h=2166136261u,r,i,n,b,off,w,at,flag;const u8*p;
 for(r=0;r<5;r++){n=r<2?812:r<4?4:16;p=r==0?(const u8*)&actor_store:r==1?(const u8*)&other_store:r==2?(const u8*)&time_store:r==3?(const u8*)&step_store:(const u8*)&pool_store;
  for(i=0;i<n+8;i++){b=p[i];if(i>=4&&i<n+4){off=i-4;
   if(r==0&&((off>=24&&off<28)||(off>=32&&off<44))){at=off&~3u;w=fieldbits(field(at));flag=at==24?1:at==32?2:0;if((c->written&flag)&&isnanbits(w))w=0x7fc00000u;b=(u8)(w>>(24-8*(off%4)));}
   else if(r==2||r==3){w=fieldbits(r==2?&time_store.value:&step_store.value);b=(u8)(w>>(24-8*off));}
  }h=(h^(u8)b)*16777619u;}}
 return h;}
int run_fixture(void){u32 row;
 if(sizeof(void*)!=4||sizeof(struct127)!=812||sizeof(actor_store)!=820||sizeof(time_store)!=12||sizeof(pool_store)!=24||
 __builtin_offsetof(struct127,y_position)!=24||__builtin_offsetof(struct127,y_velocity)!=32||__builtin_offsetof(struct127,gravity)!=36||__builtin_offsetof(struct127,unk28)!=40||sizeof(actor_store.value.y_velocity)!=4)return 30;
 for(row=0;row<@@COUNT@@;row++){c=&fixture_rows[row];setup();func_1505A770(&actor_store.value);if(digest()!=c->digest){u32 d[3]={row,digest(),c->digest};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(d),"d"(sizeof(d)):"memory");return 20;}}return 0;}
__attribute__((naked,noreturn))void _start(void){__asm__ volatile("andl $-16,%esp\n\tcall run_fixture\n\tmovl %eax,%ebx\n\tmovl $1,%eax\n\tint $0x80");}
'''.replace('@@COUNT@@',str(len(cases)))
    harness=q.O/'native-fixture.c';harness.write_text(fixture);body=q.body()
    fallback='''        actor->y_velocity -= actor->gravity * D_800D1550[0];
        actor->y_position += actor->y_velocity * D_800D1550[0] * 0.5f;'''
    assert body.count(fallback)==1
    controls={
        'wrong-divisor':body.replace('D_800D1550[0] / D_800994DC','D_800D1550[0] / (D_800994DC * 2.0f)'),
        'wrong-half-step':body.replace(' * 0.05f',' * 0.1f'),
        'inclusive-loop-bound':body.replace('index < steps','index <= steps'),
        'wrong-gate':body.replace('actor->unk28 != 0.0f','actor->unk28 == 0.0f'),
        'missing-loop-height':body.replace('            actor->y_position += actor->y_velocity * 0.05f;\n',''),
        'wrong-terminal-speed':body.replace('-500.0f','-499.0f'),
        'wrong-fallback-weight':body.replace(' * 0.5f',' * 1.0f'),
        'cached-fallback-time':body.replace(fallback,'''        { f32 elapsed = D_800D1550[0];
        actor->y_velocity -= actor->gravity * elapsed;
        actor->y_position += actor->y_velocity * elapsed * 0.5f; }'''),
        'clamp-before-height':body.replace(fallback,'''        actor->y_velocity -= actor->gravity * D_800D1550[0];
        if (actor->y_velocity < -500.0f) actor->y_velocity = -500.0f;
        actor->y_position += actor->y_velocity * D_800D1550[0] * 0.5f;'''),
        'recomputed-decrement':body.replace('    f32 decrement;\n','').replace('        decrement = actor->gravity * D_800994DC;\n','').replace('actor->y_velocity -= decrement;','actor->y_velocity -= actor->gravity * D_800994DC;')}
    assert all(v!=body for v in controls.values());results=[]
    for opt,label,code in [(opt,'selected',body) for opt in ('O0','O2','O3')]+[('O2',k,v) for k,v in controls.items()]:
        source=q.O/('native-'+label+'-'+opt+'.c');source.write_text('#include "native-view.h"\n'+code);binary=source.with_suffix('')
        q.run(native_command('-'+opt)+['-fstrict-aliasing','-Wl,-e,_start','-o',str(binary),str(source),str(harness),str(asm)],q.R,binary.name+'-compile.log')
        p=subprocess.run([str(binary)],capture_output=True,timeout=30);assert p.returncode in ((0,) if label=='selected' else (20,-4)),(label,opt,p.returncode,p.stdout.hex(),p.stderr)
        results.append(dict(label=label,profile=opt,exit=p.returncode));print(label,opt,p.returncode,flush=True)
    return q.report('native-screen',dict(function=q.FN,cases=len(cases),executions=3*len(cases),profiles=['O0','O2','O3'],negative_controls=len(controls),results=results,separate_translation_units=True,strict_aliasing=True,trapping_UBSan=True,SDK32_fields_and_object_extents_asserted=True,all25_legal_native_time_step_storage_views=True,all_public_retained_and_guard_bytes_projected=True,NaN_projection='Only written height/velocity outputs compare NaN class; untouched input payloads remain bit-exact',source_installed=False,matching_credit=0))
if __name__=='__main__':main()
