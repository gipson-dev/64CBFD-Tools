"""Replay the candidate source directly and via the typed dispatcher on SDK32."""
from tools.tests.game_motion_trail_151cde20_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v17'
H='#include <ultra64.h>\n#include "structs.h"\n'
DRIVER=r'''
#define OFF(s,f) __builtin_offsetof(s,f)
typedef struct {
    u8 pad[30]; u16 flags; u8 pad20[8]; s32 extra;
    u8 pad2C[104]; MotionSample151CD7BC *samples; MotionState151CD7BC *state;
} Owner;
typedef char Layout[sizeof(MotionSample151CD7BC)==28 && OFF(MotionSample151CD7BC,alpha)==20 &&
    OFF(MotionSample151CD7BC,cycle)==24 && OFF(MotionSample151CD7BC,width)==16 &&
    sizeof(Owner)==156 && OFF(Owner,samples)==148 && OFF(Owner,state)==152 &&
    sizeof(MotionState151CD7BC)==80 && OFF(MotionState151CD7BC,variant)==76 && sizeof(Gfx)==8 && sizeof(Vtx)==16?1:-1];
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static void equal(const void *vp,const u8 *p,unsigned size){
    const u8 *q=vp;for(unsigned i=0;i<size;i++)check(q[i]==p[i]);
}
static void copy(void *vp,const u8 *p,unsigned size){
    u8 *q=vp;for(unsigned i=0;i<size;i++)q[i]=p[i];
}
u8 *func_151CDE20(u8 *,u8 *,s16);
u8 *(*D_8008A2A4[19])(u8 *,u8 *,s16)={[9]=func_151CDE20};
u32 D_800D2C9C,D_800A4AC8[8];
static Owner base;
static MotionSample151CD7BC samples[9];
static MotionState151CD7BC cfg;
static unsigned fail,countCopies;
GameTextureSource D_80090B60[16];
s32 D_800AAEE0[4]={9,0,15,3};
f32 D_800DD1D8[4]={0.125f,-1.0f,0.0f,0.688f},D_800DD1E8[4]={0.512f,0.0f,1.0f,-0.751f};
/* GCC can emit its own block copies at higher optimization levels.
 * Keep the explicit seam call observable without intercepting other copies. */
#undef memcpy
void *memcpy(void *dest,const void *src,u32 n){
    volatile u8 *p=dest;const u8 *q=src;
    for(u32 i=0;i<n;i++)p[i]=q[i];
    return dest;
}
void *trail_copy(void *dest,const void *src,u32 n){
    check(n==32 && (u8 *)dest==(const u8 *)src+n);
    copy(dest,src,n);countCopies++;
    return dest;
}
static Gfx display[32];
static Vtx vertices[28];
static Gfx *out;
static unsigned step,shape;
static s16 camera;
static u8 *flag;
void func_1516972C(u8 *a){done(42);}
static Gfx *emit(Gfx *dl,unsigned expected,u8 *sync){
    check(dl==out && step++==expected);
    if(sync){
        if(expected==1)flag=sync;
        check(sync==flag && *sync==(expected==4?3:expected));
        ++*sync;
    }
    dl->words.w0=expected;dl->words.w1=0x12345678;
    return ++out;
}
u8 *func_151462C8(u8 *dl,void *pos,u8 a,u8 *b,u8 c,s16 view,void *aux,u8 d,s32 extra){
    check((Gfx *)dl==display && pos==(u8 *)&base+52 && !a && !b && !c && view==camera);
    check(aux==(u8 *)&base+84 && d==2 && extra==((base.flags&32)?base.extra:0));
    return (u8 *)++out;
}
void func_151D5D60(void *a,s16 view,s32 size,Vtx **dst,u8 *z){
    check(step++==0 && a==(u8 *)&base+132 && view==camera && size==((u8 *)&base)[37]*32+160 && !z);
    *dst=fail?NULL:vertices;
}
Gfx *func_15142E24(Gfx *dl,GameTextureSource *tex,s32 a,s32 b,s32 c,s32 d,s32 index,u8 type,u8 *ptr,u8 *sync,s32 flags){
    check(tex==&D_80090B60[D_800AAEE0[cfg.variant]] && !a && !b && !c && !d && index==D_800AAEE0[cfg.variant] && !type && !ptr && flags==3);
    return emit(dl,1,sync);
}
Gfx *func_15142B7C(Gfx *dl,u32 p,u32 q){
    check(p==0x200005 && q==0x1f0600);return emit(dl,3,0);
}
Gfx *func_1513F4E4(Gfx *dl,u8 k,u8 *sync){
    check(k==78);
    if(shape&2){D_800D2C9C=0x41;D_800A4AC8[6]=0x08340088;D_800A4AC8[7]=0xa0000200;}
    return emit(dl,2,sync);
}
Gfx *func_15142FBC(Gfx *dl,u32 p,u32 q,u8 *sync){
    check(p==(D_800D2C9C|0x82ca0) && q==(D_800A4AC8[6]|D_800A4AC8[7]));
    return emit(dl,4,sync);
}
CALLER
static void one(const unsigned *r,unsigned via){
    u8 *a=(u8 *)&base;
    unsigned cap=r[1],j=r[4],n=28*cap,sz=32*cap+160;
    const u8 *in=stream+r[0],*want=in+156+n+sz;
    copy(a,in,156);copy(samples,in+156,n);copy(vertices,in+156+n,sz);
    shape=r[3];camera=(s16)r[2];cfg.variant=r[5];fail=j==1;countCopies=0;
    base.samples=samples;base.state=&cfg;step=0;out=display;
    D_800D2C9C=0x00801012;D_800A4AC8[6]=0x12000100;D_800A4AC8[7]=0x40002201;
    for(unsigned k=0;k<32;k++){display[k].words.w0=0xabcdef;display[k].words.w1=0xfacade;}
    unsigned segments=((s8)a[44]>=2 && j!=1)?(unsigned)a[44]-1+!!(base.flags&2):0;
    u8 *end=via?func_15147C4C((u8 *)display,a,camera):func_151CDE20(a,(u8 *)display,camera);
    check(countCopies==r[6] && step==(segments?5u:((s8)a[44]>=2?1u:0u)) && out==display+via+(segments?4:0));
    check(end==(u8 *)(out+3*segments));
    for(unsigned k=0;k<segments;k++){
        check(out[3*k].words.w0==0x01004008 && out[3*k].words.w1==(u32)(vertices+r[7+k]));
        check(out[3*k+1].words.w0==0x05000204 && out[3*k+1].words.w1==0);
        check(out[3*k+2].words.w0==0x05020604 && out[3*k+2].words.w1==0);
    }
    for(Gfx *p=(Gfx *)end;p<display+32;p++)check(p->words.w0==0xabcdef && p->words.w1==0xfacade);
    check(base.samples==samples && base.state==&cfg);
    equal(a,in,148);equal(samples,in+156,n);equal(vertices,want,sz);
}
__attribute__((force_align_arg_pointer)) void _start(void){
    for(unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++){
        one(rows[i],0);one(rows[i],1);
    }
    done(0);
}
'''
def swap(b,offsets):
    out=bytearray(b)
    for at,n in offsets:out[at:at+n]=b[at:at+n][::-1]
    return out
