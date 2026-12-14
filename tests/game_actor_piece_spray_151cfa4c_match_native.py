"""SDK32 test of initialized payloads and the piece, surface and spray boundaries."""
from tools.tests.game_actor_piece_spray_151cfa4c_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v34'
H='#include <ultra64.h>\n#include "structs.h"\n'
old=(B/('conker/'+SOURCE)).read_text()
H+=old[old.index("typedef struct HeightResult71820"):old.index("} HeightResult71820;")+len("} HeightResult71820;")]+'\n'
H+='s32 func_150ADA20(void);\nf32 func_150ADA68(void);\n'
D=r'''
typedef char Layout[sizeof(HeightResult71820)==36 && sizeof(ActorSpray151D22B0)==136 &&
    sizeof(EffectPiece151CFA4C)==124 && sizeof(SurfaceEffect15150D1C)==48 &&
    __builtin_offsetof(EffectPiece151CFA4C,owner)==108 &&
    __builtin_offsetof(struct127,unique_id)==59 && __builtin_offsetof(struct127,unk1D4)==468 &&
    __builtin_offsetof(struct127,xz_scale)==332 && __builtin_offsetof(struct127,y_scale)==336?1:-1];
f32 D_800AAEEC[7][3];
EffectResources151CFA4C D_800AAF40={{111,112,113,114,115,116,117}};
static struct127 actor;
static u32 matrices[32];
static unsigned mode,step,piece;
static u8 channel;
static s32 context;
static HeightResult71820 *ground;
static const u32 *cursor,*limit;
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static u32 take(void){check(cursor<limit);return *cursor++;}
static void bytes(const void *p,int n){for(int i=0;i<n;i++)check(take()==((const u8 *)p)[i]);}
static f32 real(u32 b){union {u32 u;f32 f;}a={b};return a.f;}
static void at(int n){check(take()==(u32)n);step++;}
void func_1503F404(void *matrix,f32 *a,f32 *b,f32 *c,f32 *d,f32 *e,f32 *f,f32 *g,f32 *h,f32 *j){
    at(1);check(matrix==matrices);
    *a=1;*b=2;*c=3;*d=4.25f;*e=-5.5f;*f=6.75f;*g=7;*h=8;*j=9;
    if(mode&2){actor.xz_scale=-8;actor.y_scale=5;actor.unique_id=61;actor.y_position=800;}
}
void func_15143134(f32 *p,f32 *o,u8 *m){
    at(2);check(piece<7 && p==D_800AAEEC[piece] && m==(u8 *)(matrices+((mode&1)?4*piece:0)));
    o[0]=piece+0.25f;o[1]=-(int)piece-0.5f;o[2]=10+piece;
    if(mode&1)actor.unk1D4=(void *)(matrices+4*(piece+1));
}
s32 func_150ADA20(void){at(3);return (s32)take();}
f32 func_150ADA68(void){at(4);return real(take());}
void func_15143794(s16 a,s16 b,f32 v,vertex *out){
    at(5);check((u32)a==take() && (u32)b==take() && v==real(take()));
    f32 vals[]={17+piece,0.25f-piece,0.125f};
    __builtin_memcpy(out,vals,12);
}
void *func_15132A4C(void *p,s32 a,s32 b,s32 d,u8 c,s32 ctx){
    EffectPiece151CFA4C *v=p;
    at(6);check(a==3 && b==255 && d==0 && c==channel && ctx==context && v->owner==&actor);
    bytes(p,89);bytes((u8 *)p+92,13);bytes((u8 *)p+106,1);bytes((u8 *)p+112,1);bytes((u8 *)p+114,4);
    piece++;return piece&1?p:0;
}
void func_15151A38(void *p,u8 c,s32 ctx){
    at(7);check(piece==7 && c==channel && ctx==context);
    bytes(p,59);bytes((u8 *)p+60,27);bytes((u8 *)p+88,38);bytes((u8 *)p+128,4);
}
void func_15150D1C(SurfaceEffect15150D1C *p,u8 c,s32 ctx){
    at(8);check(c==channel && ctx==context);bytes(p,45);
}
void func_1504715C(HeightResult71820 *p,HeightActor71820 *a){
    at(9);check((void *)a==&actor);ground=p;
    for(int i=0;i<36;i++)((u8 *)p)[i]=(u8)(41*i+13);
}
void func_151A9834(f32 *p,f32 y,f32 delta,HeightResult71820 *g,s32 n,u8 z,u8 *tag,u8 c,s32 ctx){
    at(10);bytes(p,12);check(y==real(take()) && (u32)n==take() && delta==200 && g==ground);
    check(z==0 && *tag==2 && c==channel && ctx==context);
    for(int i=0;i<36;i++)check(((u8 *)g)[i]==(u8)(41*i+13));
}
void func_151CFA4C(struct127 *,u8,s32);
static void one(const u32 *z){
    cursor=stream+z[0];limit=stream+z[1];step=0;mode=z[2];piece=0;
    channel=z[3]&255;context=(s32)z[4];actor.xz_scale=real(z[5]);actor.y_scale=real(z[6]);
    actor.unk1D4=z[7]?(void *)matrices:0;actor.unique_id=z[8];
    actor.x_position=real(z[9]);actor.y_position=real(z[10]);actor.z_position=real(z[11]);
    func_151CFA4C(&actor,channel,context);
    check(cursor==limit && step==(z[7]?76U:0U));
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
        if phase or (via==1 and mode==3):continue
        a=run(program,row);m,_,_=fixture(row)
        at=len(out)
        rs=iter(a.rands);fs=iter(a.floats);payloads=iter(a.payloads)
        for t,args in a.calls:
            if t==ENTRY:continue
            out.append([MATRIX_INFO,TRANSFORM,RNG,RANDF,VELOCITY,PIECE,SPRAY,SURFACE,GROUND,FINISH].index(t)+1)
            if t==RNG:out.append(next(rs))
            if t==RANDF:out.append(bits(next(fs)))
            if t==VELOCITY:out.extend(args[:3])
            if t==PIECE:
                v=next(payloads)
                out.extend(swap(v[:89]+v[92:105]+v[106:107]+v[112:113]+v[114:118],[4]*21+[2,2,1,4]+[1]*11+[2,2]))
            if t==SPRAY:out.extend(swap(next(payloads),[4]*9+[2]*10+[1]*3+[4]*6+[1]*3+[4]*9+[1]*2+[2]*2))
            if t==SURFACE:out.extend(swap(next(payloads),[4]*5+[2]*4+[4]*3+[2]*2+[1]))
            if t==FINISH:
                v=next(payloads);out.extend(swap(v[:12],[4]*3));out.extend(struct.unpack_from('>2I',v,12))
        rows.append([at,len(out),mode,a.channel,a.ctx,read(m,ACT+332),read(m,ACT+336),int(bool(p)),m[ACT+59],*[read(m,ACT+off)for off in(20,24,28)]])
    return out,rows
def main():
    dest=O/'native-v16.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text()
    body=(O/'candidate-v11.c').read_text()
    assert source.count(body.rstrip())==1 and json.loads((O/'qualification-v31.json').read_bytes())['passed']
    out,rows=vectors()
    assert set(map(len,rows))=={12}
    seq=lambda values:','.join('0x%xU'%U(v)for v in values)
    data='static const u32 stream[]={'+seq(out)+'};\nstatic const u32 rows[][12]={\n'+''.join('{'+seq(r)+'},\n' for r in rows)+'};\n'
    (N/'driver.c').write_text(H+body[:body.index('/* Emit seven')]+data+D)
    controls={'positive':None,'matrix':('if (actor->unk1D4 == NULL) return;', 'if (actor->unk1D4 == NULL || context == 1) return;'),
        'capture':('actor->xz_scale + actor->y_scale','actor->xz_scale + actor->xz_scale'),
        'pieces':('i < 7','i < 6'),'pitch':('pitchDraw % 25U','pitchDraw % 24U'),
        'spin':('piece.rateX = func_150ADA68() * 19.752f','piece.rateX = func_150ADA68() * 19.75f'),
        'lifetime':('% 101U + 100','% 101U + 101'),'angle':('pitchBase = -64','pitchBase = -49'),
        'mode':('spray.mode = 1','spray.mode = 2'),'channel':('&surface, channel','&surface, channel ^ 1'),
        'tag':('tag = 2','tag = 1'),'render':('0x220005','0x220004'),
        'order':('pitchDraw = (u32)func_150ADA20();','pitchDraw = (u32)func_150ADA68();')}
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
