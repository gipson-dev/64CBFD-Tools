"""SDK32 test of initialized payloads and the word-ABI provider boundary."""
from tools.tests.game_elevated_effect_bursts_150f1d10_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v16'
H='#include <ultra64.h>\n#include "structs.h"\ns32 func_150ADA20(void);\nf32 func_150ADA68(void);\n'
D=r'''
typedef char Layout[sizeof(ExtendedPointConfiguration161520)==68 &&
    sizeof(BurstConfiguration15152190)==60 && __builtin_offsetof(struct127,xz_scale)==332 &&
    __builtin_offsetof(struct127,y_scale)==336 && __builtin_offsetof(struct127,x_position)==20 ?1:-1];
s32 D_800A18C0[3], D_800A18D8[2];
f32 D_800A18CC[3], D_800A18E0[2];
static struct127 actor;
static f32 *origin;
static int mode,step,via;
static s32 channel,context;
static const u32 *test;
static const u32 *cursor,*limit;
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static u32 take(void){check(cursor<limit);return *cursor++;}
static void bytes(const void *p,int n){for(int i=0;i<n;i++)check(take()==((const u8 *)p)[i]);}
static f32 real(u32 b){union {u32 u;f32 f;}a={b};return a.f;}
static void update(f32 *v){
    check(v==origin);
    if(mode&1){v[0]=-15.25f+step+via;v[1]=-52.875f;v[2]=618.5f;}
}
static void chan(int c,s32 ctx){check(channel==c && context==ctx);}
static void params(f32 a,f32 b,f32 d){check(a==506 && b==1013 && d==real(0x3a8163d3));}
void func_151D5404(f32 *p,f32 a,f32 b,f32 d,s32 x,s32 y,u8 c,s32 ctx){
    check(step++==0 && x==15 && y==20);
    check(p[0]==actor.x_position && p[1]==actor.y_position+20 && p[2]==actor.z_position);
    chan(c,ctx);params(a,b,d);origin=p;update(p);
    if(mode&2){actor.xz_scale=-5;actor.y_scale=57;}
}
void func_151D5334(f32 *p,f32 a,f32 b,f32 d,s32 n,u8 c,s32 ctx){
    check(step++==1 && n==5);chan(c,ctx);params(a,b,d);update(p);
}
void func_151D5514(f32 *p,u8 c,s32 ctx){check(step++==2);chan(c,ctx);update(p);}
s32 func_150ADA20(void){
    check(step==3||step==7);return (s32)test[++step==4?12:13];
}
u16 func_10010F88(s32 id,u16 vol,s16 a,u8 b,s32 d,s16 x,s16 y,s16 z,s16 lo,s16 hi){
    check(step++==4 && id==(s32)test[15] && vol==32767 && !a && !b && !d && lo==4000 && hi==6000);
    check(x==(s32)test[16] && y==(s32)test[17] && z==(s32)test[18]);return 0;
}
void func_151D3FF4(f32 *p,u8 c,s32 ctx){check(step++==5);chan(c,ctx);update(p);}
f32 func_150ADA68(void){check(step++==6);return real(test[14]);}
u8 *func_151541B8(f32 *p,f32 a,f32 b,f32 d,f32 e,u8 c,s32 ctx){
    check(step++==8 && a==real(test[19]) && b==real(0x3fd20c49) && d==real(test[20]) && e==0);
    chan(c,ctx);update(p);return 0;
}
void func_1515080C(ExtendedPointConfiguration161520 *p,s32 *a,f32 *b,s32 n,PointModifier161520 *m,
    s32 size,u8 kind,u8 flag,s8 variant,void *g,f32 radius,u8 x,u8 y,u8 c,s32 ctx){
    check(step++==9 && a==D_800A18C0 && b==D_800A18CC && n==3 && !m && !size && !kind && flag==1);
    check(variant==-1 && !g && radius==0 && !x && !y);chan(c,ctx);bytes(p,65);
}
void func_15152190(BurstConfiguration15152190 *p,s32 *a,f32 *b,s32 n,f32 r,u8 m,u8 c,s32 ctx){
    check(step++==10 && a==D_800A18D8 && b==D_800A18E0 && n==2 && r==0 && !m);
    chan(c,ctx);bytes(p,60);
}
void func_150F1D10(struct127 *,u8,s32);
static void one(const u32 *z){
    cursor=stream+z[0];limit=stream+z[1];step=0;mode=z[2];via=z[8];test=z;
    channel=z[3]&255;context=(s32)z[4];actor.xz_scale=real(z[5]);actor.y_scale=real(z[6]);
    actor.x_position=real(z[9]);actor.y_position=real(z[10]);actor.z_position=real(z[11]);
    func_150F1D10(z[7]?&actor:0,channel,context);
    check(cursor==limit && step==(z[7]?11:0));
}
__attribute__((force_align_arg_pointer)) void _start(void){
    for(unsigned i=0;i<sizeof(rows)/sizeof(rows[0]);i++)one(rows[i]);
    done(0);
}
'''
def swap(data,layout):
    assert len(data)==sum(layout)
    z=[];i=0
    for n in layout:z.extend(data[i:i+n][::-1]);i+=n
    return z
