"""SDK32 test of initialized payloads and the word-ABI provider boundary."""
from tools.tests.game_actor_effect_bursts_150be494_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v25'
H='#include <ultra64.h>\n'
D=r'''
typedef char Layout[sizeof(HeightResult71820)==36 && sizeof(AngularTrailInput)==8 &&
    sizeof(LocalizedTrailInput)==68 && sizeof(ExtendedPointConfiguration161520)==68 &&
    sizeof(BurstConfiguration15152190)==60 && __builtin_offsetof(struct127,xz_scale)==332 &&
    __builtin_offsetof(struct127,y_scale)==336?1:-1];
s32 D_800A0010[10], D_800A0060[1];
f32 D_800A0038[10], D_800A0064[1];
static struct127 actor;
static struct17 *origin;
static int mode,step;
static s32 channel,context;
static HeightResult71820 *surface;
static void *angles,*trail;
static const u32 *cursor,*limit;
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static u32 take(void){check(cursor<limit);return *cursor++;}
static void bytes(const void *p,int n){for(int i=0;i<n;i++)check(take()==((const u8 *)p)[i]);}
static f32 real(u32 b){union {u32 u;f32 f;}a={b};return a.f;}
static void change(int n){
    if(mode&1){origin->unk0=-11+n;origin->unk4=15.75f;origin->unk8=19.25f;}
}
void func_1515C244(struct127 *p,struct17 *v,f32 *x,f32 *y){
    check(step++==0&&p==&actor&&x!=y);
    origin=v;v->unk0=32.75f;v->unk4=-120.25f;v->unk8=46.5f;*x=4;*y=3;
    if(mode&1){actor.xz_scale=123;actor.y_scale=-91;}
}
void func_1504715C(HeightResult71820 *r,HeightActor71820 *p){
    check(step++==1&&(void *)p==(void *)&actor);
    surface=r;
    for(int i=0;i<36;i++)((u8 *)r)[i]=i*41+13;
}
static void ground(void){
    for(int i=0;i<36;i++)check(((u8 *)surface)[i]==(u8)(i*41+13));
}
void func_1515080C(ExtendedPointConfiguration161520 *p,s32 *a,f32 *b,s32 n,PointModifier161520 *m,
    s32 size,u8 kind,u8 flag,s8 variant,void *g,f32 radius,u8 x,u8 y,u8 c,s32 ctx){
    check(step++==2 && a==D_800A0010 && b==D_800A0038 && n==10 && !m && !size && !kind && flag==1);
    check(variant==-1 && g==(void *)surface && radius==55 && !x && !y && c==channel && ctx==context);
    bytes(p,65);ground();change(1);
}
void func_15152190(BurstConfiguration15152190 *p,s32 *a,f32 *b,s32 n,f32 r,u8 m,u8 c,s32 ctx){
    check(step++==3 && a==D_800A0060 && b==D_800A0064 && n==1 && r==10 && !m && c==channel && ctx==context);
    bytes(p,60);change(2);
}
void func_15153F18(void *a,void *p,s32 g,s32 c,s32 ctx){
    check(step>=4 && step<=6 && g==(s32)surface && c==channel && ctx==context);
    if(step==4){angles=a;trail=p;}
    check(a==angles && p==trail);
    bytes(a,8);bytes(p,53);bytes((u8 *)p+56,12);ground();
    if(mode&2){
        int j=step-3;
        ((u8 *)a)[1]=0x21+j;((u8 *)p)[3]=0xb1+j;((u8 *)p)[64]=10+j;
    }
    step++;
}
void func_150BE494(struct127 *,u8,s32);
static void one(const u32 *z){
    cursor=stream+z[0];limit=stream+z[1];step=0;mode=z[2];
    channel=z[3]&255;context=(s32)z[4];actor.xz_scale=real(z[5]);actor.y_scale=real(z[6]);
    func_150BE494(z[7]?&actor:0,channel,context);
    check(cursor==limit && step==(z[7]?7:0));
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
    out=[];rows=[];program=struct.unpack_from('>238I', ROM, 0xeb944) if INSTALLED else streams()[0]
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
            for b in trail:out.extend(swap(b,[2]*4+[4]*9+[2]*8+[1,4,2,2,4]))
        rows.append([at,len(out),mode,a.channel,a.ctx,read(m,p+332) if p else 0,read(m,p+336) if p else 0,int(bool(p))])
    return out,rows
def main():
    dest=O/'native-v25.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text()
    body=(O/'candidate-v13.c').read_text()
    assert source.count(body.rstrip())==1 and json.loads((O/'qualification-v31.json').read_bytes())['passed']
    print(exercise(body, dest, N))

def exercise(body, dest, N):
    out,rows=vectors()
    assert set(map(len,rows))=={8}
    seq=lambda values:','.join('0x%xU'%U(v)for v in values)
    data='static const u32 stream[]={'+seq(out)+'};\nstatic const u32 rows[][8]={\n'+''.join('{'+seq(r)+'},\n' for r in rows)+'};\n'
    for i,k in enumerate(range(0x6c,0xa4,4)):
        data+='f32 D_800A%04X = %sF;\n'%(k,struct.unpack_from('>f',CONSTS,k-0x10)[0].hex())
    (N/'driver.c').write_text(H+body[:body.index('/* Emit the point')]+data+D)
    controls={'positive':None,'actor':('if (actor == NULL) return;', 'if (actor == NULL || context == 1) return;'),
        'capture':('actor->xz_scale + actor->y_scale','actor->xz_scale + actor->xz_scale'),
        'points':('points.identity = 11','points.identity = 12'),'radius':('55.0f','56.0f'),
        'models':('models.angleRange = 255','models.angleRange = 254'),'angle':('secondAngleBase = -43','secondAngleBase = -42'),
        'mode':('trail.modeRange = 100','trail.modeRange = 99'),'channel':('10.0f, 0, channel','10.0f, 0, channel ^ 1'),
        'second':('trail.selector = 2','trail.selector = 3'),'third':('trail.selector = 10','trail.selector = 11')}
    from concurrent.futures import ThreadPoolExecutor
    def run(pair):
        name,change=pair;results=[]
        f=N/(name+'.c')
        if change:assert body.count(change[0])==1
        f.write_text(H+(body.replace(*change)if change else body))
        for opt in ('-O0','-O2','-O3'):
            flags=native_command(opt)+(['-include','cbfd_function_names.h'] if INSTALLED else [])+['-fstrict-aliasing','-Werror=lto-type-mismatch','-fno-builtin']+(['-flto']if opt!='-O0'else[])
            exe=N/(name+opt+'.exe')
            q=subprocess.run(flags+[str(f),str(N/'driver.c'),'-o',str(exe)],cwd=R,capture_output=True,text=True)
            exe.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert not q.returncode and not(q.stdout or q.stderr),(name,opt,q.stderr[:950])
            q=subprocess.run([str(exe)],capture_output=True,timeout=10)
            assert q.returncode==(42 if change else 0),(name,opt,q.returncode)
            results.append([name,opt,q.returncode])
        return results
    with ThreadPoolExecutor(max_workers=3) as pool:results=[row for group in pool.map(run,controls.items()) for row in group]
    report=dict(passed=True,vectors=len(rows),full_word_trail_declaration=True,positive_entries=len(rows)*3,actual_C_callers=0,effective_C_controls=len(results)-3,strict_aliasing=True,UBSan_trap=True,SDK32=True,profiles=results,source_installed=INSTALLED,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':main()
