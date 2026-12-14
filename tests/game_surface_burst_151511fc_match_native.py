"""Replay guest events and surface burst caller descriptors using SDK32, strict aliasing and UBSan."""
from tools.tests.game_surface_burst_151511fc_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v35'
H='''#include <ultra64.h>
#include "structs.h"
s32 func_150ADA20(void);
f32 func_150ADA68(void);
s32 func_15144E80(s16 *,f32 *,f32 *,f32 *);
s32 func_15145128(struct17 *,struct17 *,f32 *,f32 *);
f32 func_15144A74(f32 *,f32 *);
void func_15143874(s16,f32,f32*,f32*);
'''
D=r'''
typedef char Layout[sizeof(SurfaceInput151511FC)==116 && sizeof(SurfaceRequest151511FC)==88 && sizeof(SurfaceMotion151511FC)==32?1:-1];
static const u32 *cursor,*limit;
static int mutation,directions,events,norms;
static u8 *active;
static void *axes[3];
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static u32 take(void){check(cursor<limit);return *cursor++;}
static void want(u32 x){check(take()==x);}
static f32 real(u32 b){union {u32 u;f32 f;}a={b};return a.f;}
static void bytes(const void *p,int n){
    const u8 *a=p;
    for(int i=0;i<n;i++)want(a[i]);
}
static void change(int offset,u32 v,int n){for(int i=0;i<n;i++)active[offset+i]=(u8)(v>>(8*i));}
static void value(int offset,f32 x){__builtin_memcpy(active+offset,&x,4);}
s32 func_150ADA20(void){want(1);return (s32)take();}
f32 func_150ADA68(void){want(2);return real(take());}
static void number(f32 x){union{f32 f;u32 u;}a={x};want(a.u);}
s32 func_15144E80(s16 *face,f32 *a,f32 *b,f32 *n){
    want(5);check((u8 *)face==active+28);
    if(!take())return 0;
    axes[0]=a;axes[1]=b;axes[2]=n;
    for(int k=0;k<3;k++){
        struct17 *p=axes[k];
        p->unk0=real(take());p->unk4=real(take());p->unk8=real(take());
    }
    return 1;
}
s32 func_15145128(struct17 *a,struct17 *b,f32 *len,f32 *inv){
    want(6);check(norms<3 && a==b && a==axes[norms] && len && inv && len!=inv);
    number(a->unk0);number(a->unk4);number(a->unk8);
    norms++;
    if(!take())return 0;
    b->unk0=real(take());b->unk4=real(take());b->unk8=real(take());*len=1;*inv=1;
    return 1;
}
f32 func_15144A74(f32 *u,f32 *v){
    want(7);check(norms==3 && axes[2]==u && (u8 *)v==active+16);
    return real(take());
}
void func_15143874(s16 a,f32 r,f32 *x,f32 *y){
    want(8);want((u16)a);number(r);check(x && y && x!=y);directions++;
    *x=real(take());*y=real(take());
}
s32 D_800A4AA0;
static u8 buffer[304];
void *func_1513D2F0(void *request,s32 table,u8 kind,u8 mode,u8 first,u8 setup,
                    u8 variant,s32 resource,s32 extra,s32 payload,u8 channel,s32 context){
    want(4);check(table==(s32)&D_800A4AA0);want(kind);want(mode);want(first);want(setup);
    want(variant);want(resource);want(extra);want(payload);want(channel);want(context);
    bytes(request,6);bytes((u8 *)request+8,64);bytes((u8 *)request+84,4);
    if(mutation){
        value(4,events+15);value(48,events+9);change(96,0xdead0000U+events,4);
        change(0,16,2);change(100,0xe2340000U+events,4);value(108,events-5);value(112,events-2);
        value(84,events+10);active[72]=events+5;
    }
    events++;return take()?buffer:0;
}
void *memcpy(void *d,const void *s,u32 n){
    check(d==buffer+272 && n==32);want(9);bytes(s,32);
    for(u32 i=0;i<n;i++)((u8 *)d)[i]=((const u8 *)s)[i];
    return d;
}
void func_151511FC(void *,u8,s32);
static void one(unsigned i){
    const u32 *z=rows[i];SurfaceInput151511FC x;
    cursor=stream+z[0];limit=stream+z[1];mutation=z[2];directions=events=norms=0;
    active=(u8 *)&x;
    for(int j=0;j<116;j++)active[j]=z[5+j];
    func_151511FC(&x,z[3],(s32)z[4]);
    check(cursor==limit && directions==events);
}
__attribute__((force_align_arg_pointer)) void _start(void){
    for(unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++)one(i);
    done(0);
}
'''
def swap(data,layout):
    assert len(data)==sum(layout)
    z=[];i=0
    for n in layout:z.extend(data[i:i+n][::-1]);i+=n
    return z
