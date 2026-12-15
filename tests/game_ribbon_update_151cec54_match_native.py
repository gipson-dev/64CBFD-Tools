"""Replay the production source directly and via the typed dispatcher on SDK32."""
from tools.tests.game_ribbon_update_151cec54_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v16'
H='#include <ultra64.h>\n#include "structs.h"\n'
D=r'''
#define OFF(s,f) __builtin_offsetof(s,f)
typedef struct {
    u8 head[16];PositionVector151D0F60 pos;s16 timer;u16 flags;
    u8 control[116];RibbonPoint151CEC54 *samples;LinkedEffectPayload151CEAAC *state;u8 tail[4];
} Owner;
typedef struct {u8 *alive;u8 private04[16];f32 pos[3];u8 rest[32];} Link;
typedef struct {u8 head[64];ThreeWord1FA770 pos;u8 tail[4];} Attachment;
typedef char Layout[sizeof(RibbonPoint151CEC54)==40 && OFF(RibbonPoint151CEC54,offset)==24 &&
    OFF(RibbonPoint151CEC54,normal)==32 && sizeof(Owner)==160 && OFF(Owner,samples)==148 &&
    sizeof(Link)==64 && sizeof(Attachment)==80 && sizeof(LinkedEffectPayload151CEAAC)==40?1:-1];
f32 sqrtf(f32 x){f32 v;__asm__("fsqrt":"=t"(v):"0"(x));return v;}
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static void equal(const void *vp,const u8 *p,unsigned size){
    const u8 *q=vp;for(unsigned i=0;i<size;i++)check(q[i]==p[i]);
}
static void copy(void *vp,const u8 *p,unsigned size){
    u8 *q=vp;for(unsigned i=0;i<size;i++)q[i]=p[i];
}
s32 func_151CEC54(u8 *);
s32 D_800BE9E4;
s32 (*D_8008A200[15])(u8 *);
s32 (*D_8008A23C[18])(u8 *)={[15]=func_151CEC54};
s32 (*D_8008A284[8])(u8 *);
static unsigned retired;
static Owner base;
void func_1516972C(u8 *a){check(a==(u8 *)&base);retired++;}
static RibbonPoint151CEC54 samples[25];
static Link link;
static Attachment attachment;
static LinkedEffectPayload151CEAAC cfg;
static void one(const unsigned *r,unsigned via){
    u8 *a=(u8 *)&base;
    unsigned n=r[1],i=r[3],j=r[4];
    const u8 *in=stream+r[0],*want=in+344+n;
    copy(&base,in,160);copy(samples,in+160,n);copy(&cfg,in+160+n,40);
    copy(&link,in+200+n,64);copy(&attachment,in+264+n,80);
    D_800BE9E4=(s32)r[2];base.samples=samples;base.state=&cfg;retired=0;
    link.alive=i?(u8 *)&link+4:0;
    cfg.owner=i==6?0:(u8 *)&link;cfg.attachment=(i==6||j)?(u8 *)&attachment:0;
    if(via){func_15147740(a);check(retired==(i<2));}
    else check(func_151CEC54(a)==(i>=2));
    check(base.samples==samples && base.state==&cfg && cfg.owner==(i==6?0:(u8 *)&link));
    check(cfg.attachment==((i==6||j)?(u8 *)&attachment:0) && link.alive==(i?(u8 *)&link+4:0));
    equal(&base,want,148);equal(a+156,want+156,4);equal(samples,want+160,n);
    equal((u8 *)&cfg+4,want+164+n,4);equal((u8 *)&cfg+12,want+172+n,28);
    equal((u8 *)&link+4,want+204+n,60);equal(&attachment,want+264+n,80);
}
__attribute__((force_align_arg_pointer)) void _start(void){
    for(unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++){
        one(rows[i],0);one(rows[i],1);
    }
    done(0);
}
'''
def little(a,b,c,d,e):
    out=bytearray()
    for block,offsets in ((a,[(16,4),(20,4),(24,4),(28,2),(30,2)]),(b,[(i,4)for i in range(0,len(b),4)]),(c,[(i,4)for i in (12,16,20,24,32,36)]),(d,[(i,4)for i in (20,24,28)]),(e,[(i,4)for i in (64,68,72)])):
        local=bytearray(block)
        for at,n in offsets:local[at:at+n]=block[at:at+n][::-1]
        out.extend(local)
    return out
