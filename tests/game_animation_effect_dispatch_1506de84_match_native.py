"""SDK32 direct + connected C animation event dispatch with bounded, clobbering providers."""
from tools.tests.game_animation_effect_dispatch_1506de84_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v10'
H='''#include <ultra64.h>
#include "structs.h"
extern struct127 *D_800D154C;
extern u8 D_800C3E78, D_800C35EA;
extern f32 D_800D1874, D_800D1878;
extern s32 D_800D1580, D_800D1880;
void func_1506BA4C(s32,s32);
s32 func_150ADA20(void);
void func_1506DE84(void);
void func_1506E0EC(void);
void func_1506E2CC(void);
f32 func_1506AD30(struct127 *, f32, u8);
'''
D=r'''
_Static_assert(__builtin_offsetof(struct127,unk28)==40 && __builtin_offsetof(struct127,x_position)==20 && __builtin_offsetof(struct127,z_position)==28 && __builtin_offsetof(struct127,y_position)==24,"actor");
_Static_assert(sizeof(AnimationEvent1506AD30)==12 && __builtin_offsetof(AnimationEvent1506AD30,command)==7 && __builtin_offsetof(AnimationEvent1506AD30,payload)==8,"command");
struct127 *D_800D154C;
u8 D_800C3E78,D_800C35EA,D_800C365E,D_80099A30[9];
f32 D_800D1874,D_800D1878,D_80099D8C=0.1f,D_80099D90=0.03f,D_80099D94=0.02f;
s32 D_800D1580,D_800D1880;
static struct127 a,b;
static struct197 state;
static AnimationEvent1506AD30 ev[2];
void (*D_800863FC[165])(void)={[78]=func_1506DE84};
static u32 curr,stage;
static u32 as_word(f32 x){u32 v;__builtin_memcpy(&v,&x,4);return v;}
static f32 as_float(u32 v){f32 x;__builtin_memcpy(&x,&v,4);return x;}
__attribute__((noreturn)) static void stop(int status){
    __asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");
    __builtin_unreachable();
}
static void take(u32 target,u32 n,const u32* p){
    const u32 *v=vectors[curr];u32 j;
    if(stage>=v[7])stop(42);
    const u32 *row=&v[8+11*stage++];
    if(row[0]!=target||row[1]!=n||row[2]!=(u32)D_800D1580)stop(42);
    for(j=0;j<n;++j)if(row[3+j]!=p[j])stop(42);
}
s32 func_150ADA20(void){take(0x150ada20,0,0);if(vectors[curr][4])D_800D154C=&b;return (s32)vectors[curr][2];}
s32 func_151875E0(f32 x,f32 y,f32 z,s32 t,s32 u,s32 v,f32 w,f32 h){
    take(0x151875e0,8,(u32[]){as_word(x),as_word(y),as_word(z),t,u,v,as_word(w),as_word(h)});
    if(vectors[curr][4])D_800D1580=0x12345678;return -7;
}
void func_1506BA4C(s32 x,s32 y){take(0x1506ba4c,2,(u32[]){x,y});}
void func_1516F1C0(s32 a,s32 b,s32 c,s32 d){take(0x1516f1c0,4,(u32[]){a,b,c,d});}
void func_1516F2F8(s32 a,s32 b,s32 c,s32 d,s32 e,s32 f){take(0x1516f2f8,6,(u32[]){a,b,c,d,e,f});}
void func_1506E0EC(void){take(0x1506e0ec,0,0);}
void func_1506E2CC(void){take(0x1506e2cc,0,0);}
void func_150AFE64(s32 x){take(0x150afe64,1,(u32[]){x});}
void func_150AFDB0(void){take(0x150afdb0,0,0);}
__attribute__((force_align_arg_pointer)) void _start(void){
    a.x_position=1.25f;a.y_position=2.0f;a.z_position=-5.0f;
    b.x_position=8.0f;b.y_position=-10.0f;b.z_position=-0.0f;
    a.unk2D0=&state;a.pad1C4=(u32)ev;ev[0].frame=1.0f;ev[0].command=78;ev[1].frame=1000.0f;
    for(curr=0;curr<sizeof(vectors)/sizeof(vectors[0]);curr++){
        const u32 *v=vectors[curr];stage=0;D_800D154C=&a;D_800C3E78=v[3];a.unk28=as_float(v[1]);
        if(v[5]){
            a.unk138=0;D_800D1580=0x1234;ev[0].payload.word=v[0];
            if(func_1506AD30(&a,3.0f,0)!=0.0f||a.unk138!=1||as_word(D_800D1874)!=v[0])stop(42);
        }else{D_800D1580=(s32)v[0];func_1506DE84();}
        if(stage!=v[7]||(u32)D_800D1580!=v[6]||D_800D154C!=((v[0]==1&&v[4])?&b:&a))stop(42);
    }
    stop(0);
}
'''
def main():
    dest=O/'native-v10.json';assert not dest.exists();N.mkdir(exist_ok=True)
    src=(O/'try-v4-local.c').read_text();walker=src[src.index('/* Animation commands are twelve-byte'):src.index('void func_1506AF74(void) {')]
    body=src[src.index('extern f32 D_80099D8C,'):src.index('extern f32 D_80099D98,')]
    vec=[]
    for c in vectors():
        if c.caller and c.sel in (0x7fffffff,0xffffffff):continue
        calls,new=reference(c);calls=[a for a in calls if a[0]!=ENTRY]
        values=[c.sel,c.gate,c.random,c.player,c.swap,c.caller,new,len(calls)]
        for target,args,sel in calls:values.extend([target,len(args),sel,*args,*([0]*(8-len(args)))])
        assert len(values)<=41;vec.append(values)
    data='static const u32 vectors[][41]={\n'+''.join('{'+','.join('0x%xU'%x for x in row)+'},\n' for row in vec)+'};\n'
    (N/'driver.c').write_text(H+walker+data+D)
    results=[]
    changes={'positive':None,'limit':('< 64U','< 63U'),'gate':('0.0f ==','0.0f !='),'payload':('0x106','0x107'),'scale':('scale, scale','scale, D_80099D94'),'long':('60, 120','60, 121'),'player':('16, 255, 0','16, 254, 0')}
    for name,change in changes.items():
        source=N/(name+'.c')
        if change:assert body.count(change[0])==1
        source.write_text(H+(body.replace(*change) if change else body))
        for opt in ('-O0','-O2','-O3'):
            exe=N/(name+opt+'.exe')
            flags=native_command(opt)+['-fstrict-aliasing','-Werror=lto-type-mismatch','-fno-builtin']+(['-flto']if opt!='-O0'else[])
            q=subprocess.run(flags+[str(source),str(N/'driver.c'),'-o',str(exe)],cwd=R,capture_output=True,text=True)
            exe.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert not q.returncode and not(q.stdout or q.stderr),(name,opt,q.stderr[:900])
            q=subprocess.run([str(exe)],capture_output=True,timeout=15)
            assert q.returncode==(42 if change else 0),(name,opt,q.returncode)
            results.append([name,opt,q.returncode])
    report=dict(passed=True,SDK32=True,strict_aliasing=True,UBSan_trap=True,caller_C=True,caller_vectors=sum(x[5] for x in vec),vectors=len(vec),positive_entries=len(vec)*3,effective_C_controls=18,results=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