def vectors():
    out=[];rows=[];program=streams()[0]
    for row in cases():
        via,p,phase,mode,k=row
        if phase:continue
        a=run(program,row);m,_=fixture(p,k)
        at=len(out)
        if p:
            points,models,*trail=a.payloads
            layout=[4]*5+[2]*4+[4]*4+[2]*2
            out.extend(swap(points,layout+[4]*4+[1]))
            out.extend(swap(models,layout+[4]*3))
        extra=[read(m,p+i) if p else 0 for i in (20,24,28)]
        if p:
            calls=dict(a.calls)
            extra+=[a.first,a.second,bits(a.rf),calls[SOUND][0],*calls[SOUND][5:8],calls[BURST][1],calls[BURST][3]]
        else:extra.extend([0]*9)
        rows.append([at,len(out),mode,a.channel,a.ctx,read(m,p+332) if p else 0,read(m,p+336) if p else 0,int(bool(p)),int(via),*extra])
    return out,rows
def main():
    dest=O/'native-v16.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text()
    body=(O/'candidate-v11.c').read_text()
    assert source.count(body.rstrip())==1 and json.loads((O/'qualification-v31.json').read_bytes())['passed']
    out,rows=vectors()
    assert set(map(len,rows))=={21}
    seq=lambda values:','.join('0x%xU'%U(v)for v in values)
    data='static const u32 stream[]={'+seq(out)+'};\nstatic const u32 rows[][21]={\n'+''.join('{'+seq(r)+'},\n' for r in rows)+'};\n'
    for i,k in enumerate(range(0x18fc,0x191c,4)):
        data+='f32 D_800A%04X = %sF;\n'%(k,struct.unpack_from('>f',CONSTS,k-0x18c0)[0].hex())
    (N/'driver.c').write_text(H+body[:body.index('/* Raise the effect')]+data+D)
    controls={'positive':None,'actor':('if (actor == NULL) return;', 'if (actor == NULL || context == 1) return;'),
        'capture':('actor->xz_scale + actor->y_scale','actor->xz_scale + actor->xz_scale'),
        'points':('points.identity = 12','points.identity = 11'),'radius':('% 56U','% 57U'),
        'models':('models.angleRange = 255','models.angleRange = 254'),'height':('y_position + 20.0f','y_position + 22.0f'),
        'sound':('0x2B6','0x2B7'),'channel':('func_151D3FF4(origin.v, channel','func_151D3FF4(origin.v, channel ^ 1'),
        'factor':('randomScale * 4.0f','randomScale * 5.0f'),'context':('15, 20, channel, context','15, 20, channel, context ^ 1')}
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
    report=dict(passed=True,vectors=len(rows),controlled_providers=10,positive_entries=len(rows)*3,actual_C_callers=0,effective_C_controls=len(results)-3,strict_aliasing=True,UBSan_trap=True,SDK32=True,profiles=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
