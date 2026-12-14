"""SDK32 test of initialized payloads and the sound, surface and spray boundaries."""
from tools.tests.game_actor_sound_spray_151d22b0_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v16'
H='#include <ultra64.h>\n#include "structs.h"\n'
old=(B/('conker/'+SOURCE)).read_text()
H+=old[old.index("typedef struct HeightResult71820"):old.index("} HeightResult71820;")+len("} HeightResult71820;")]+'\n'
D=r'''
typedef char Layout[sizeof(HeightResult71820)==36 && sizeof(ActorSpray151D22B0)==136 &&
    __builtin_offsetof(ActorSpray151D22B0,field84)==132 && sizeof(ExtendedPointConfiguration161520)==68 &&
    sizeof(BurstConfiguration15152190)==60 && __builtin_offsetof(struct127,xz_scale)==332 &&
    __builtin_offsetof(struct127,y_scale)==336?1:-1];
s32 D_800AB0B0[12], D_800AB110[1];
f32 D_800AB0E0[12], D_800AB114[1];
static struct127 actor;
static struct17 *origin;
static int mode,step;
static s32 channel,context;
static HeightResult71820 *surface;
static const u32 *cursor,*limit;
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static u32 take(void){check(cursor<limit);return *cursor++;}
static void bytes(const void *p,int n){for(int i=0;i<n;i++)check(take()==((const u8 *)p)[i]);}
static f32 real(u32 b){union {u32 u;f32 f;}a={b};return a.f;}
static void change(int n){
    if(mode&1){origin->unk0=-11+n;origin->unk4=15.75f;origin->unk8=19.25f;}
}
s32 func_10010154(u16 n,void *a,u16 b,s16 c,u16 d){
    check(step++==0 && n==170 && a==&actor && b==32767 && c==1000 && d==3000);
    if(mode&2){actor.xz_scale=50;actor.y_scale=2;}
    return -1;
}
void func_10010A3C(struct127 *a){
    check(step++==1 && a==&actor);
    if(mode&2){actor.xz_scale=-16;actor.y_scale=2;}
}
void func_1515C244(struct127 *p,struct17 *v,f32 *x,f32 *y){
    check(step++==2&&p==&actor&&x!=y);
    origin=v;v->unk0=32.75f;v->unk4=-120.25f;v->unk8=46.5f;*x=4;*y=3;
    if(mode&1){actor.xz_scale=123;actor.y_scale=-91;}
}
void func_1504715C(HeightResult71820 *r,HeightActor71820 *p){
    check(step++==3&&(void *)p==(void *)&actor);
    surface=r;
    for(int i=0;i<36;i++)((u8 *)r)[i]=i*41+13;
}
static void ground(void){
    for(int i=0;i<36;i++)check(((u8 *)surface)[i]==(u8)(i*41+13));
}
void func_1515080C(ExtendedPointConfiguration161520 *p,s32 *a,f32 *b,s32 n,PointModifier161520 *m,
    s32 size,u8 kind,u8 flag,s8 variant,void *g,f32 radius,u8 x,u8 y,u8 c,s32 ctx){
    check(step++==4 && a==D_800AB0B0 && b==D_800AB0E0 && n==12 && !m && !size && !kind && flag==1);
    check(variant==-1 && g==(void *)surface && radius==20 && !x && !y && c==channel && ctx==context);
    bytes(p,65);ground();change(1);
}
void func_15152190(BurstConfiguration15152190 *p,s32 *a,f32 *b,s32 n,f32 r,u8 m,u8 c,s32 ctx){
    check(step++==5 && a==D_800AB110 && b==D_800AB114 && n==1 && r==0 && !m && c==channel && ctx==context);
    bytes(p,60);change(2);
}
void func_15151A38(void *p,u8 c,s32 ctx){
    check(step++==6 && c==channel && ctx==context);
    bytes(p,59);bytes((u8 *)p+60,27);bytes((u8 *)p+88,38);bytes((u8 *)p+128,4);
}
void func_151D22B0(struct127 *,u8,s32);
static void one(const u32 *z){
    cursor=stream+z[0];limit=stream+z[1];step=0;mode=z[2];
    channel=z[3]&255;context=(s32)z[4];actor.xz_scale=real(z[5]);actor.y_scale=real(z[6]);
    func_151D22B0(z[7]?&actor:0,channel,context);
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
    out=[];rows=[];program=streams()[0]
    for row in cases():
        via,p,phase,mode,k=row
        if phase:continue
        a=run(program,row);m,_=fixture(p,k)
        at=len(out)
        if p:
            points,models,spray=a.payloads
            layout=[4]*5+[2]*4+[4]*4+[2]*2
            out.extend(swap(points,layout+[4]*4+[1]))
            out.extend(swap(models,layout+[4]*3))
            out.extend(swap(spray,[4]*9+[2]*10+[1]*3+[4]*6+[1]*3+[4]*9+[1]*2+[2]*2))
        rows.append([at,len(out),mode,a.channel,a.ctx,read(m,p+332) if p else 0,read(m,p+336) if p else 0,int(bool(p))])
    return out,rows
def main():
    dest=O/'native-v16.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text()
    body=(O/'candidate-v11.c').read_text()
    assert source.count(body.rstrip())==1 and json.loads((O/'qualification-v31.json').read_bytes())['passed']
    out,rows=vectors()
    assert set(map(len,rows))=={8}
    seq=lambda values:','.join('0x%xU'%U(v)for v in values)
    data='static const u32 stream[]={'+seq(out)+'};\nstatic const u32 rows[][8]={\n'+''.join('{'+seq(r)+'},\n' for r in rows)+'};\n'
    for i,k in enumerate(range(0xb118,0xb140,4)):
        data+='f32 D_800A%04X = %sF;\n'%(k,struct.unpack_from('>f',CONSTS,k-0xb0b0)[0].hex())
    (N/'driver.c').write_text(H+body[:body.index('/* Submit the actor')]+data+D)
    controls={'positive':None,'actor':('if (actor == NULL) return;', 'if (actor == NULL || context == 1) return;'),
        'capture':('actor->xz_scale + actor->y_scale','actor->xz_scale + actor->xz_scale'),
        'points':('points.identity = 11','points.identity = 12'),'radius':('&ground, 20.0f','&ground, 21.0f'),
        'models':('models.angleRange = 255','models.angleRange = 254'),'angle':('pitchBase = -50','pitchBase = -49'),
        'mode':('spray.mode = 1','spray.mode = 2'),'channel':('0.0f, 0, channel','0.0f, 0, channel ^ 1'),
        'play':('0xAA, actor','0xA9, actor'),'render':('0x220005','0x220004')}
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
    report=dict(passed=True,vectors=len(rows),initialized_spray_bytes=128,positive_entries=len(rows)*3,actual_C_callers=0,effective_C_controls=len(results)-3,strict_aliasing=True,UBSan_trap=True,SDK32=True,profiles=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
