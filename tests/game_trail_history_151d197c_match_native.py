"""Replay the production source directly and via the typed dispatcher on SDK32."""
from tools.tests.game_trail_history_151d197c_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v16'
old=(B/('conker/'+SOURCE)).read_text()
end=old.index('} LinkedEffectConfig151D1448;')+len('} LinkedEffectConfig151D1448;')
H='#include <ultra64.h>\n#include "structs.h"\n'+old[old.rindex('typedef struct {',0,end):end]+'\n'
D=r'''
#define OFF(s,f) __builtin_offsetof(s,f)
typedef struct {
    u8 head[28];s16 timer;u16 flags;
    u8 control[116];TrailSample151D197C *samples;LinkedEffectConfig151D1448 *config;u8 tail[4];
} Owner;
typedef struct { u8 pad[40];u8 *linked;u8 rest[4]; } Link;
typedef struct { u8 pad[332]; f32 scale; u8 rest[16]; } Actor;
typedef char Layout[sizeof(TrailSample151D197C)==40 && OFF(TrailSample151D197C,level)==20 &&
    OFF(TrailSample151D197C,width)==28 && sizeof(LinkedEffectConfig151D1448)==32 &&
    OFF(LinkedEffectConfig151D1448,parameters)==12 && sizeof(Owner)==160 && OFF(Owner,samples)==148 &&
    OFF(Owner,config)==152 && sizeof(Link)==48 && sizeof(Actor)==352?1:-1];
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static void equal(const void *vp,const u8 *p,unsigned size){
    const u8 *q=vp;for(unsigned i=0;i<size;i++)check(q[i]==p[i]);
}
static void copy(void *vp,const u8 *p,unsigned size){
    u8 *q=vp;for(unsigned i=0;i<size;i++)q[i]=p[i];
}
s32 func_151D197C(u8 *);
s32 D_800BE9E4;
s32 (*D_8008A200[15])(u8 *);
s32 (*D_8008A23C[18])(u8 *);
s32 (*D_8008A284[8])(u8 *)={[6]=func_151D197C};
void func_1516972C(u8 *a){done(43);}
static Owner base;
static Actor actor;
static Link link;
static LinkedEffectConfig151D1448 state;
static TrailSample151D197C samples[25];
static void one(const unsigned *r,unsigned via){
    u8 *a=(u8 *)&base;
    unsigned n=r[1];
    const u8 *in=stream+r[0],*want=in+192+n;
    copy(&base,in,160);copy(&state,in+160,32);copy(samples,in+192,n);
    base.config=&state;base.samples=samples;
    state.owner=r[2]?(u8 *)&link:0;link.linked=(u8 *)&actor;actor.scale=1.25f;
    if(via){
        u8 first=a[47],second=a[48],action=a[36];u16 flags=base.flags;
        a[47]=a[48]=0;a[36]=6;base.flags|=16;
        func_15147740(a);
        check(base.flags==(flags|16) && a[47]==0 && a[48]==0 && a[36]==6);
        a[47]=first;a[48]=second;a[36]=action;base.flags=flags;
    }else check(func_151D197C(a)==1);
    check(base.config==&state && base.samples==samples);
    check(state.owner==(r[2]?(u8 *)&link:0) && link.linked==(u8 *)&actor && actor.scale==1.25f);
    equal(&base,want,148);equal(a+156,want+156,4);
    equal((u8 *)&state+4,want+164,28);equal(samples,want+192,n);
}
__attribute__((force_align_arg_pointer)) void _start(void){
    for(unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++){
        one(rows[i],0);one(rows[i],1);
    }
    done(0);
}
'''
def little(a,b,c):
    out=bytearray()
    for block,offsets in ((a,[(28,2),(30,2)]),(b,[(i,4)for i in range(12,32,4)]),(c,[(i+v,4) for i in range(0,len(c),40) for v in (0,4,8,12,28)])):
        local=bytearray(block)
        for at,n in offsets:local[at:at+n]=block[at:at+n][::-1]
        out.extend(local)
    return out
def main():
    dest=O/'native-v16.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text();body=(O/'candidate-v11.c').read_text()
    assert source.count(body.rstrip())==1 and json.loads((O/'qualification-v31.json').read_bytes())['passed']
    buf=bytearray();rows=[]
    for x in cases():
        m=fixture(x);out=model(x)
        rows.append((len(buf),40*x[0],x[-1]&1))
        buf+=little(data(m,A,160),data(m,S,32),data(m,T,40*x[0]))
        buf+=little(*(v[4:-4]for v in out[:3]))
    tables='static const unsigned rows[][3]={\n'+''.join('{%d,%d,%d},\n'%r for r in rows)+'};\n'
    tables+='static const u8 stream[]={\n'+''.join(','.join(str(j)for j in buf[i:i+64])+',\n'for i in range(0,len(buf),64))+'};\n'
    caller=(B/'conker/src/game/generated_174BF0.c').read_text().split('void func_15147740(',1)[1].split('\n}',1)[0]
    code='void func_15147740('+caller+'\n}\n'
    driver=H+body[:body.index('/* Clip the oldest')]+tables+D.replace('static Owner base;',code+'static Owner base;')
    (N/'driver.c').write_text(driver)
    controls={'positive':None,'scale':('linked + 0x14C','linked + 0x148'),'width':('parameters[1] + distance','parameters[2] + distance'),
        'height':('state->parameters[3] * inverse','state->parameters[2] * inverse'),
        'clip':('previous->z = z - dz','previous->z = z + dz'),
        'length':('1.0f - fraction','1.0f + fraction'),'fade':('current->level = fade;','current->level = 0; (void)fade;'),
        'retire':('0x1C) * 6','0x1C) * 7'),'invalid':('value : 255','value : 254'),
        'count':('0x2C))--;','0x2C)) -= 2;')}

    from concurrent.futures import ThreadPoolExecutor
    def run(pair):
        name,change=pair;results=[]
        f=N/(name+'.c')
        if change:assert body.count(change[0])==1
        f.write_text(H+(body.replace(*change)if change else body))
        for opt in ('-O0','-O2','-O3'):
            flags=native_command(opt)+['-fstrict-aliasing','-Werror=lto-type-mismatch','-fno-builtin']+(['-flto']if opt!='-O0'else[])
            exe=N/(name+opt+'.exe')
            q=subprocess.run(flags+[str(f),str(N/'driver.c'),'-o',str(exe)],cwd=R,capture_output=True,text=True)
            exe.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert not q.returncode and not(q.stdout or q.stderr),(name,opt,q.stderr[:950])
            q=subprocess.run([str(exe)],capture_output=True,timeout=10)
            assert q.returncode==(42 if change else 0),(name,opt,q.returncode)
            results.append([name,opt,q.returncode])
        return results
    with ThreadPoolExecutor(max_workers=3) as pool:results=[row for group in pool.map(run,controls.items()) for row in group]
    report=dict(passed=True,vectors=len(rows),positive_entries=len(rows)*6,actual_C_callers=1,through_caller=len(rows)*3,effective_C_controls=len(results)-3,strict_aliasing=True,UBSan_trap=True,SDK32=True,profiles=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