def main():
    dest=O/'native-v16.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text();body=(O/'candidate-v11.c').read_text()
    assert source.count(body.rstrip())==1 and json.loads((O/'qualification-v31.json').read_bytes())['passed']
    def typedef(name):
        k=source.index('} '+name+';')+len('} '+name+';')
        return source[source.rindex('typedef struct {',0,k):k]+'\n'
    types=''.join(typedef(v)for v in ('PositionVector151D0F60','LinkedEffectPayload151CEAAC','TrailXZ151D15D0','ThreeWord1FA770'))
    decls='extern s32 D_800BE9E4;\nextern f32 sqrtf(f32);\ns32 func_151CEC10(f32 *,u8 *,u8 *);\nf32 func_15143E64(f32 *);\n'
    helper='s32 func_151CEC10(f32 *arg0,'+source.split('s32 func_151CEC10(f32 *arg0,',1)[1].split('\n}',1)[0]+'\n}\n'
    helper+='f32 func_15143E64(f32 *arg0) {'+(B/'conker/src/game_16EE20.c').read_text().split('f32 func_15143E64(f32 *arg0) {',1)[1].split('\n}',1)[0]+'\n}\n'
    buf=bytearray();rows=[]
    for x in cases():
        m=fixture(x);out=model(x)
        rows.append((len(buf),40*x[0],int.from_bytes(data(m,CLOCK,4),'big'),x[3],x[4]))
        buf+=little(*(data(m,p,n) for p,n in blocks(x)))
        buf+=little(*(v[4:-4]for v in out))
    tables='static const unsigned rows[][5]={\n'+''.join('{%d,%d,%d,%d,%d},\n'%r for r in rows)+'};\n'
    tables+='static const u8 stream[]={\n'+''.join(','.join(str(j)for j in buf[i:i+64])+',\n'for i in range(0,len(buf),64))+'};\n'
    caller=(B/'conker/src/game/generated_174BF0.c').read_text().split('void func_15147740(',1)[1].split('\n}',1)[0]
    code='void func_15147740('+caller+'\n}\n'
    driver=H+types+typedef('RibbonPoint151CEC54')+tables+D.replace('static RibbonPoint151CEC54 samples',code+helper+'static RibbonPoint151CEC54 samples')
    (N/'driver.c').write_text(driver)
    controls={'positive':None,'threshold':('length > 0.0001f','length > 0.001f'),
        'offset':('normal.x * 51.0f','normal.x * 50.0f'),'direction':('nx = -(dz * inverse)','nx = dz * inverse'),
        'identity':('state->identity != owner[0x3B]','state->identity == owner[0x3B]'),
        'flag':('state->flags |= 1','state->flags |= 2'),'tangent':('normal.x = -(forward.z','normal.x = (forward.z'),
        'stationary':('current->inverseXZ = 1.0f;','current->inverseXZ = 0.0f;'),
        'clock':('if (D_800BE9E4 > 0)', 'if (D_800BE9E4 > 1)'),
        'count':('(*(s8 *)(base + 0x2C))--;','(*(s8 *)(base + 0x2C))++;')}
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
    report=dict(passed=True,vectors=len(rows),positive_entries=len(rows)*6,actual_C_callers=1,actual_C_helpers=2,through_caller=len(rows)*3,effective_C_controls=len(results)-3,strict_aliasing=True,UBSan_trap=True,SDK32=True,profiles=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
