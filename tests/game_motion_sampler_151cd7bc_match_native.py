"""Replay the production source directly and via the typed dispatcher on SDK32."""
from tools.tests.game_motion_sampler_151cd7bc_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v17'
H='#include <ultra64.h>\n#include "structs.h"\n'
D=r'''
#define OFF(s,f) __builtin_offsetof(s,f)
typedef MotionOwner151CD7BC Owner;
typedef char Layout[sizeof(MotionSample151CD7BC)==28 && OFF(MotionSample151CD7BC,alpha)==20 &&
    OFF(MotionSample151CD7BC,cycle)==24 && sizeof(Owner)==156 && OFF(Owner,samples)==148 &&
    OFF(Owner,state)==152 && OFF(Owner,end)==46 && sizeof(MotionState151CD7BC)==80 &&
    OFF(MotionState151CD7BC,pending)==64 && OFF(MotionState151CD7BC,cycle)==60?1:-1];
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static void equal(const void *vp,const u8 *p,unsigned size){
    const u8 *q=vp;for(unsigned i=0;i<size;i++)check(q[i]==p[i]);
}
static void copy(void *vp,const u8 *p,unsigned size){
    u8 *q=vp;for(unsigned i=0;i<size;i++)q[i]=p[i];
}
s32 func_151CD7BC(u8 *);
s32 D_800BE9E4;
s32 (*D_8008A200[15])(u8 *);
s32 (*D_8008A23C[18])(u8 *)={[9]=func_151CD7BC};
s32 (*D_8008A284[8])(u8 *);
static unsigned retired;
static Owner base;
void func_1516972C(u8 *a){check(a==(u8 *)&base);retired++;}
static MotionSample151CD7BC samples[9];
static MotionState151CD7BC cfg;
static void one(const unsigned *r,unsigned via){
    u8 *a=(u8 *)&base;
    unsigned n=r[1];
    const u8 *in=stream+r[0],*want=in+244+n;
    copy(&base,in,156);copy(samples,in+156,n);copy(&cfg,in+156+n,80);
    copy(&D_800885B0,in+236+n,8);copy(&D_800BE9A4,(const u8 *)&r[2],4);
    D_800BE9E4=1;base.samples=samples;base.state=&cfg;retired=0;
    if(via){func_15147740(a);check(retired==0);}
    else check(func_151CD7BC(a)==1);
    check(base.samples==samples && base.state==&cfg);
    equal(&base,want,148);equal(samples,want+156,n);
    equal(&cfg,want+156+n,80);equal(&D_800885B0,want+236+n,8);
}
__attribute__((force_align_arg_pointer)) void _start(void){
    for(unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++){
        one(rows[i],0);one(rows[i],1);
    }
    done(0);
}
'''
def little(a,b,c,d):
    out=bytearray()
    for block,offsets in ((a,[(16,4),(20,4),(24,4),(28,2),(30,2)]),
        (b,[(i+k,2 if k==20 else 4)for i in range(0,len(b),28) for k in range(0,28,4)]),
        (c,[(i,4)for i in range(0,76,4)]),(d,[(0,8)])):
        local=bytearray(block)
        for at,n in offsets:local[at:at+n]=block[at:at+n][::-1]
        out.extend(local)
    return out
def main():
    dest=O/'native-v16.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text();body=(O/'candidate-v11.c').read_text()
    assert source.count(body.rstrip())==1 and json.loads((O/'qualification-v31.json').read_bytes())['passed']
    types=''
    decls='extern f32 D_800BE9A4;\nf32 func_150ADA68(void);\nf32 sinf(f32);\n'
    def provider(file,sig):
        src=(B/'conker/src'/file).read_text()
        return sig+src.split(sig,1)[1].split('\n}',1)[0]+'\n}\n'
    helper='f32 D_800BE9A4, D_8002C920;\nu64 D_800885B0;\n'
    val=lambda a:floating(const[a]).hex()+'f'
    for a in [0x800a56a4,0x8009f740,*range(0x80085eb0,0x80085ec0,4)]:
        helper+='f32 D_%08X=%s;\n'%(a,val(a))
    helper+='f32 D_80098D90[5]={'+','.join(val(a)for a in range(0x80098d90,0x80098da4,4))+'};\n'
    helper+=provider('game_16EE20.c','f32 func_15144B68(f32 arg0) {')
    helper+=provider('game_DAE50.c','f32 func_150ADA68(void) {')
    helper+='#pragma GCC diagnostic push\n#pragma GCC diagnostic ignored "-Wstrict-aliasing"\n'
    helper+=provider('libultra/gu/sinf.c','f32 sinf(f32 angle) {')
    helper+='#pragma GCC diagnostic pop\n'
    buf=bytearray();rows=[]
    for x in cases():
        m=fixture(x);out=model(x)
        rows.append((len(buf),28*x[0],int.from_bytes(data(m,DT,4),'big'),x[3],x[4]))
        buf+=little(*(data(m,p,n) for p,n in blocks(x)))
        buf+=little(*(v[4:-4]for v in out))
    tables='static const unsigned rows[][5]={\n'+''.join('{%d,%d,%d,%d,%d},\n'%r for r in rows)+'};\n'
    tables+='static const u8 stream[]={\n'+''.join(','.join(str(j)for j in buf[i:i+64])+',\n'for i in range(0,len(buf),64))+'};\n'
    caller=(B/'conker/src/game/generated_174BF0.c').read_text().split('void func_15147740(',1)[1].split('\n}',1)[0]
    code='void func_15147740('+caller+'\n}\n'
    driver=H+body.split('/* Selector 9')[0]+tables+D.replace('static MotionSample151CD7BC samples',code+helper+'static MotionSample151CD7BC samples')
    (N/'driver.c').write_text(driver)
    controls={'positive':None,'threshold':('if (pending > 1.0f)','if (pending > 1.1f)'),
        'delta':('state->cycle - state->previous','state->previous - state->cycle'),
        'fraction':('1.0f / pending','2.0f / pending'),
        'wrap':('state->cycle -= 16384.0f','state->cycle -= 16383.0f'),
        'width':('state->baseWidth - state->width','state->baseWidth + state->width'),
        'alpha':('sample->alpha = 255','sample->alpha = 254'),
        'gravity':('-0.1275000125f','-0.125f'),
        'advance':('owner->first++;','owner->first = 0;'),
        'count':('owner->count--;','owner->count++;')}
    from concurrent.futures import ThreadPoolExecutor
    def run(pair):
        name,change=pair;results=[]
        f=N/(name+'.c')
        if change:assert body.count(change[0])==1
        f.write_text(H+types+decls+(body.replace(*change)if change else body))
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
    report=dict(passed=True,vectors=len(rows),positive_entries=len(rows)*6,actual_C_callers=1,actual_C_helpers=3,through_caller=len(rows)*3,effective_C_controls=len(results)-3,strict_aliasing=True,UBSan_trap=True,SDK32=True,profiles=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
