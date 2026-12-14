"""SDK32 checks for the defined scroll and frame-layer inputs, with bounded trigonometry."""
from tools.tests.game_vertex_scroll_1510c8a8_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v19'
H='''#include <ultra64.h>
#include "structs.h"
f32 sinf(f32);
f32 cosf(f32);
'''
D=r'''
static VertexScroll1510C8A8 record;
static BaseTexCoord1510C8A8 seeds[2][256];
static Vtx buffers[2][512];
VertexScroll1510C8A8 *D_800D9E60[1]={&record};
u8 D_800D9E64;
Vtx *D_800B0E10[4]={buffers[0],buffers[1]};
s32 D_800BE9E4,D_800B0E00[2]={72,33};
u8 D_800BE616;
u16 D_800CBD4E;
static struct104 layer;
struct104 *D_800B0DF0=&layer;
static const u32 *v;
static u32 order;
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static void layer_cb(s32 a){check(a==-2);order=10*order+5;}
FrameLayerCallback D_8008CD04[2]={0,layer_cb};
void func_15165F70(void){order=10*order+1;}
void func_15195FF0(s32 a,s32 b){check(a==72 && b==33);order=10*order+2;}
void func_1517DE5C(void){order=10*order+6;}
void func_151880C0(void){order=10*order+7;}
static f32 value(f32 x,u32 n){
    union { f32 f;u32 u; } a={x};
    check(a.u==v[13] && record.phase==v[12]);
    order=10*order+n;
    a.u=v[11+n];return a.f;
}
f32 sinf(f32 x){return value(x,3);}
f32 cosf(f32 x){return value(x,4);}
__attribute__((force_align_arg_pointer)) void _start(void){
 for(u32 run=0;run<sizeof(vectors)/sizeof(vectors[0]);run++){
    v=vectors[run];order=0;
    D_800D9E64=v[0];record.mode=v[1];
    record.first=(s32)v[2]<0?0:seeds[0];record.second=(s32)v[3]<0?0:seeds[1];
    record.firstCount=record.first?v[2]:0;record.secondCount=record.second?v[3]:0;
    record.firstStart=v[4];record.secondStart=v[5];record.phase=v[6];record.step=v[7];
    record.radius=v[8];D_800BE9E4=v[9];D_800CBD4E=0xffdb;
    ((u8*)&layer)[11]=v[11]&1;D_800BE616=v[11]&2;
    for(int k=0;k<2;k++){
        for(int j=0;j<256;j++){
            seeds[k][j].s=32766+137*j+81*k;seeds[k][j].t=-32767-57*j-79*k;
        }
        for(int j=0;j<512;j++)for(int b=0;b<16;b++)((u8*)&buffers[k][j])[b]=0x55;
    }
    if(v[10])func_151749F8(0,-2);else func_1510C8A8();
    check(record.phase==v[12] && order==v[18] && D_800CBD4E==v[19]);
    for(int k=0;k<2;k++)for(int j=0;j<512;j++){
        int i=j-(s32)v[4+k];
        int write=v[0] && !v[1] && i>=0 && i<(s32)v[2+k];
        Vtx *dst=&buffers[k][j];
        for(int b=0;b<16;b++)if(b<8 || b>=12)check(((u8*)dst)[b]==0x55);
        check(dst->v.tc[0]==(write?(s16)(32766+137*i+81*k+(s32)v[16]):0x5555));
        check(dst->v.tc[1]==(write?(s16)(-32767-57*i-79*k+(s32)v[17]):0x5555));
    }
 }
 done(0);
}
'''
def main():
    dest=O/'native-v19.json';assert not dest.exists();N.mkdir(exist_ok=True)
    src=(O/'selected-v12.c').read_text()
    types=src[src.index('typedef struct {\n    s16 s, t;'):src.index('/* Apply a circular texture offset')]
    body=src[src.index('/* Apply a circular texture offset'):]
    caller=(B/'conker/src/game/generated_1A1E50.c').read_text()
    frame=caller[:caller.index('extern Mtx D_80089470')]+caller[caller.index('void func_151749F8(s32 unused, s32 view) {'):caller.index('/* Wrap the selected layer')]
    vec=[]
    for c in cases():
        if c.active==2 or c.alias or c.mutation or (c.first<0 and c.second>0 and c.active and not c.mode):continue
        runs=c.active and not c.mode and c.first>=0
        phase=(c.base+c.step*c.ticks)&65535 if runs else c.base
        angle=bits(phase*floating(SCALE_BITS))
        x,y=[trig(c,t,angle)for t in(SIN,COS)]
        ds,dt=[half(int(sing(c.radius*floating(a))))for a in(x,y)]
        order=('12' if c.caller else '')+('34' if runs else '')
        if c.caller:order+=('5' if c.seed&1 else '')+('' if c.seed&2 else '67')
        vec.append([c.active,c.mode,c.first,c.second,c.start0,c.start1,c.base,c.step,c.radius,c.ticks,c.caller,c.seed,phase,angle,x,y,ds,dt,int(order or '0'),(0xffdb+64*c.ticks*c.caller)&65535])
    data='static const u32 vectors[][20]={\n'+''.join('{'+','.join('0x%xU'%u32(x) for x in row)+'},\n' for row in vec)+'};\n'
    (N/'driver.c').write_text(H+types+frame+data+D)
    results=[]
    changes={'positive':None,'mode':('mode == 0','mode == 1'),'step':('phase +=','phase -='),'scale':('65536.0f','32768.0f'),'start':('+= scroll->secondStart','+= scroll->firstStart'),'s':('first[j].s +','first[j].s -'),'t':('second[j].t +','second[j].t -')}
    for name,change in changes.items():
        source=N/(name+'.c')
        if change:assert body.count(change[0])==1
        source.write_text(H+types+(body.replace(*change) if change else body))
        for opt in ('-O0','-O2','-O3'):
            exe=N/(name+opt+'.exe')
            flags=native_command(opt)+['-Wno-maybe-uninitialized','-fstrict-aliasing','-Werror=lto-type-mismatch','-fno-builtin']+(['-flto']if opt!='-O0'else[])
            q=subprocess.run(flags+[str(source),str(N/'driver.c'),'-o',str(exe)],cwd=R,capture_output=True,text=True)
            exe.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert not q.returncode and not(q.stdout or q.stderr),(name,opt,q.stderr[:900])
            q=subprocess.run([str(exe)],capture_output=True,timeout=15)
            assert q.returncode==(42 if change else 0),(name,opt,q.returncode)
            results.append([name,opt,q.returncode])
    report=dict(passed=True,SDK32=True,strict_aliasing=True,UBSan_trap=True,caller_C=True,caller_vectors=sum(x[10] for x in vec),vectors=len(vec),positive_entries=len(vec)*3,effective_C_controls=18,results=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