def main():
    dest=O/'native-v16.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text()
    at=source.rindex('typedef struct {')
    body=source[source.index('extern s32 D_800AAEE0[];',at):]
    assert json.loads((O/'qualification-v31.json').read_bytes())['passed']
    types=''
    for end in ('MotionPoint151CD7BC','MotionState151CD7BC','PositionVector151D0F60','MotionSample151CD7BC','GameTextureSource'):
        k=source.index('} '+end+';')
        types+=source[source.rindex('typedef struct {',0,k):k+len(end)+3]+'\n'
    decls=source[source.rindex('extern u32 D_800D2C9C'):source.rindex('/* Draw adjacent cross-sections')]
    decls+=source[source.index('extern GameTextureSource D_80091430;',at):source.index('/* The updater writes',at)]
    decls+='void *memcpy(void *,const void *,u32);\n'
    buf=bytearray();rows=[]
    for x in cases():
        m=fixture(x);state,events,end=model(x);sz=32*x[0]+160
        copies=sum(t==COPY for t,_ in events)
        count=(x[1]+int(bool(x[3]&4))) if x[1]>=2 and x[4]!=1 else 0
        stream=state[4][4:-4]
        addresses=[(int.from_bytes(stream[k+4:k+8],'big')-V)//16 for k in range(32,end-D,24)]
        assert len(addresses)==max(0,count-1)
        rows.append((len(buf),x[0],view(x[3]),x[3],x[4],m[S+76],copies,*addresses))
        buf+=swap(data(m,A,156),[(16,4),(20,4),(24,4),(30,2),(40,4)])
        buf+=swap(data(m,T,28*x[0]),[(k,2 if k%28==20 else 4)for k in range(0,28*x[0],4)])
        buf+=data(m,V,sz)
        buf+=swap(state[3][4:-4],[(k+j,2)for k in range(0,32*(count+copies),16)for j in (0,2,4,6,8,10)])
    tables='static const unsigned rows[][15]={\n'+''.join('{'+','.join(map(str,r))+'},\n'for r in rows)+'};\n'
    tables+='static const u8 stream[]={\n'+''.join(','.join(str(j)for j in buf[i:i+64])+',\n'for i in range(0,len(buf),64))+'};\n'
    caller=(B/'conker/src/game/generated_174BF0.c').read_text().split('u8 *func_15147C4C(',1)[1].split('\n}',1)[0]
    driver=H+types+tables+DRIVER.replace('CALLER','u8 *func_15147C4C('+caller+'\n}\n')
    (N/'driver.c').write_text(driver)
    controls={'positive':None,'threshold':('0x2C) >= 2','0x2C) >= 3'),
        'allocation':('* 32 + 160','* 32 + 144'),'texture':('0x4E, &sync','0x4C, &sync'),
        'global':('0x2CA0','0x2CA1'),'width':('current.x + dx','current.x - dx'),
        'shift':('previous.z - dz','previous.z + dz'),
        'ptr':('v - 4, 4, 0','v - 3, 4, 0'),
        'winding':('1, 3, 2, 0','1, 2, 3, 0'),
        'wrap':('right->cycle < left->cycle','right->cycle > left->cycle'), 'endpoint':('0x1E) & 2','0x1E) & 4')}
    from concurrent.futures import ThreadPoolExecutor
    def run(pair):
        name,change=pair;results=[]
        f=N/(name+'.c')
        if change:assert body.count(change[0])==1
        f.write_text(H+types+'#define memcpy trail_copy\n'+decls+(body.replace(*change)if change else body))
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
    report=dict(passed=True,vectors=len(rows),positive_entries=len(rows)*6,actual_C_callers=1,actual_C_helpers=0,modeled_helpers=6,through_caller=len(rows)*3,effective_C_controls=len(results)-3,strict_aliasing=True,UBSan_trap=True,SDK32=True,profiles=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
