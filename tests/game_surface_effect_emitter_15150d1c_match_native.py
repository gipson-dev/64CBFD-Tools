"""Replay guest events and both caller descriptors using SDK32, strict aliasing and UBSan."""
from tools.tests.game_surface_effect_emitter_15150d1c_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v35'
H='''#include <ultra64.h>
#include "structs.h"
s32 func_150ADA20(void);
f32 func_150ADA68(void);
void func_15143794(s16,s16,f32,f32 *);
'''
D=r'''
typedef char Size48[sizeof(SurfaceEffect15150D1C)==48?1:-1];
static SurfaceEffect15150D1C pool[3],*active;
static const u32 *cursor,*limit;
static int mutation,directions,events,traces;
static s16 *lastTri;
static f32 *lastHit;
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static u32 take(void){check(cursor<limit);return *cursor++;}
static void want(u32 x){check(take()==x);}
static f32 real(u32 b){union {u32 u;f32 f;}a={b};return a.f;}
static void number(f32 x){union {f32 f;u32 u;}a={x};want(a.u);}
s32 func_150ADA20(void){want(1);return (s32)take();}
f32 func_150ADA68(void){want(2);return real(take());}
void func_15143794(s16 a,s16 b,f32 speed,f32 *out){
    want(3);want((u32)(s32)a);want((u32)(s32)b);number(speed);
    for(int i=0;i<3;i++)out[i]=real(take());
    if(mutation)active->origin[0]=directions+0.25f;
    directions++;
}
s32 func_150AC9C0(f32 x,f32 y,f32 z,f32 dx,f32 dy,f32 dz,s32 optional,void *tri,
                   f32 *px,f32 *py,f32 *pz,f32 *metric,s32 *zone,s32 more,f32 extra){
    want(4);number(x);number(y);number(z);number(dx);number(dy);number(dz);
    want(optional);want(more);number(extra);
    check(tri && px && py==px+1 && pz==px+2);
    lastTri=tri;lastHit=px;
    int hit=(int)take();*zone=(s32)take();*metric=real(take());
    *px=real(take());*py=real(take());*pz=real(take());
    for(int i=0;i<9;i++)lastTri[i]=(s16)take();
    if(mutation){active->scaleBase=(f32)(traces-2);active->kind=255-traces;}
    traces++;return hit;
}
u8 func_15145C90(s32 zone){want(5);want((u32)zone);return zone!=0;}
void func_151D9B8C(u8 kind,f32 scale,u8 alpha,s16 *tri,f32 *hit,s16 duration,
                   u8 a,u8 b,u8 c,u8 channel,s32 parameter){
    want(6);want(kind);number(scale);want(alpha);want((u16)duration);
    want(a);want(b);want(c);want(channel);want((u32)parameter);
    check(tri==lastTri && hit==lastHit);
    for(int i=0;i<9;i++)want((u16)tri[i]);
    for(int i=0;i<3;i++)number(hit[i]);
    if(mutation){active->firstBase=35+events;active->durationBase=-3-events;}
    events++;
}
void func_15150D1C(SurfaceEffect15150D1C *,u8,s32);
static void one(unsigned i){
    const u32 *z=rows[i];
    cursor=stream+z[0];limit=stream+z[1];mutation=z[2];directions=events=traces=0;
    SurfaceEffect15150D1C *p=&pool[i%3];active=p;
    p->countBase=z[3];p->countRange=z[4];
    for(int j=0;j<3;j++)p->origin[j]=real(z[5+j]);
    p->firstBase=(s16)z[8];p->firstRange=(s16)z[9];p->secondBase=(s16)z[10];p->secondRange=(s16)z[11];
    p->limit=real(z[12]);p->scaleBase=real(z[13]);p->scaleRange=real(z[14]);
    p->durationBase=(s16)z[15];p->durationRange=(s16)z[16];p->kind=z[17];
    func_15150D1C(p,z[18],(s32)z[19]);
    check(cursor==limit && directions==traces);
}
__attribute__((force_align_arg_pointer)) void _start(void){
    for(unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++)one(i);
    done(0);
}
'''
def vectors():
    out=[];rows=[];callers=0;program=streams()[0]
    for c in cases():
        if c.limit or c.phase or -1 in (c.span,c.first,c.second,c.duration):continue
        m=Machine(program,c).check();at=len(out);counts={RNG:0,REAL:0}
        start=m.start.copy();p,channel,parameter=m.arg
        if c.caller:callers+=1
        trace=0
        for t,a in m.target_calls:
            if t in counts:
                value=bounded(c,counts[t],t==REAL)
                if c.real:
                    v=step(start);value=v if t==RNG else mul(pack(v&65535),read(start,FACTOR))
                out.extend([1 if t==RNG else 2,value]);counts[t]+=1
            elif t==VECTOR:out.extend([3,*a[:3],*velocity(*a[:3])])
            elif t==TRACE:
                hit,zone,metric,xyz,tri=surface(c,trace,read(start,p+28))
                out.extend([4,*a[:7],*a[13:],hit,zone,metric,*xyz,*tri]);trace+=1
            elif t==ZONE:out.extend([5,*a])
            else:
                assert t==EVENT
                z,tri,xyz=a
                out.extend([6,*z[:3],z[5]&65535,*z[6:],*tri,*xyz])
        rows.append([at,len(out),c.mutate,*[read(start,p+i)for i in range(0,20,4)],*[read(start,p+i,2)for i in range(20,28,2)],*[read(start,p+i)for i in range(28,40,4)],read(start,p+40,2),read(start,p+42,2),start[p+44],channel,parameter])
    return out,rows,callers
def main():
    dest=O/'native-v35.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text()
    body=source[source.index('typedef struct {\n    s32 countBase, countRange;\n    f32 origin[3];'):source.index('typedef struct { f32 x, y, z; } EffectPoint15150F90;')]
    out,rows,callers=vectors()
    assert set(map(len,rows))=={20}
    seq=lambda values:','.join('0x%xU'%U(v)for v in values)
    data='static const u32 stream[]={'+seq(out)+'};\nstatic const u32 rows[][20]={\n'+''.join('{'+seq(r)+'},\n' for r in rows)+'};\n'
    (N/'driver.c').write_text(H+body[:body.index('/* Sample a direction')]+data+D)
    controls={'positive':None,'order':('scale = func_150ADA68();','scale = (f32)func_150ADA20();'),'threshold':('distance < input->limit','distance <= input->limit'),'zone':('&& func_15145C90(zone)','&& !func_15145C90(zone)'),'duration':('durationRange + 1U','durationRange + 2U'),'alpha':('156U + 100','156U + 99'),'channel':('1, 1, 1, channel, parameter','1, 1, 1, 0, parameter'),'direction':('100.0f, direction','99.0f, direction'),'trace':('direction[1], direction[2]','direction[2], direction[1]')}
    results=[]
    for name,change in controls.items():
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
    report=dict(passed=True,vectors=len(rows),caller_descriptor_vectors=callers,positive_entries=len(rows)*3,actual_C_callers=0,effective_C_controls=len(results)-3,strict_aliasing=True,UBSan_trap=True,SDK32=True,profiles=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
