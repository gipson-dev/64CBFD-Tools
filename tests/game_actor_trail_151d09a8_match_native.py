"""SDK32 test of initialized payloads and the actor trail and its complete caller."""
from tools.tests.game_actor_trail_151d09a8_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v16'
H='#include <ultra64.h>\n#include "structs.h"\n'
old=(B/('conker/'+SOURCE)).read_text()
H+=old[old.index("typedef struct HeightResult71820"):old.index("} HeightResult71820;")+len("} HeightResult71820;")]+'\n'
H+='s32 func_150ADA20(void);\nf32 func_150ADA68(void);\n'
H+='typedef struct HeightActor71820 HeightActor71820;\nvoid func_1504715C(HeightResult71820 *, HeightActor71820 *);\nu8 *func_151CEAAC(u8 *, u8 *, u8, u8, s32);\n'
D=r'''
typedef char Layout[sizeof(HeightResult71820)==36 && sizeof(CachedVectorBasis17CAF0)==44 &&
    sizeof(EffectEmitterSettings1514FF44)==64 && sizeof(LocalizedTrailInput)==68 &&
    sizeof(TrailParticle151D09A8)==112 && __builtin_offsetof(TrailParticle151D09A8,velocity)==72 &&
    __builtin_offsetof(struct127,unk1D4)==468?1:-1];
static struct127 actor;
struct127 *D_800D154C=&actor;
struct17 D_800AAF84={0,-26,-20}, D_800AAF90={0,29,131};
PositionVector151D0F60 D_800A5480;
static u32 matrices[64];
static u32 outputs[10][44],linked[10];
static unsigned mode,step,index;
static u8 channel;
static s32 context;
static HeightResult71820 *ground;
static CachedVectorBasis17CAF0 *basis;
static const u32 *cursor,*limit;
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static u32 take(void){check(cursor<limit);return *cursor++;}
static void bytes(const void *p,int n){for(int i=0;i<n;i++)check(take()==((const u8 *)p)[i]);}
static f32 real(u32 b){union {u32 u;f32 f;}a={b};return a.f;}
static void at(int n){check(take()==(u32)n);step++;}

void func_15145EA4(struct17 **p,struct17 **o,u8 *m,s32 n){
    at(1);check(p[0]==&D_800AAF84 && p[1]==&D_800AAF90 && m==(u8 *)matrices+128 && n==2);
    for(int i=0;i<2;i++){
        o[i]->unk0=real(take());o[i]->unk4=real(take());o[i]->unk8=real(take());
    }
}
void func_1504715C(HeightResult71820 *p,HeightActor71820 *a){
    at(2);check((void *)a==&actor);ground=p;
    for(int i=0;i<36;i++)((u8 *)p)[i]=(u8)(41*i+13);
}
static void checkGround(s32 g,int changed){
    check(g==(s32)ground);
    for(int i=0;i<36;i++)check(((u8 *)ground)[i]==(u8)((41*i+13)^((changed && !i)?255:0)));
}
static void advance(int state,float radius){
    check(basis->flags==state && basis->radius==radius);
    basis->tangent.unk0=++basis->flags;
    basis->tangent.unk4=-7;basis->tangent.unk8=91;
    basis->radius=state==1?317:-23;
}
void func_1514FF44(CachedVectorBasis17CAF0 *b,EffectEmitterSettings1514FF44 *p,s32 g,u8 c,s32 ctx){
    at(3);check(c==channel && ctx==context);checkGround(g,0);
    basis=b;bytes((u8 *)b+4,40);
    bytes(p,38);bytes((u8 *)p+40,10);bytes((u8 *)p+52,5);bytes((u8 *)p+60,4);
    advance(0,750);((u8 *)ground)[0]^=255;
    D_800A5480.x=7;D_800A5480.y=-2;D_800A5480.z=0.5f;
}
void func_15153CCC(void *b,LocalizedTrailInput *p,s32 g,s32 c,s32 ctx){
    at(4);check(c==channel && ctx==context && b==basis);checkGround(g,1);advance(1,750);
    bytes(p,53);bytes((u8 *)p+56,12);
}
s32 func_1514F6E8(void *b){at(5);check(b==basis);advance(2,317);return mode!=0;}
s32 func_150ADA20(void){at(6);check(basis->radius==1000);return (s32)take();}
f32 func_150ADA68(void){at(7);return real(take());}
void func_1514F808(f32 *b,f32 scale,f32 *v){
    at(8);check(b==(f32 *)basis && basis->radius==1000 && scale==real(take()));
    v[0]=index+0.25f;v[1]=-(int)index-0.5f;v[2]=10+index;
}
void *func_15130280(void *p,u8 kind,void *extra,s32 size,u8 c,s32 ctx){
    at(9);check(index<10 && kind==1 && !extra && size==4 && c==channel && ctx==context);
    bytes(p,103);bytes((u8 *)p+104,2);bytes((u8 *)p+108,4);
    int i=index++;
    return take()?(void *)outputs[i]:0;
}
u8 *func_151CEAAC(u8 *owner,u8 *obj,u8 select,u8 c,s32 ctx){
    at(10);check(!owner && obj==(u8 *)outputs[index-1] && !select && c==channel && ctx==context);
    return take()?(u8 *)&linked[index-1]:0;
}
static void one(const u32 *z){
    cursor=stream+z[0];limit=stream+z[1];step=0;mode=z[2];index=0;
    channel=z[3]&255;context=(s32)z[4];
    actor.unk1D4=z[5]?(void *)matrices:0;
    D_800A5480.x=D_800A5480.y=D_800A5480.z=0;
    for(int i=0;i<10;i++)for(int j=0;j<44;j++)outputs[i][j]=0xaabbccdd;
    if(z[6])func_15071A34(0x23560001);
    else func_151D09A8(&actor,channel,context);
    check(cursor==limit && index==z[7] && step==z[8]);
    for(int i=0;i<10;i++)for(int j=0;j<44;j++){
        u32 expected=0xaabbccdd;
        if(j==42 && i<(int)index && (mode==3 || (mode==2 && i%2)))
            expected=i%3?(u32)&linked[i]:0;
        check(outputs[i][j]==expected);
    }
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
        a=run(program,row)
        at=len(out)
        rs=iter(a.rands);fs=iter(a.floats);payloads=iter(a.payloads);count=0
        for t,args in a.calls:
            if t==ENTRY:continue
            out.append([TRANSFORM,GROUND,EMIT,TRAIL,BASIS,RNG,RANDF,VELOCITY,ALLOC,ATTACH].index(t)+1)
            if t==TRANSFORM:out.extend(bits(x)for x in values(k))
            if t==EMIT:
                out.extend(swap(a.direction+EMPTY+EMPTY+struct.pack('>f',750),[4]*10))
                v=next(payloads)
                out.extend(swap(v[:38]+v[40:50]+v[52:57]+v[60:64],[4]*3+[2,2,4,4,2,2,4,4,1,1,4,4,1,1,4,1,4]))
            if t==TRAIL:
                v=next(payloads);out.extend(swap(v[:53]+v[56:68],[4]*9+[2]*8+[1,4,2,2,4]))
            if t==RNG:out.append(next(rs))
            if t==RANDF:out.append(bits(next(fs)))
            if t==VELOCITY:out.append(args[1])
            if t==ALLOC:
                v=next(payloads)
                out.extend(swap(v[:103]+v[104:106]+v[108:112],[4,4,2,2,4,4]+[1]*10+[2]*3+[4]*15+[1]*7+[2,4]))
                out.append(int(bool(outcome(mode,count))));count+=1
            if t==ATTACH:out.append(int(bool(attachment(count-1))))
        rows.append([at,len(out),mode,a.channel,a.ctx,int(bool(p)),via,count,len(a.calls)-via])
    return out,rows
def main():
    dest=O/'native-v16.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text()
    body=(O/'candidate-v11.c').read_text()
    assert source.count(body.rstrip())==1 and json.loads((O/'qualification-v31.json').read_bytes())['passed']
    out,rows=vectors()
    assert set(map(len,rows))=={9}
    seq=lambda values:','.join('0x%xU'%U(v)for v in values)
    data='static const u32 stream[]={'+seq(out)+'};\nstatic const u32 rows[][9]={\n'+''.join('{'+seq(r)+'},\n' for r in rows)+'};\n'
    caller=(B/'conker/src/game_981E0.c').read_text().split('void func_15071A34(',1)[1].split('\n}',1)[0]
    code='void func_151D09A8(struct127 *,u8,s32);\nextern struct127 *D_800D154C;\nvoid func_15071A34('+caller+'\n}\n'
    (N/'driver.c').write_text(H+body[:body.index('/* Transform two')]+code+data+D)
    controls={'positive':None,'matrix':('if (actor->unk1D4 == NULL) return;', 'if (actor->unk1D4 == NULL || context == 1) return;'),
        'matrix_offset':(' + 0x80, 2',' + 0x84, 2'),'direction':('direction.unk8 -=','direction.unk8 +='),
        'count':('% 6U + 5','% 6U + 4'),'rate':('1.34f','1.35f'),'scale':('0.823f','0.82f'),
        'lifetime':('% 11U + 40','% 11U + 42'),'link':('created + 0xA8,','created + 0xA4,'),
        'channel':('surface, channel & 255','surface, channel & 127'),'trail':('trail.selector = 2','trail.selector = 3'),
        'order':('0.049999997f','0.125f'),'emitter':('emitter.alphaBase = 155','emitter.alphaBase = 154')}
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
    report=dict(passed=True,vectors=len(rows),initialized_particle_bytes=109,positive_entries=len(rows)*3,actual_C_callers=1,through_caller=sum(z[6]for z in rows)*3,effective_C_controls=len(results)-3,strict_aliasing=True,UBSan_trap=True,SDK32=True,profiles=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
