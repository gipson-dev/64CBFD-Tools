"""Replay original callback traces with separate freestanding SDK32 C translation units."""
from tools.tests.game_effect_rectangle_15154d80_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
N=O/'native-v37'
H='#include <ultra64.h>\n'
D=r'''
typedef char Layout[sizeof(RectEffect15154D80)==104 && sizeof(RectViewport15154D80)==384 &&
                   sizeof(GameTextureSource)==12 && sizeof(Gfx)==8 ? 1:-1];
static RectEffect15154D80 node;
static RectViewport15154D80 views[5];
s32 D_80082FA4;
RectViewport15154D80 *D_800BE628;
u8 D_800C35EA;
GameTextureSource D_80090B60[256];
u32 D_800D2C9C=0x400000,D_800A4AC8[8][2];
static const u32 *cursor,*limit;
static Gfx buf[20];
static int dirty,mutate,active,progress;
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static u32 take(void){check(cursor<limit);return *cursor++;}
static void want(u32 x){check(take()==x);}
static f32 real(u32 b){union {u32 u;f32 f;}a={b};return a.f;}
static void syncByte(u8 *p){check(*p==dirty);*p=dirty=0;}
static void begin(u32 id,Gfx *p){want(id);want((p-buf)*8);}
static Gfx *advance(void){return &buf[take()/8];}
s32 func_15181CC8(s32 v){want(0x15181cc8);want(v);return active;}
s32 func_1517EF00(s32 v){want(0x1517ef00);want(v);return progress;}
Gfx *func_15142E24(Gfx *p,GameTextureSource *r,s32 a,s32 b,s32 c,s32 d,s32 e,u8 k,u8 *m,u8 *s,s32 f){
    begin(0x15142e24,p);want((r-D_80090B60)*12);want(a);want(b);want(c);want(d);want(e);want(k);
    check(!m);syncByte(s);want(f);return advance();
}
Gfx *func_15142B7C(Gfx *p,u32 a,u32 b){begin(0x15142b7c,p);want(a);want(b);return advance();}
#define COLOR_ARGS s16 *a,s16 *b,s16 *c,s16 *d,u8 r,u8 g,u8 h,u8 i,u8 j,u8 k,u8 l,u8 m,u8 n,s32 mode
static void colors(COLOR_ARGS){
    want(r);want(g);want(h);want(i);want(j);want(k);want(l);want(m);want(n);want(mode);
    *a=take();*b=take();*c=take();*d=take();
}
void func_151441A4(COLOR_ARGS){want(0x151441a4);colors(a,b,c,d,r,g,h,i,j,k,l,m,n,mode);}
void func_151442FC(COLOR_ARGS){want(0x151442fc);colors(a,b,c,d,r,g,h,i,j,k,l,m,n,mode);}
Gfx *func_15142C10(Gfx *p,s32 a,s32 b,s32 c,s32 d,u8 *s){
    begin(0x15142c10,p);want(a);want(b);want(c);want(d);syncByte(s);return advance();
}
Gfx *func_15142CF0(Gfx *p,s32 a,s32 b,s32 c,s32 d,s32 e,s32 f,u8 *s){
    begin(0x15142cf0,p);want(a);want(b);want(c);want(d);want(e);want(f);syncByte(s);return advance();
}
Gfx *func_1513F4E4(Gfx *p,u8 a,u8 *s){begin(0x1513f4e4,p);want(a);syncByte(s);return advance();}
Gfx *func_15142FBC(Gfx *p,u32 a,u32 b,u8 *s){
    begin(0x15142fbc,p);want(a);want(b);syncByte(s);
    if(mutate){
        D_800BE628=views+1;node.x=6.75f;node.texture=23;
        D_80090B60[23].unk6=27;D_80090B60[23].unk8=45;
    }
    return advance();
}
Gfx *func_15154D80(Gfx *,void *,s16);
static void one(const u32 *z){
    cursor=stream+z[0];limit=stream+z[1];dirty=1;mutate=z[2];active=z[3];progress=z[4];D_800C35EA=z[5];
    D_800BE628=views;D_80082FA4=z[6];
    for(int j=0;j<104;j++)((u8 *)&node)[j]=z[14+j];
    RectViewport15154D80 *v=views+D_80082FA4;
    v->scaleX=real(z[7]);v->scaleY=real(z[8]);v->centerX=real(z[9]);v->centerY=real(z[10]);
    D_80090B60[node.texture].unk6=z[11];D_80090B60[node.texture].unk8=z[12];
    D_800A4AC8[node.renderIndex][0]=0x1122;D_800A4AC8[node.renderIndex][1]=0x80200004;
    for(int i=0;i<20;i++)buf[i].words.w0=buf[i].words.w1=0xcdcdcdcd;
    Gfx *end=func_15154D80(buf,&node,z[13]);want((end-buf)*8);
    for(int i=0;i<20;i++){want(buf[i].words.w0);want(buf[i].words.w1);}
    check(cursor==limit);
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
    out=[];rows=[]
    for c in cases():
        _,m=fixture(c);a=run(code,c);at=len(out)
        calls=a.calls[1:]
        for j,(t,args) in enumerate(calls):
            out.append(t)
            if t in (ACTIVE,TIME):out.extend(args)
            elif t in COLORS:out.extend([*args[4:],*COLORS[t]])
            else:
                out.append(args[0]-OUT)
                if t==BIND:out.extend([args[1]-TEX,*args[2:8],args[10]])
                elif t==GEO:out.extend(args[1:])
                else:out.extend(args[1:-1])
                nxt=next((v[0] for h,v in calls[j+1:] if h not in COLORS),a.r[2]-24)
                out.append(nxt-OUT)
        out.append(a.r[2]-OUT)
        out.extend(read(a.memory,OUT+4*k) for k in range(40))
        data=swap(bytes(m[NODE+i] for i in range(104)),[1]*16+[4]*4+[1]*4+[2]+[1]*14+[4]*4+[1]*4+[4]*2+[1]*8+[4]*4)
        rows.append([at,len(out),c.mutate,int(not(c.active&0x7fffffff)),c.progress,c.mode,(c.view+1)%4,*map(bits,c.values[4:8]),*c.dims,c.view,*data])
    return out,rows
def main():
    dest=O/'native-v37.json';assert not dest.exists();N.mkdir()
    source=(O/'selected-v29.c').read_text()
    body=(O/'candidate-v13.c').read_text()
    assert source.count(body.rstrip())==1
    out,rows=vectors()
    assert set(map(len,rows))=={118}
    seq=lambda values:','.join('0x%xU'%U(v)for v in values)
    data='static const u32 stream[]={'+seq(out)+'};\nstatic const u32 rows[][118]={\n'+''.join('{'+seq(r)+'},\n' for r in rows)+'};\n'
    (N/'driver.c').write_text(H+body[:body.index('/* Draw a view')]+data+D)
    controls={'positive':None,'view':('view != node','view == node'),'time':('> 200','>= 200'),'texture':('texture != 255','texture != 254'),
        'material':('node->material,','0,'),'flags':('G_TF_BILERP','G_TF_POINT'),'mode':('node->primitiveMode','node->environmentMode'),
        'extent':('xh - xl + 1.0f','xh - xl + 2.0f'),'scale':('height *= node->scaleY','height *= node->scaleX'),
        'flip':('node->flags & 2)','node->flags & 4)'),'offset':('t += node->offsetT','t += node->offsetS'),
        'clip':('(s32)xl,','(s32)xl + 1,'),'cursor':('    return output;\n}', '    return output + 1;\n}')}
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
    report=dict(passed=True,vectors=len(rows),registered_guest_vectors=len(rows),positive_entries=len(rows)*3,actual_C_callers=0,effective_C_controls=len(results)-3,strict_aliasing=True,UBSan_trap=True,SDK32=True,profiles=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
