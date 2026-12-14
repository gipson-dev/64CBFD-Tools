"""Test point selection on a native SDK32 layout with sequences from original instructions."""
from tools.tests.game_point_selector_1515080c_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v36'
H='''#include <ultra64.h>
#include "structs.h"
s32 func_150ADA20(void);
f32 func_150ADA68(void);
void func_15143794(s16,s16,f32,f32*);
'''
D=r'''
typedef char Layout[sizeof(ExtendedPointConfiguration161520)==68 && sizeof(PointModifier161520)==12 && sizeof(PresetRequest15150400)==124?1:-1];
static const u32 *cursor,*limit;
static int mutation,directions,events;
static ExtendedPointConfiguration161520 *active;
static union {PointModifier161520 modifier;u8 raw[32];} extra;
static u8 buffer[448],used[18];
static s32 resources[16],entries,failed;
static f32 sizes[16];
f32 D_800A5FF8;
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static u32 take(void){check(cursor<limit);return *cursor++;}
static void want(u32 x){check(take()==x);}
static f32 real(u32 b){union {u32 u;f32 f;}a={b};return a.f;}
static void bytes(const void *p,int n){
    const u8 *a=p;
    for(int i=0;i<n;i++)want(a[i]);
}
s32 allocate_memory(s32 n,s32 pool,s32 type,s32 temp){
    want(6);check(n==entries && pool==2 && type==2 && temp==1);
    return failed?0:(s32)(used+1);
}
s32 func_150ADA20(void){want(1);return (s32)take();}
f32 func_150ADA68(void){want(2);return real(take());}
void func_15143794(s16 yaw,s16 pitch,f32 radius,f32 *out){
    union {f32 f;u32 u;} v={radius};
    want(3);want((u32)(s32)yaw);want((u32)(s32)pitch);want(v.u);
    for(int i=0;i<3;i++)out[i]=real(take());
    directions++;
}
void *func_1513264C(u8 *r,s32 mode,s32 alpha,struct ExtendedState15F680 *state,s32 n,u8 slot,s32 ctx){
    want(4);want(mode);want(alpha);want((u32)state);want(n);want(slot);want(ctx);
    bytes(r,89);bytes(r+92,15);bytes(r+108,5);bytes(r+114,4);
    if(mutation){
        active->position.x=events+5;active->speed=-events-4;active->spread=events+2;
        active->count=9;active->angle=128+events;active->identity^=1;
        for(int j=0;j<entries;j++){resources[j]=0x54321000+events*16+j;sizes[j]=1.5f+events+j;}
        extra.raw[0]^=0x55;
    }
    events++;
    return take()?buffer:0;
}
void *memcpy(void *dst,const void *src,u32 size){
    check(dst==buffer+368 && src==(void *)&extra && size<=32);
    want(5);want(size);bytes(src,size);
    for(u32 i=0;i<size;i++)((u8 *)dst)[i]=((const u8 *)src)[i];
    return dst;
}
void func_1515080C(ExtendedPointConfiguration161520 *,s32 *,f32 *,s32,
    PointModifier161520 *,s32,u8,u8,s8,void *,f32,u8,u8,u8,s32);
static void one(unsigned i){
    const u32 *z=rows[i];ExtendedPointConfiguration161520 x;
    cursor=stream+z[0];limit=stream+z[1];mutation=z[2];directions=events=0;
    active=&x;entries=z[3];failed=z[15];D_800A5FF8=real(literal);
    for(int j=0;j<18;j++)used[j]=0xcd;
    for(int j=0;j<68;j++)((u8 *)&x)[j]=z[32+j];
    for(int j=0;j<16;j++){resources[j]=(s32)z[100+j];sizes[j]=real(z[116+j]);}
    for(int j=0;j<32;j++)extra.raw[j]=z[132+j];
    func_1515080C(&x,resources,sizes,entries,z[4]?&extra.modifier:0,z[5],
        z[6],z[7],(s8)z[8],(void *)z[9],real(z[10]),z[11],z[12],z[13],(s32)z[14]);
    check(cursor==limit && directions==2*events && used[0]==0xcd && used[17]==0xcd);
    for(int j=0;j<16;j++)check(used[j+1]==z[16+j]);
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
        if c.count<0 or c.phase or -1 in (c.span,c.duration,c.first,c.second):continue
        m=Machine(program,c).check()
        for start,home,arg,events in m.groups:
            at=len(out);p,b,sc,n,extra,size,*opts=arg;allocated=iter(m.allocations)
            if c.caller:callers+=1
            for t,a in events:
                if t==ALLOC:out.append(6)
                elif t in (RNG,REAL):out.extend([1 if t==RNG else 2,*a])
                elif t==HEADING:
                    yaw,pitch,r,_=a
                    amp=mul(r,trig(pitch&255))
                    out.extend([3,yaw,pitch,r,mul(amp,trig((yaw-64)&255)),mul(r^0x80000000,trig((pitch-64)&255)),mul(amp,trig(yaw&255))])
                elif t==TRIG:continue
                elif t==EVENT:
                    z,packet=a
                    out.extend([4,*z[1:]])
                    out.extend(swap(packet[:89],[4]*21+[2,2,1]))
                    out.extend(swap(packet[92:107],[4]+[1]*11))
                    out.extend(swap(packet[108:113],[4,1]))
                    out.extend(swap(packet[114:118],[2,2]))
                    out.append(int(bool(next(allocated))))
                else:
                    assert t==COPY;args,v=a;out.extend([5,len(v),*v])
            layout=[4]*5+[2]*4+[4]*4+[2]*2+[4]*4+[1]*4
            data=swap(chunk(start,p,68),layout)
            for addr in (b,sc):data.extend(read(start,addr+4*j) if j<n else 0 for j in range(16))
            data.extend(chunk(start,extra,size) if extra else [])
            data+=([0]*(132-len(data)))
            rows.append([at,len(out),c.mutate,n,int(bool(extra)),size,*opts,c.fail,*chunk(m.memory,USED,16),*data])
    return out,rows,callers
def main():
    dest=O/'native-v36.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text()
    body=(O/'candidate-v13.c').read_text()
    assert source.count(body.rstrip())==1
    shared=source[source.index('struct ExtendedState15F680;'):source.index('typedef struct EffectPresetEC420')]+source[source.index('typedef struct {\n    f32 field00, field04, field08, field0C;'):source.index('/* Select a resource, orient the burst')]
    body=shared+body
    out,rows,callers=vectors()
    assert set(map(len,rows))=={164}
    seq=lambda values:','.join('0x%xU'%U(v)for v in values)
    data='static const u32 literal=0x%xU;\n'%read(LITERALS,0x800a5ff8)+'static const u32 stream[]={'+seq(out)+'};\nstatic const u32 rows[][164]={\n'+''.join('{'+seq(r)+'},\n' for r in rows)+'};\n'
    (N/'driver.c').write_text(H+body[:body.index('/* Emit at most one')]+data+D)
    controls={'positive':None,'chance':('< input->alternateChance','>= input->alternateChance'),'flags':('0x68 |','0x60 |'),'alpha':('3, 255, transform','3, 254, transform'),'duration':('lifetimeRange + 1U','lifetimeRange + 2U'),'channel':('size, channel, context','size, 0, context'),'speed':('input->speedRange','input->verticalRange'),'copy':('created + 0x170','created + 0x174'),'used':('used[index] = 1','used[index] = 2'),'rank':(' % (u32)available',' % 1U'),'pool':('limit, 2, 2, 1','limit, 2, 3, 1')}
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
