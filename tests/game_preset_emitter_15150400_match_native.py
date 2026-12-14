"""Test preset emission on a native SDK32 layout with sequences from original instructions."""
from tools.tests.game_preset_emitter_15150400_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v35'
H='''#include <ultra64.h>
#include "structs.h"
s32 func_150ADA20(void);
f32 func_150ADA68(void);
void func_15143794(s16,s16,f32,f32*);
'''
D=r'''
typedef char Layout[sizeof(EffectPresetEC420)==100 && sizeof(EffectAnglesEC420)==8 && sizeof(PresetRequest15150400)==124?1:-1];
static const u32 *cursor,*limit;
static int mutation,directions,events;
static EffectPresetEC420 *active;
static EffectAnglesEC420 *angles;
static u8 extra[32],buffer[448];
static s32 resources[8];
static f32 sizes[8];
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static u32 take(void){check(cursor<limit);return *cursor++;}
static void want(u32 x){check(take()==x);}
static f32 real(u32 b){union {u32 u;f32 f;}a={b};return a.f;}
static void bytes(const void *p,int n){
    const u8 *a=p;
    for(int i=0;i<n;i++)want(a[i]);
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
    bytes(r,89);bytes(r+92,15);bytes(r+108,5);bytes(r+114,4);bytes(r+120,4);
    if(mutation){
        active->position.x=events+5;active->speedBase=-events-4;active->jitter=events+2;
        active->countBase=9;active->state=(struct ExtendedState15F680 *)(0x92341000U+events);
        active->flags^=1;active->extraSize=(int[]){0,7,2}[events%3];
        active->extraData=extra+events;angles->first=128+events;resources[0]=(s32)(0x54321000U+events);
    }
    events++;
    return take()?buffer:0;
}
void *memcpy(void *dst,const void *src,u32 size){
    check(dst==buffer+368 && src==active->extraData && size<=32);
    want(5);want(size);bytes(src,size);
    for(u32 i=0;i<size;i++)((u8 *)dst)[i]=((const u8 *)src)[i];
    return dst;
}
void func_15150400(EffectPresetEC420 *,EffectAnglesEC420 *,u8,s32);
static void one(unsigned i){
    const u32 *z=rows[i];EffectPresetEC420 x;EffectAnglesEC420 b;
    cursor=stream+z[0];limit=stream+z[1];mutation=z[2];directions=events=0;
    active=&x;angles=&b;
    for(int j=0;j<100;j++)((u8 *)&x)[j]=z[5+j];
    for(int j=0;j<8;j++)((u8 *)&b)[j]=z[105+j];
    for(int j=0;j<8;j++){resources[j]=(s32)z[113+j];sizes[j]=real(z[121+j]);}
    for(int j=0;j<32;j++)extra[j]=z[129+j];
    x.resources=resources;x.sizes=sizes;x.extraData=x.extraData?extra:0;
    func_15150400(&x,&b,z[3],(s32)z[4]);
    check(cursor==limit && directions==2*events);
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
        if c.limit or c.phase or c.entries==0 or -1 in (c.span,c.duration,c.first,c.second):continue
        m=Machine(program,c).check()
        for start,home,arg,events in m.groups:
            at=len(out);p,b,channel,context=arg;allocated=iter(m.allocations)
            if c.caller:callers+=1
            for t,a in events:
                if t in (RNG,REAL):out.extend([1 if t==RNG else 2,*a])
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
                    out.extend(swap(packet[120:124],[4]))
                    out.append(int(bool(next(allocated))))
                else:
                    assert t==COPY;args,v=a;out.extend([5,len(v),*v])
            val=lambda k:read(start,p+k)
            layout=[4]*9+[2,2]+[4]*12+[1,1,2,4,4]
            data=swap(chunk(start,p,sum(layout)),layout)+swap(chunk(start,b,8),[2]*4)
            for offset in (72,76):data.extend(read(start,val(offset)+4*j) if j<val(80) else 0 for j in range(8))
            data.extend(chunk(start,val(96),32 if not c.caller else 4) if val(96) else [])
            data+=([0]*(156-len(data)))
            rows.append([at,len(out),c.mutate,channel,context,*data])
    return out,rows,callers
def main():
    dest=O/'native-v35.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text()
    body=(O/'candidate-v19.c').read_text()
    assert source.count(body.rstrip())==1
    out,rows,callers=vectors()
    assert set(map(len,rows))=={161}
    seq=lambda values:','.join('0x%xU'%U(v)for v in values)
    data='static const u32 stream[]={'+seq(out)+'};\nstatic const u32 rows[][161]={\n'+''.join('{'+seq(r)+'},\n' for r in rows)+'};\n'
    (N/'driver.c').write_text(H+body[:body.index('/* Select a resource')]+data+D)
    controls={'positive':None,'chance':('< input->chance','>= input->chance'),'flags':('0x21E9','0x21E8'),'alpha':('3 : 0, 255,','3 : 0, 254,'),'duration':('lifetimeRange + 1U','lifetimeRange + 2U'),'channel':('extraSize, channel, context','extraSize, 0, context'),'speed':('input->speedRange','input->verticalRange'),'copy':('created + 0x170','created + 0x174'),'aspect':('input->aspect * request.field0C','input->aspect + request.field0C')}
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
