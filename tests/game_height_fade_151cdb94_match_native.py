"""Replay the production source directly and via the typed dispatcher on SDK32."""
from tools.tests.game_height_fade_151cdb94_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v16'
H='#include <ultra64.h>\n#include "structs.h"\n'
D=r'''
#define OFF(s,f) __builtin_offsetof(s,f)
typedef struct {
    u8 head[28];s16 timer;u16 flags;
    u8 control[116];HeightSample151CDB94 *samples;u8 tail[8];
} Owner;
typedef char Layout[sizeof(HeightSample151CDB94)==28 && OFF(HeightSample151CDB94,level)==20 &&
    OFF(HeightSample151CDB94,height)==4 && sizeof(Owner)==160 && OFF(Owner,samples)==148?1:-1];
f32 fabsf(f32 x){return __builtin_fabsf(x);}
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static void equal(const void *vp,const u8 *p,unsigned size){
    const u8 *q=vp;for(unsigned i=0;i<size;i++)check(q[i]==p[i]);
}
static void copy(void *vp,const u8 *p,unsigned size){
    u8 *q=vp;for(unsigned i=0;i<size;i++)q[i]=p[i];
}
s32 func_151CDB94(u8 *);
s32 D_800BE9E4;
s32 (*D_8008A200[15])(u8 *);
s32 (*D_8008A23C[18])(u8 *);
s32 (*D_8008A284[8])(u8 *)={[7]=func_151CDB94};
void func_1516972C(u8 *a){done(43);}
static Owner base;
static HeightSample151CDB94 samples[25];
static void one(const unsigned *r,unsigned via){
    u8 *a=(u8 *)&base;
    unsigned n=r[1];
    const u8 *in=stream+r[0],*want=in+160+n;
    copy(&base,in,160);copy(samples,in+160,n);
    base.samples=samples;
    if(via){
        u8 first=a[47],second=a[48],action=a[36];u16 flags=base.flags;
        a[47]=a[48]=0;a[36]=7;base.flags|=16;
        func_15147740(a);
        check(base.flags==(flags|16) && a[47]==0 && a[48]==0 && a[36]==7);
        a[47]=first;a[48]=second;a[36]=action;base.flags=flags;
    }else check(func_151CDB94(a)==1);
    check(base.samples==samples);
    equal(&base,want,148);equal(a+152,want+152,8);equal(samples,want+160,n);
}
__attribute__((force_align_arg_pointer)) void _start(void){
    for(unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++){
        one(rows[i],0);one(rows[i],1);
    }
    done(0);
}
'''
def little(a,b):
    out=bytearray()
    for block,offsets in ((a,[(28,2),(30,2)]),(b,[(i+v,w) for i in range(0,len(b),28)for v,w in ((4,4),(20,2))])):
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
        rows.append((len(buf),28*x[0],x[-1]&1))
        buf+=little(data(m,A,160),data(m,T,28*x[0]))
        buf+=little(*(v[4:-4]for v in out[:2]))
    tables='static const unsigned rows[][3]={\n'+''.join('{%d,%d,%d},\n'%r for r in rows)+'};\n'
    tables+='static const u8 stream[]={\n'+''.join(','.join(str(j)for j in buf[i:i+64])+',\n'for i in range(0,len(buf),64))+'};\n'
    caller=(B/'conker/src/game/generated_174BF0.c').read_text().split('void func_15147740(',1)[1].split('\n}',1)[0]
    code='void func_15147740('+caller+'\n}\n'
    driver=H+body[body.index('typedef struct {'):body.index('/* Fade the ends')]+tables+D.replace('static Owner base;',code+'static Owner base;')
    (N/'driver.c').write_text(driver)
    controls={'positive':None,'threshold':('0.1970000118f','0.15f'),'scale':('5.076141834f','5.0f'),
        'end':('inverse * 10.0f','inverse * 9.0f'),'full':('sample->level = 255;','sample->level = 254;'),
        'offset':('offset = sample->height - first->height','offset = first->height - sample->height'),
        'invalid':('value : 255','value : 254'),'span':('span == 0.0f','span < 0.2f'),
        'last':('span * 0.1f','span * 0.15f')}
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
