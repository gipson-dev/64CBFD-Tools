"""Replay guest-checked packets with typed C callers, separate providers, UBSan and LTO."""
from tools.tests.game_point_effect_emitter_15150f90_match_guest import *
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
typedef char Size68[sizeof(PointEffect15150F90)==68?1:-1];
typedef char Vector12[sizeof(EffectPoint15150F90)==12?1:-1];
static PointEffect15150F90 pool[3];
static PointEffect15150F90 *active;
static const u32 *cursor,*limit;
static int mutation,directions,events;
static u32 actor[128];
static struct17 origin={1.25f,-2.5f,3.75f};
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static u32 take(void){check(cursor<limit);return *cursor++;}
static void want(u32 x){check(take()==x);}
static f32 real(u32 b){union {u32 u;f32 f;}a={b};return a.f;}
static void number(f32 x){union {f32 f;u32 u;}a={x};want(a.u);}
static void xyz(EffectPoint15150F90 *v){number(v->x);number(v->y);number(v->z);}
s32 func_150ADA20(void){want(1);return (s32)take();}
f32 func_150ADA68(void){want(2);return real(take());}
void func_15143794(s16 a,s16 b,f32 speed,f32 *out){
    EffectPoint15150F90 *v=(EffectPoint15150F90 *)out;
    want(3);want((u32)(s32)a);want((u32)(s32)b);number(speed);
    v->x=real(take());v->y=real(take());v->z=real(take());
    if(mutation)active->spread=directions+0.25f;
    directions++;
}
void *func_1518A3C0(EffectPoint15150F90 *p, EffectPoint15150F90 *r, f32 scale,
                    EffectPoint15150F90 *v, EffectPoint15150F90 *a, f32 x, f32 y,
                    u8 kind, s16 duration, u8 alt, s32 extra, u8 mode, s32 parameter){
    want(4);number(scale);number(x);number(y);want(kind);want((u16)duration);
    want(alt);want((u32)extra);want(mode);want((u32)parameter);
    xyz(p);xyz(r);xyz(v);xyz(a);
    check(r!=v && v!=a && r!=a);
    if(active)check(p==&active->position);
    if(mutation){
        active->position.x=(f32)(events+8);active->scaleRange=(f32)(events-2);
        active->kind=255-events;active->firstBase=35+events;active->durationBase=-3-events;
    }
    events++;return events&1?p:0;
}
s32 func_15146890(f32 *out,u8 *owner,HeightResult71820 *result,int mode){
    EffectPoint173D40 *v=(EffectPoint173D40 *)out;
    want(5);check(owner==(u8 *)actor && result==0 && mode==254);
    v->x=1.25f;v->y=-2.5f;v->z=3.75f;return 1;
}
void func_15153634(PositionEmission151BF0C8 *e,u8 a,u8 b,s32 c){
    want(6);check(e->kind==108 && e->count==20 && a==255 && b==255 && c==1);
}
void func_15146A98(u8 *,s32,s32);
void func_151BF0C8(struct17 *);
void func_15150F90(PointEffect15150F90 *,u8,u8,s32);
static void one(unsigned i){
    const u32 *z=rows[i];
    cursor=stream+z[0];limit=stream+z[1];active=0;directions=events=0;mutation=z[2];
    if(z[3]==1){
        actor[0x1d4/4]=!z[4];func_15146A98((u8*)actor,0x123456fe,0);
    }else if(z[3]==2){
        func_151BF0C8(&origin);
    }else{
        PointEffect15150F90 *p=&pool[i%3];active=p;
        p->countBase=z[5];p->countRange=z[6];
        p->position.x=1.25f;p->position.y=-2.5f;p->position.z=3.75f;
        p->scaleBase=1.5f;p->scaleRange=-0.625f;
        p->firstBase=-32766+(int)z[7];p->firstRange=z[8];
        p->secondBase=-50;p->secondRange=z[9];
        p->speedBase=13.0f;p->speedRange=7.875f;p->spread=8.25f;
        p->valueBase=-1.0f;p->valueRange=1.25f;p->value38=-0.125f;
        p->kind=3+z[7]*17;p->durationBase=z[10];p->durationRange=z[11];
        func_15150F90(p,z[12],z[13],(s32)z[14]);
    }
    check(cursor==limit && events==directions);
}
__attribute__((force_align_arg_pointer)) void _start(void){
    for(unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++)one(i);
    done(0);
}
'''
def vectors():
    out=[];rows=[]
    for c in cases():
        if c.real or c.limit or c.phase or -1 in (c.span,c.first,c.second,c.duration):continue
        m=Machine(streams()[0],c).check();at=len(out);counts={RNG:0,REAL:0}
        if c.caller==1 and not c.skip:out.append(5)
        for t,a in m.target_calls:
            if t in counts:
                out.extend([1 if t==RNG else 2,bounded(c,counts[t],t==REAL)]);counts[t]+=1
            elif t==VECTOR:out.extend([3,*a[:3],*velocity(*a[:3])])
            else:
                assert t==EVENT
                z,p,r,v,b=a
                out.extend([4,z[2],*z[5:8],z[8]&65535,*z[9:],*p,*r,*v,*b])
        if c.caller==2:out.append(6)
        rows.append([at,len(out),c.mutate,c.caller,c.skip,c.count,c.span,c.seed,c.first,c.second,c.base,c.duration,c.alt,c.mode,c.param])
    return out,rows
def main():
    dest=O/'native-v35.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text()
    body=source[source.index('typedef struct { f32 x, y, z; } EffectPoint15150F90;'):source.index('s32 func_151511FC()')]
    a=(B/'conker/src/game/generated_173D40.c').read_text()
    ah=a[a.index('typedef struct { f32 x, y, z; }'):a.index('void func_15150F90(')]+a[a.index('typedef struct HeightResult71820'):a.index('typedef struct HeightActor71820')]
    ab=a[a.index('void func_15146A98('):a.index('void func_15146BB8(')]
    b=(B/'conker/src/game/generated_1E73B0.c').read_text()
    bh=b[b.rindex('typedef struct {',0,b.index('} PositionPointEffect151BF0C8;')):b.index('void func_15150F90(')]
    bb=b[b.rindex('void func_151BF0C8('):b.index('\n}',b.rindex('void func_151BF0C8('))+2]
    (N/'caller-a.c').write_text(H+ah+'s32 func_15146890(f32 *,u8 *,HeightResult71820 *,int);\nvoid func_15150F90(PointEffectDescriptor173D40 *,u8,u8,s32);\n'+ab)
    (N/'caller-b.c').write_text(H+bh+'void func_15150F90(PositionPointEffect151BF0C8 *,u8,u8,s32);\nvoid func_15153634(PositionEmission151BF0C8 *,u8,u8,s32);\n'+bb)
    globals_c=''.join('f32 D_%08X=%sf;\n'%(p,floating(read(LITERALS,p)).hex())for p in sorted(LITERALS)if not p%4 and p!=FACTOR)
    out,rows=vectors()
    seq=lambda values:','.join('0x%xU'%U(v)for v in values)
    data='static const u32 stream[]={'+seq(out)+'};\nstatic const u32 rows[][15]={\n'+''.join('{'+seq(r)+'},\n' for r in rows)+'};\n'
    (N/'driver.c').write_text(H+ah+bh+body[:body.index('/* Emit point effects')]+globals_c+data+D)
    controls={'positive':None,'rng-order':('firstAngle = (u32)func_150ADA20();','firstAngle = (u32)func_150ADA68();'),'orientation':('rotation.y = func_150ADA68() * 360.0f','rotation.y = func_150ADA68() * 180.0f'),'acceleration':('acceleration.y = 0.0f','acceleration.y = 1.0f'),'timing':('durationRange + 1U','durationRange + 2U'),'mode':('alternate, 0, mode, parameter','mode, 0, alternate, parameter'),'range':('firstRange + 1U','firstRange + 2U')}
    results=[]
    for name,change in controls.items():
        f=N/(name+'.c')
        if change:assert body.count(change[0])==1
        f.write_text(H+(body.replace(*change)if change else body))
        for opt in ('-O0','-O2','-O3'):
            flags=native_command(opt)+['-fstrict-aliasing','-Werror=lto-type-mismatch','-fno-builtin']+(['-flto']if opt!='-O0'else[])
            exe=N/(name+opt+'.exe')
            q=subprocess.run(flags+[str(f),str(N/'driver.c'),str(N/'caller-a.c'),str(N/'caller-b.c'),'-o',str(exe)],cwd=R,capture_output=True,text=True)
            exe.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert not q.returncode and not(q.stdout or q.stderr),(name,opt,q.stderr[:950])
            q=subprocess.run([str(exe)],capture_output=True,timeout=10)
            assert q.returncode==(42 if change else 0),(name,opt,q.returncode)
            results.append([name,opt,q.returncode])
    report=dict(passed=True,vectors=len(rows),caller_vectors=sum(r[3]!=0 for r in rows),positive_entries=len(rows)*3,actual_C_callers=2,effective_C_controls=len(results)-3,strict_aliasing=True,UBSan_trap=True,SDK32=True,profiles=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
