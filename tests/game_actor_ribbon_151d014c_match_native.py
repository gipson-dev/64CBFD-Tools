"""Replay the candidate source directly and via the typed dispatcher on SDK32."""
from tools.tests.game_actor_ribbon_151d014c_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v16'
H='#include <ultra64.h>\n#include "structs.h"\n'
DRIVER=r'''
#define OFF(s,f) __builtin_offsetof(s,f)
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static void equal(const void *vp,const u8 *p,unsigned size){
    const u8 *q=vp;for(unsigned i=0;i<size;i++)check(q[i]==p[i]);
}
static void copy(void *vp,const u8 *p,unsigned size){
    u8 *q=vp;for(unsigned i=0;i<size;i++)q[i]=p[i];
}
typedef struct {struct260 rec;u32 padding; RibbonState151D014C state;} Record;
typedef struct {s32 active; u8 pad[55]; u8 tag; u8 padding[408]; u8 *matrix;} Actor;
typedef char Check[OFF(Record,state)==40 && OFF(Actor,tag)==59 && OFF(Actor,matrix)==468 &&
    OFF(RibbonState151D014C,width)==8 && OFF(RibbonState151D014C,alpha)==12 &&
    OFF(RibbonState151D014C,side)==13 && sizeof(Gfx)==8 && sizeof(Vtx)==16?1:-1];
s32 func_151D014C(s32,struct260 *,s16);
s32 (*D_8008A670[5])(s32,struct260 *,s16)={[4]=func_151D014C};
u32 D_800D2C9C,D_800A4AC8[8];
f32 D_800AAF5C[2][3], D_800AAF74[3];
u8 D_800AAF80[2]={1,4};
GameTextureSource D_80091154;
static Record base;
static Actor actor;
static u8 matrices[2048];
static Gfx display[25];
static Vtx vertices[28];
static unsigned shape,step,fail,phaseStep;
static f32 xyz[9];static s16 camera;
static Gfx *out;
static u8 *flag;
static f32 asFloat(u32 v){union{u32 n;f32 f;}t;t.n=v;return t.f;}
f32 sqrtf(f32 x){f32 y;__asm__("sqrtss %1,%0":"=x"(y):"x"(x));return y;}
f32 sinf(f32 x){
    unsigned j=(phaseStep+1)/2;
    check(phaseStep++<12 && x==asFloat(phases[j][0]));
    return asFloat(phases[j][1]);
}
f32 func_15143E64(f32 *p){
    check(step++==9);
    for(int i=0;i<3;i++)check(p[i]==xyz[3+i]-xyz[i]);
    return sqrtf(p[0]*p[0]+p[1]*p[1]+p[2]*p[2]);
}
void func_151D5D60(void *a,s16 view,s32 size,Vtx **dst,u8 *z){
    check(step++==0 && a==&base.rec.unk14 && view==camera && size==448 && !z);
    if(shape&2){actor.matrix+=512;base.state.side^=1;}
    *dst=fail==4?NULL:vertices;
}
void func_15143134(f32 *src,f32 *dst,u8 *mat){
    unsigned i=step++,side=base.state.side;
    check((i==1 || i==2) && src==(i==1?D_800AAF5C[side]:D_800AAF74));
    check(mat==actor.matrix+(i==1?128:D_800AAF80[side]*64));
    for(unsigned j=0;j<3;j++)dst[j]=xyz[3*(i-1)+j];
}
f32 *func_15144B34(s32 n){check(n==camera && step++==3);return xyz+6;}
static Gfx *emit(Gfx *dl,u32 expected,u8 *p){
    check(dl==out && step++==expected);
    if(p){
        if(expected==5)flag=p;
        check(flag==p && *p==expected-4);
        ++*p;
    }
    dl->words.w0=expected;dl->words.w1=0x12345678;
    return ++out;
}
Gfx *func_15142E24(Gfx *dl,GameTextureSource *tex,s32 a,s32 b,s32 c,s32 d,s32 index,u8 type,u8 *ptr,u8 *sync,s32 flags){
    check(tex==&D_80091154 && !a && !b && !c && !d && index==127 && !type && !ptr && flags==3);
    return emit(dl,5,sync);
}
Gfx *func_15142B7C(Gfx *dl,u32 p,u32 q){
    check(p==0x200005 && q==0x60600);return emit(dl,4,0);
}
Gfx *func_1513F4E4(Gfx *dl,u8 k,u8 *sync){
    check(k==59);
    if(shape&2)base.state.alpha^=255;
    return emit(dl,6,sync);
}
Gfx *func_15142C10(Gfx *dl,s32 r,s32 g,s32 b,s32 a,u8 *sync){
    check(r==255 && g==255 && b==255 && a==base.state.alpha);
    if(shape&2){D_800D2C9C=0x41;D_800A4AC8[6]=0x08340088;D_800A4AC8[7]=0xa0000200;}
    return emit(dl,7,sync);
}
Gfx *func_15142FBC(Gfx *dl,u32 p,u32 q,u8 *sync){
    check(p==(D_800D2C9C|0x82ca0) && q==(D_800A4AC8[6]|D_800A4AC8[7]));
    return emit(dl,8,sync);
}
CALLER
static void one(const unsigned *r,unsigned via){
    const u8 *in=stream+r[0];
    copy(vertices,in,448);
    camera=(s16)r[1];shape=r[2];fail=r[3];step=0;phaseStep=0;
    base.rec.unkE=321;base.rec.unk12=4;
    actor.active=fail==1?0:1;actor.tag=fail==2?0xb6:0xb5;
    actor.matrix=fail==3?NULL:matrices;
    base.state.actor=(u8 *)&actor;base.state.identity=0xb5;base.state.width=asFloat(r[4]);
    base.state.side=shape&1;base.state.alpha=r[5];
    for(int k=0;k<9;k++)xyz[k]=asFloat(r[k+6]);
    D_800D2C9C=0x00801012;D_800A4AC8[6]=0x12000100;D_800A4AC8[7]=0x40002201;
    out=display;
    for(unsigned k=0;k<25;k++){display[k].words.w0=0xabcdef;display[k].words.w1=0xfacade;}
    s32 end=via?func_15149490((s32)display,&base.rec,camera):func_151D014C((s32)display,&base.rec,camera);
    check(step==(fail?(fail==4):10) && phaseStep==(fail?0:12));
    check(base.rec.unkE==((fail==1 || fail==2)?-1:321));
    check(end==(s32)(display+(fail?0:23)) && out==display+(fail?0:5));
    if(!fail)for(unsigned k=0;k<6;k++){
        check(out[3*k].words.w0==0x01004008 && out[3*k].words.w1==(u32)(vertices+4*k));
        check(out[3*k+1].words.w0==0x05000204 && out[3*k+1].words.w1==0);
        check(out[3*k+2].words.w0==0x05000406 && out[3*k+2].words.w1==0);
    }
    for(Gfx *p=(Gfx *)end;p<display+25;p++)check(p->words.w0==0xabcdef && p->words.w1==0xfacade);
    equal(vertices,in+448,448);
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
    body=source[source.rindex('extern f32 D_800AAF5C'):]
    types=''
    for end in ('PositionVector151D0F60','GameTextureSource'):
        k=source.index('} '+end+';')
        types+=source[source.rindex('typedef struct {',0,k):k+len(end)+3]+'\n'
    import re
    decls='\n'.join(x for x in source.splitlines() if x.endswith(';') and re.match(r'^(extern|f32 |void |Gfx ).*(D_800D2C9C|func_151D5D60|func_15143134|func_15144B34|func_15142B7C|func_15142E24|func_1513F4E4|func_15142C10|func_15142FBC|func_15143E64|sinf|sqrtf)',x))+'\n'
    buf=bytearray();rows=[]
    for x in cases():
        k,i,outcome=x;m=fixture(x,-1);state,events,end=model(x)
        rows.append((len(buf),view(i),i,outcome,read(m,S+8),m[S+12],*(bits(z)for point in geom(k,i)for z in point)))
        buf+=data(m,V,448)
        buf+=swap(state[2][4:-4],[(k+j,2)for k in range(0,0 if outcome else 384,16)for j in (0,2,4,8,10)])
    tables='static const unsigned rows[][15]={\n'+''.join('{'+','.join(map(str,r))+'},\n'for r in rows)+'};\n'
    tables+='static const unsigned phases[][2]={\n'+''.join('{'+','.join(map(str,r))+'},\n'for r in phases())+'};\n'
    tables+='static const u8 stream[]={\n'+''.join(','.join(str(j)for j in buf[i:i+64])+',\n'for i in range(0,len(buf),64))+'};\n'
    caller=(B/'conker/src/game/done/game_1765E0.c').read_text().split('s32 func_15149490(',1)[1].split('\n}',1)[0]
    driver=H+types+body[:body.index('/* Draw')]+tables+DRIVER.replace('CALLER','s32 func_15149490('+caller+'\n}\n')
    (N/'driver.c').write_text(driver)
    controls={'positive':None,'identity':('actor[0x3B]','actor[0x3A]'),'width':('35.0f','34.0f'),
        'allocation':('0x1C0','0x1B0'),'texture':('0x7F','0x7E'),
        'global':('0x2CA0','0x2CA1'),'amplitude':('0.02f','0.03f'),
        'shift':('position.z - edge.z','position.z + edge.z'),
        'ptr':('v - 4, 4, 0','v - 3, 4, 0'),
        'winding':('0, 2, 3, 0','0, 1, 3, 0'),'endpoint':('0x80);','0x40);')}
    from concurrent.futures import ThreadPoolExecutor
    def run(pair):
        name,change=pair;results=[]
        f=N/(name+'.c')
        if change:assert body.count(change[0])==1
        f.write_text(H+types+decls+(body.replace(*change)if change else body))
        for opt in ('-O0','-O2','-O3'):
            flags=native_command(opt)+['-fstrict-aliasing','-Werror=lto-type-mismatch','-fno-builtin','-fno-math-errno']+(['-flto']if opt!='-O0'else[])
            exe=N/(name+opt+'.exe')
            q=subprocess.run(flags+[str(f),str(N/'driver.c'),'-o',str(exe)],cwd=R,capture_output=True,text=True)
            exe.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert not q.returncode and not(q.stdout or q.stderr),(name,opt,q.stderr[:950])
            q=subprocess.run([str(exe)],capture_output=True,timeout=10)
            assert q.returncode==(42 if change else 0),(name,opt,q.returncode)
            results.append([name,opt,q.returncode])
        return results
    with ThreadPoolExecutor(max_workers=3) as pool:results=[row for group in pool.map(run,controls.items()) for row in group]
    report=dict(passed=True,vectors=len(rows),positive_entries=len(rows)*6,actual_C_callers=1,actual_C_helpers=0,modeled_helpers=10,through_caller=len(rows)*3,effective_C_controls=len(results)-3,strict_aliasing=True,UBSan_trap=True,SDK32=True,profiles=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