def vectors():
    out=[];rows=[];callers=0;program=streams()[0]
    for c in cases():
        if c.limit or c.phase or c.span==-1:continue
        m=Machine(program,c).check()
        for start,home,arg,events in m.groups:
            at=len(out);p,channel,context=arg;axes=basis(c);allocations=iter(m.allocations)
            if c.caller:callers+=1
            for t,a in events:
                if t in (RNG,REAL):out.extend([1 if t==RNG else 2,*a])
                elif t==BASIS:
                    out.extend([5,int(not c.reject)])
                    if not c.reject:
                        for z in axes:out.extend(z)
                elif t==NORM:
                    z=axes[(home-16-a[0])//20]
                    out.extend([6,*z,int(any(z))])
                    if any(z):out.extend(unit(z))
                elif t==DOT:out.extend([7,dot(unit(axes[2]),point(start,p+16))])
                elif t==PLANAR:
                    angle,r=a[:2];out.extend([8,angle,r,mul(r,trig((angle-64)&255)),mul(r,trig(angle))])
                elif t==TRIG:continue
                else:
                    assert t==EVENT
                    z,r,v=a;ok=bool(next(allocations))
                    out.extend([4,*z[2:]])
                    out.extend(swap(r[:6],[1,1,2,2]))
                    out.extend(swap(r[8:72],[4,4]+[1]*4+[4]*12+[1]*4))
                    out.extend(swap(r[84:],[2,2]))
                    out.append(int(ok))
                    if ok:out.extend([9,*swap(v,[4]*8)])
            layout=[2]*2+[4]*6+[2]*10+[4]+[1,1,2,2,2]+[4]*3+[1]*4+[4]*4+[1]*4+[4]*2+[2]*2+[4]*2
            data=swap(chunk(start,p,sum(layout)),layout)
            rows.append([at,len(out),c.mutate,channel,context,*data])
    return out,rows,callers
def main():
    dest=O/'native-v35.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text()
    body=source[source.index('typedef struct { f32 x, y, z; } SurfacePoint151511FC;'):source.index('typedef struct { f32 x, y, z; } SprayPosition15151A38;')]
    out,rows,callers=vectors()
    assert set(map(len,rows))=={121}
    seq=lambda values:','.join('0x%xU'%U(v)for v in values)
    data='static const u32 stream[]={'+seq(out)+'};\nstatic const u32 rows[][121]={\n'+''.join('{'+seq(r)+'},\n' for r in rows)+'};\n'
    (N/'driver.c').write_text(H+body[:body.index('/* Combine')]+data+D)
    controls={'positive':None,'sign':('< 0.0f','>= 0.0f'),'scale':('normal.unk8 *= 1000.0f','normal.unk8 *= 999.0f'),'alpha':('alphaRange + 1U','alphaRange + 2U'),'duration':('->durationRange +','->durationBase +'),'copy':('created + 0x110','created + 0x10C'),'speed':('->speedRange','->gravityRange'),'flags':('| 0x08000000','| 0x00000000'),'position':('request.position = SURFACE_INPUT->position;', 'request.position = SURFACE_INPUT->position; request.position.y += 1.0f;')}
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
    report=dict(passed=True,vectors=len(rows),caller_descriptor_vectors=callers,positive_entries=len(rows)*3,actual_C_callers=0,effective_C_controls=len(results)-3,strict_aliasing=True,UBSan_trap=True,SDK32=True,profiles=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
