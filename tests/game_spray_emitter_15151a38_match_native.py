"""Replay guest events and both caller descriptors using SDK32, strict aliasing and UBSan."""
from tools.tests.game_spray_emitter_15151a38_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v37'
H='''#include <ultra64.h>
#include "structs.h"
s32 func_150ADA20(void);
f32 func_150ADA68(void);
'''
D=r'''
typedef char Layout[sizeof(SprayInput15151A38)==136 && sizeof(OrientedEffectInput)==88 &&
    sizeof(SprayRequest15151A38)==28 && sizeof(OrientedEffectHeader)==28 &&
    sizeof(OrientedEffectMotion)==32 && sizeof(OrientedEffectDescriptor)==32 &&
    sizeof(SprayMotion15151A38)==32?1:-1];
static const u32 *cursor,*limit;
static int peer,mutation,directions,events;
static u8 *active;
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
f32 func_151423D8(u8 angle){
    want(3);want(angle);
    if(mutation){
        value(28,directions/8.0f+1.5f);active[56]=directions+3;
        if(!peer)active[85]=directions+4;
    }
    directions++;
    return real(take());
}
u8 *func_15147DA0(void *request,void *motion,s32 zero,s32 a,s32 b,s32 c,s32 d,s32 e,
                  s32 f,s32 flag,s32 alpha,void *render,s32 other,u8 channel,s32 context){
    want(4);want(zero);want(a);want(b);want(c);want(d);want(e);want(f);
    want(flag);want(alpha);want(other);want(channel);want(context);
    bytes(request,20);bytes((u8 *)request+21,1);
    if(!peer)bytes((u8 *)request+24,4);
    bytes(motion,20);bytes((u8 *)motion+24,peer?4:8);
    check(peer || (u8 *)render==active+96);
    bytes(render,peer?30:32);
    if(mutation){
        value(0,events+15);value(12,events+9);change(60,0xdead0000U+events,4);
        change(36,16,2);change(40,65535-events,2);
        if(!peer){change(96,0xe2340000U+events,4);change(132,0x12560000U+events,4);}
    }
    events++;return 0;
}
void func_15151A38(void *,u8,s32);
void func_15152F70(OrientedEffectInput *,u8);
static void one(unsigned i){
    const u32 *z=rows[i];SprayInput15151A38 x;OrientedEffectInput y;
    cursor=stream+z[0];limit=stream+z[1];peer=z[2];mutation=z[3];directions=events=0;
    active=peer?(u8 *)&y:(u8 *)&x;
    for(int j=0;j<(peer?88:136);j++)active[j]=z[6+j];
    if(peer)func_15152F70(&y,z[4]);else func_15151A38(&x,z[4],(s32)z[5]);
    check(cursor==limit && directions==events*4);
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
    out=[];rows=[];callers=0;programs=[streams(i)[0]for i in (0,1)]
    for c in cases():
        if c.limit or c.phase or -1 in (c.span,c.yaw,c.pitch,c.entries,c.duration):continue
        m=Machine(programs[c.peer],c).check()
        for start,home,arg,events in m.groups:
            at=len(out);p,channel=arg[:2]
            if c.caller:callers+=1
            for t,a in events:
                if t in (RNG,REAL):out.extend([1 if t==RNG else 2,*a])
                elif t==TRIG:out.extend([3,*a,trig(a[0])])
                else:
                    assert t==EVENT
                    z,r,v,d=a
                    out.extend([4,*z[2:11],*z[12:]])
                    out.extend(swap(r[:20],[4]*3+[2,2,4])+[r[21]])
                    if not c.peer:out.extend(r[24:28][::-1])
                    out.extend(swap(v[:20],[4]*5)+list(v[24:28]))
                    if not c.peer:out.extend(swap(v[28:],[2,2]))
                    out.extend(swap(d[:30],[4]*7+[1,1]) if c.peer else swap(d,[4]*8))
            layout=[4]*9+[2]*10+[1]*4+[4]*6+[1]*4
            if not c.peer:layout+=[4]*10+[2,2,4]
            data=swap(chunk(start,p,sum(layout)),layout)
            rows.append([at,len(out),c.peer,c.mutate,channel,1 if c.peer else arg[2],*data,*([0]*(136-len(data)))])
    return out,rows,callers
def main():
    dest=O/'native-v35.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v19.c').read_text()
    x=source[source.index('typedef struct { f32 x, y, z; } SprayPosition15151A38;'):source.index('#pragma GLOBAL_ASM("asm/nonmatchings/generated_17CAF0/func_15151D6C.s")')]
    y=source[source.index('typedef struct {\n    f32 x;\n    f32 y;\n    f32 z;\n} OrientedEffectPosition;'):source.index('\n}',source.index('void func_15152F70('))+2]
    body=x+y+'\n'
    out,rows,callers=vectors()
    assert set(map(len,rows))=={142}
    seq=lambda values:','.join('0x%xU'%U(v)for v in values)
    data='static const u32 stream[]={'+seq(out)+'};\nstatic const u32 rows[][142]={\n'+''.join('{'+seq(r)+'},\n' for r in rows)+'};\n'
    (N/'driver.c').write_text(H+x[:x.index('/* Cache')]+y[:y.index('/* The factory')]+data+D)
    controls={'positive':None,'pitch':('pitch - 0x40','pitch - 0x41'),'yaw':('yaw - 0x40','yaw - 0x3f'),'alpha':('alphaRange + 1U','alphaRange + 2U'),'duration':('durationRange + 1U','durationRange + 2U'),'channel':('0, channel, context','0, 0, context'),'speed':('-speed * pitchQuarter','speed * pitchQuarter'),'peer':('0, mode, 1','0, mode, 0'),'descriptor':('descriptor.field1D = 9','descriptor.field1D = 8')}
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
