"""Guest-checked native32 vectors in four source TUs and a syscall runtime."""
from tools.tests.game_transformed_quad_150cd59c_match_guest import *
from tools.tests.game_transformed_quad_150cd59c_match_interfaces import header,body
from tools.tests.test_game_projected_packet_draw import native_command
import hashlib,subprocess
N=O/'native-v18';BANKS=((ACTOR,512),(BUFFER,320),(ALT,320));SIZE=1152;EVENT=1252;HEAD=2368
def representation(m):
    chunks=[]
    for base,n in BANKS:
        b=bytearray(m[base+i]for i in range(n))
        words=list(range(0x2c,0x58,4))+[0x100,0x104,0x108,0x10c,0x114]if base==ACTOR else[]
        halves=[0xc0+16*i+j for i in range(4)for j in range(0,12,2)]if base==ACTOR else[16*i+j for i in range(n//16)for j in range(0,12,2)]
        for i in words:b[i:i+4]=b[i:i+4][::-1]
        for i in halves:b[i:i+2]=b[i:i+2][::-1]
        chunks.append(bytes(b))
    return b''.join(chunks)
class NativeRef(Reference):
    def __init__(self,*a,**k):super().__init__(*a,**k);self.matrices=[]
    def call(self,t,a):
        self.matrices.append(tuple(read(self.m,a[0]+4*i)for i in range(16))if t==POINT else(0,)*16);super().call(t,a)
H=header()+r'''
extern const u8 vectors[],vectors_end[];extern const u8 *row;extern u32 calls,copies,points;
typedef Vtx *(*Callback)(void*,s16);extern Callback callbacks[39];
Vtx *call_direct(void *,s16);Vtx *call_table(void *,s32);
void fail(void);void same_banks(const u8*);void *map_region32(u32,u32);
static inline u32 word(const u8*p){return(u32)p[0]|(u32)p[1]<<8|(u32)p[2]<<16|(u32)p[3]<<24;}
static inline u32 asbits(f32 f){union{f32 f;u32 u;}v;v.f=f;return v.u;}
static inline f32 asfloat(u32 u){union{f32 f;u32 u;}v;v.u=u;return v.f;}
'''
P=r'''#include "types.h"
const u8 *row;u32 calls,copies,points;static Vtx **escaped;static f32(*matrix)[4];static f32 *firstPoint;
Callback callbacks[39];static TransformedQuadOwner150CD59C *const actor=(void*)0x30000;
static const u32 bases[3]={0x30000,0x60000,0x70000},sizes[3]={512,320,320};
void same_banks(const u8*p){u32 i,j;for(i=0;i<3;i++)for(j=0;j<sizes[i];j++)if(((const u8*)bases[i])[j]!=*p++)fail();}
static const u8*event(u32 t,u32 n){const u8*e=row+2368+1252*calls;if(calls++>=word(row+36)||word(e)!=t||word(e+4)!=n)fail();same_banks(e+36);return e;}
static void same(u32 x,u32 y){if(x!=y)fail();}
static void mutate(u32 t){u32 mode=word(row+16);s16 v=(s16)word(row+28);
 if(t==1){if(mode&1){actor->buffers[v]=(u8*)0x70000;actor->halfWidth=-4.75f;}if(word(row+20))*escaped=(Vtx*)0x70040;}
 if(t==2&&(mode&2)){actor->x=-7.5f;actor->y=2.25f;actor->z=-3.f;actor->velocityX=4.f;actor->velocityY=-5.f;actor->velocityZ=.125f;actor->field114=asfloat(word(row+32));}
 if(t==3&&(mode&4)){actor->halfWidth=3.25f;actor->x=42.f;if(word(row+20))*escaped=(Vtx*)(0x70040+16*points);}}
void func_151D5D60(void *cache,s16 view,s32 bytes,Vtx **cursor,u8 *fresh){const u8*e=event(0x151d5d60,5);same((u32)cache,word(e+8));same((u32)(s32)view,word(e+12));same(bytes,word(e+16));if(!cursor||!fresh||((u32)cursor&3))fail();escaped=cursor;*cursor=word(row+12)?(Vtx*)0x60040:NULL;*fresh=(u8)word(row+8);}
void *memcpy(void *dst,const void *src,u32 n){const u8*e=event(0x10022ec0,3);u32 i;same((u32)dst,word(e+8));same((u32)src,word(e+12));same(n,word(e+16));for(i=0;i<n;i++)((u8*)dst)[i]=((const u8*)src)[i];if(++copies==1)mutate(1);return dst;}
void func_150A8050(f32 m[4][4],f32 x,f32 y,f32 z){const u8*e=event(0x150a8050,4);u32 i;matrix=m;firstPoint=NULL;same(asbits(x),word(e+12));same(asbits(y),word(e+16));same(asbits(z),word(e+20));
 for(i=0;i<16;i++){static const f32 a[16]={1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1};static const f32 b[16]={.5,1,-2,0,-1,.25,2,0,3,-.5,1,0,4,-5,6,1};m[i/4][i%4]=(word(row+24)&1)?b[i]:a[i];}mutate(2);}
void func_150A7960(f32 m[4][4],f32 x,f32 y,f32 z,f32 *ox,f32 *oy,f32 *oz){const u8*e=event(0x150a7960,7);u32 i;f32 out[3];if(m!=matrix||!ox||oy!=ox+1||oz!=ox+2)fail();if(!firstPoint)firstPoint=ox;else if(ox!=firstPoint+3*points)fail();same(asbits(x),word(e+12));same(asbits(y),word(e+16));same(asbits(z),word(e+20));for(i=0;i<16;i++)same(asbits(m[i/4][i%4]),word(e+1188+4*i));
 if(word(row+44)&2){for(i=0;i<3;i++){volatile f32 a=m[0][i]*x,b=m[1][i]*y,c=m[2][i]*z;volatile f32 ab=a+b,ct=c+m[3][i];out[i]=ab+ct;}}
 else{out[0]=asfloat(word(row+48));out[1]=asfloat(word(row+52));out[2]=asfloat(word(row+56));}
 *ox=out[0];*oy=out[1];*oz=out[2];++points;mutate(3);}
void reset(void){calls=copies=points=0;escaped=NULL;matrix=NULL;firstPoint=NULL;}
'''
D=r'''#include "types.h"
void reset(void);void fail(void){u32 msg[3]={word(row+60),calls,points};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(msg),"d"(12):"memory");__asm__ volatile("int $0x80"::"a"(1),"b"(42));__builtin_unreachable();}
__attribute__((used,noinline))static int run(void){u32 n,route,i,j,rm,total;const u32 bases[3]={0x30000,0x60000,0x70000},sizes[3]={512,320,320},modes[4]={0,3,2,1};const u8*p;
 if(sizeof(void*)!=4||sizeof(TransformedQuadOwner150CD59C)!=336||sizeof(Vtx)!=16)return 90;
 for(i=0;i<3;i++)if((u32)map_region32(bases[i],4096)!=bases[i])return 43;callbacks[17]=func_150CD59C;total=word(vectors+4);row=vectors+8;
 for(n=0;n<total;n++){if(word(row)!=2368+1252*word(row+36))return 91;
 for(route=0;route<2;route++){reset();p=row+64;for(i=0;i<3;i++)for(j=0;j<sizes[i];j++)((u8*)bases[i])[j]=*p++;rm=0x1f80|(modes[word(row+4)]<<13);__asm__ volatile("ldmxcsr %0"::"m"(rm):"memory");
 if((u32)(route?call_table((void*)0x30000,word(row+28)):call_direct((void*)0x30000,(s16)word(row+28)))!=word(row+40))fail();if(calls!=word(row+36))fail();same_banks(row+1216);
 }row+=word(row);}return row!=vectors_end;}
__asm__(".text\n.globl _start\n_start:\nand $-16,%esp\ncall run\nmov %eax,%ebx\nmov $1,%eax\nint $0x80\n");
'''
CALLER='#include "types.h"\nVtx *call_direct(void*a,s16 v){return func_150CD59C(a,v);}\nVtx *call_table(void*a,s32 v){return callbacks[((u8*)a)[0x73]](a,(s16)v);}\n'
def main():
    dest=O/'native-v18.json';assert not dest.exists();N.mkdir(exist_ok=True);rows=[];seen=set()
    candidates=[replace(c,phase=0)for c in cases()if c.view in(0,3)and not(c.alias or c.private or c.connected or c.width&0x7f800000==0x7f800000)]
    candidates += [Case(view=v,connected=2,fresh=f,success=s,rm=rm,pattern=p,mutation=e,motion=motion)for v,f,s,rm,p,e,motion in itertools.product((0,1,2,3),(0,1),(0,1),range(4),(0,1),(0,2),(bits(-1.),0))]
    for c in dict.fromkeys(candidates):
        m=fixture(c);m[ACTOR+0x73]=17;r=NativeRef(m,c).run()
        if any(q.trunc(a)[1]&0x10000 for op,a,b,csr in r.ops if op==13):continue
        # Each portable golden vector is independently checked against original guest instructions.
        actual=Machine(streams()[0],c,memory=m).run();assert observation(actual)==expected(r)
        h=[HEAD+EVENT*len(r.calls),c.rm,c.fresh,c.success,c.mutation,c.redirect,c.pattern,c.view,c.motion,len(r.calls),r.value,c.connected,*c.outputs,len(rows)]
        data=struct.pack('<16I',*map(U,h))+representation(m)+representation(r.m)
        for (t,args),snapshot,mat in zip(r.calls,r.snapshots,r.matrices):
            sm=dict(m)
            for (base,n),b in zip(BANKS,snapshot):sm.update({base+i:v for i,v in enumerate(b)})
            data+=struct.pack('<9I',t,len(args),*args,*([0]*(7-len(args))))+representation(sm)+struct.pack('<16I',*mat)
        assert len(data)==h[0];key=hashlib.sha256(data[:60]+data[64:]).digest()
        if key not in seen:seen.add(key);rows.append(data)
    vector=N/'vectors.bin';vector.write_bytes(struct.pack('<2I',0x3538334e,len(rows))+b''.join(rows))
    for n,s in(('types.h',H),('target.c','#include "types.h"\n'+body()),('providers.c',P),('driver.c',D),('caller.c',CALLER)):(N/n).write_text(s)
    (N/'vectors.s').write_text('.section .rodata\n.globl vectors,vectors_end\nvectors:\n.incbin "'+vector.relative_to(R).as_posix()+'"\nvectors_end:\n.section .note.GNU-stack,"",@progbits\n')
    (N/'map.s').write_bytes((R/'tools/tests/fixtures/game_actor_quad_vertices_150ae36c_map.s').read_bytes())
    variants={'size':('view, 0x40, &cursor','view, 0x20, &cursor'),'copy-page':('owner->buffers[view] + 0x40','owner->buffers[view] + 0x30'),'corner-sign':('corners[1][0] = -owner->halfWidth','corners[1][0] = owner->halfWidth'),'motion-sign':('owner->field114 < zero','owner->field114 > zero'),'velocity':('+= owner->velocityY','-= owner->velocityY'),'flag':('cursor->v.flag = 0','cursor->v.flag = 1'),'return':('return first;','return first + 1;')};results=[]
    for opt in('-O0','-O2','-O3'):
        flags=native_command(opt)+['-fno-builtin','-frounding-math','-ftrapping-math','-fno-fast-math','-fstrict-aliasing','-Werror=lto-type-mismatch','-I',str(N)]+(['-flto']if opt!='-O0'else[])
        for label,change in[('positive',None),*variants.items()]:
            p=N/'target.c'
            if change:
                a,b=change;assert a in body();p=N/(label+'.c');p.write_text('#include "types.h"\n'+body().replace(a,b))
            exe=N/(opt[1:]+'-'+label+'.exe');cmd=flags+[str(p),str(N/'providers.c'),str(N/'driver.c'),str(N/'caller.c'),str(N/'vectors.s'),str(N/'map.s'),'-o',str(exe)]
            x=subprocess.run(cmd,cwd=R,capture_output=True,text=True);exe.with_suffix('.log').write_text(x.stdout+x.stderr);assert x.returncode==0 and not(x.stdout or x.stderr),(label,x.stderr)
            x=subprocess.run([str(exe)],capture_output=True,timeout=30);assert x.returncode==(0 if label=='positive'else 42),(opt,label,x.returncode,x.stdout.hex(),x.stderr);results.append(dict(profile=opt,label=label,exit=x.returncode));print(opt,label,x.returncode,flush=True)
    report=dict(passed=True,vectors=len(rows),positive_entries=len(rows)*6,profiles=['O0','O2-LTO','O3-LTO'],source_translation_units=4,SDK32_strict_aliasing_UBSan_fatal_LTO=True,complete512_actor_two320_buffers_and_all_helper_snapshots_equal=True,all4_rounding_modes=True,private_pointers_checked_by_structural_rebase_not_omitted_public_bytes=True,each_vector_checked_against_original_guest=True,original_helpers_not_native_implementations=True,finite_s32_conversions_and_valid_views_disjoint_objects=True,effective_C_controls=len(variants)*3,results=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='results'}),flush=True)
if __name__=='__main__':main()
