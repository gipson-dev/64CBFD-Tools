"""SDK32 native source, complete public banks and observed padding transport.

Three descriptor and three payload padding bytes have no specified portable C
value. Capture those provider-observed bytes and verify their complete transport
into the output; do not manufacture deterministic C padding or omit output bytes.
"""
from tools.tests.game_attached_owner_effect_150f0bec_match_guest import *
from tools.tests.game_attached_owner_effect_150f0bec_match_interfaces import header,body
from tools.tests.test_game_projected_packet_draw import native_command
import hashlib,subprocess
N=O/'native-v19c';BANKS=((OWNER,4096),(OTHER,4096),(OUTPUT,512));SIZE=8704;HEAD=17552;EVENT=748
def descriptor(b):
    out=bytearray(b)
    for i in(0,4,12,16,*range(0x24,0x60,4),0x6c):out[i:i+4]=out[i:i+4][::-1]
    for i in(8,10,0x1e,0x20,0x22,0x68):out[i:i+2]=out[i:i+2][::-1]
    return bytes(out)
def payload_bytes(b):
    out=bytearray(b)
    for i in(0,8,12,16):out[i:i+4]=out[i:i+4][::-1]
    return bytes(out)
def actor(b):
    out=bytearray(b)
    for i in(0x14,0x18,0x1c):out[i:i+4]=out[i:i+4][::-1]
    return bytes(out)
def output_bytes(b,created=False,copied=False):
    out=bytearray(b)
    if created:out[0x10:0x80]=descriptor(out[0x10:0x80])
    if copied:out[0xa8:0xbc]=payload_bytes(out[0xa8:0xbc])
    return bytes(out)
def banks(m,created=False,copied=False):return actor(data(m,OWNER,4096))+actor(data(m,OTHER,4096))+output_bytes(data(m,OUTPUT,512),created,copied)
GADDRS=(VECTOR,VECTOR+4,VECTOR+8,0x800a1860,0x800a1864,0x800a1868,0x800a186c)
def globals_bytes(m):return b''.join(read(m,p).to_bytes(4,'little')for p in GADDRS)+data(m,SCALE,4)+data(m,SEED,8)
class NativeReference(Reference):
    def __init__(self,*a,**kw):super().__init__(*a,**kw);self.globals=[]
    def record(self,t,a):self.globals.append(globals_bytes(self.m));super().record(t,a)
H=header()+r'''
extern const u8 vectors[],vectors_end[];extern const u8 *row;extern u32 observed,ri,fi;
void fail(void);void reset(void);void compare_banks(const u8*);void compare_globals(const u8*);void load_globals(const u8*);
void *map_region32(u32,u32);void direct_call(struct127*);void table_call(struct127*);
static inline u32 word(const u8*p){return(u32)p[0]|(u32)p[1]<<8|(u32)p[2]<<16|(u32)p[3]<<24;}
static inline f32 number(u32 u){union{u32 u;f32 f;}v;v.u=u;return v.f;}
typedef char actual_owner_fits[(sizeof(void*)==4&&sizeof(struct127)<=4096)?1:-1];
'''
P=r'''#include "types.h"
const u8 *row;u32 observed,ri,fi;static u8 dp[3],pp[3];static u32 dk,pk;
static const u32 bases[3]={0x30000,0x50000,0x70000};
static const u32 ga[9]={0x800a5480,0x800a5484,0x800a5488,0x800a1860,0x800a1864,0x800a1868,0x800a186c,0x8009f740,0x800885b0};
static u32 dindex(u32 i){u32 j;const u32 words[20]={0,4,12,16,0x24,0x28,0x2c,0x30,0x34,0x38,0x3c,0x40,0x44,0x48,0x4c,0x50,0x54,0x58,0x5c,0x6c},halves[6]={8,10,0x1e,0x20,0x22,0x68};for(j=0;j<20;j++)if(i-words[j]<4)return words[j]+3-(i-words[j]);for(j=0;j<6;j++)if(i-halves[j]<2)return halves[j]+1-(i-halves[j]);return i;}
static u32 pindex(u32 i){u32 j;const u32 words[4]={0,8,12,16};for(j=0;j<4;j++)if(i-words[j]<4)return words[j]+3-(i-words[j]);return i;}
static void equal(u32 x,u32 y){if(x!=y)fail();}
void compare_globals(const u8*p){u32 i,j,k=0;for(i=0;i<9;i++)for(j=0;j<(i==8?8:4);j++)if(((u8*)ga[i])[j]!=p[k++])fail();}
void load_globals(const u8*p){u32 i,j,k=0;for(i=0;i<9;i++)for(j=0;j<(i==8?8:4);j++)((u8*)ga[i])[j]=p[k++];}
static void compare_output(const u8*p){u32 i;u8 expect;for(i=0;i<512;i++){expect=p[i];if(dk){if(i==0x77)expect=dp[0];if(i==0x7a)expect=dp[1];if(i==0x7b)expect=dp[2];}if(pk&&i>=0xad&&i<=0xaf)expect=pp[i-0xad];if(((u8*)0x70000)[i]!=expect)fail();}}
void compare_banks(const u8*p){u32 i,j;for(i=0;i<2;i++)for(j=0;j<4096;j++)if(((u8*)bases[i])[j]!=*p++)fail();compare_output(p);}
static const u8*event(u32 t,u32 n){const u8*e=row+17552+748*observed;u32 j;struct127*a;
 if(observed++>=word(row+40)||word(e)!=t||word(e+4)!=n)fail();for(j=0;j<2;j++){a=(struct127*)bases[j];union{f32 f;u32 u;}x;x.f=a->x_position;equal(x.u,word(e+164+16*j));x.f=a->y_position;equal(x.u,word(e+168+16*j));x.f=a->z_position;equal(x.u,word(e+172+16*j));equal(a->unique_id,word(e+176+16*j));}compare_globals(e+196);compare_output(e+236);return e;}
static void rng_effect(u32 n){u32 i,j,mode=word(row+12);struct127*a;
 if(mode&1){for(j=0;j<2;j++){a=(struct127*)bases[j];a->unique_id=(u8)(a->unique_id+17+n);a->x_position=(f32)(n+1)*.25f;a->y_position=(f32)(n+2)*.25f;a->z_position=(f32)(n+3)*.25f;}for(i=0;i<3;i++)((f32*)0x800a5480)[i]=(f32)(n+i)+.5f;}
 if(mode&2)for(i=0;i<4;i++)((f32*)0x800a1860)[i]=(f32)(n+i+1)*.125f;}
s32 func_150ADA20(void){event(0x150ada20,0);if(ri>=2)fail();rng_effect(ri+1);return(s32)word(row+20+4*ri++);}
f32 func_150ADA68(void){event(0x150ada68,0);if(fi>=3)fail();rng_effect(fi+1);return number(word(row+28+4*fi++));}
void *func_15130280(void *desc,u8 kind,void *source,s32 bytes,u8 channel,s32 context){const u8*e=event(0x15130280,6);u8*d=desc;u32 i;equal(kind,word(e+12));equal((u32)source,word(e+16));equal((u32)bytes,word(e+20));equal(channel,word(e+24));equal((u32)context,word(e+28));if(!d||((u32)d&3))fail();for(i=0;i<112;i++)if(i!=0x67&&i!=0x6a&&i!=0x6b&&d[i]!=e[32+i])fail();
 if(word(row+12)&4){const u32 at[5]={0,0x24,0x67,0x6a,0x6b};for(i=0;i<5;i++)d[dindex(at[i])]^=0x62;}
 if(!word(row+8))return NULL;for(i=0;i<112;i++)((u8*)0x70010)[i]=d[i];*(u8*)0x7009c=0;dp[0]=d[0x67];dp[1]=d[0x6a];dp[2]=d[0x6b];dk=1;return(void*)0x70000;}
void *memcpy(void *destination,const void *source,u32 n){const u8*e=event(0x10022ec0,3);u8*d=destination,*p=(u8*)source;u32 i;equal((u32)d,word(e+8));equal(n,word(e+16));if(!p||((u32)p&3))fail();for(i=0;i<20;i++)if(i!=5&&i!=6&&i!=7&&p[i]!=e[144+i])fail();if(word(row+12)&8)for(i=0;i<20;i++)p[pindex(i)]^=(u8)(i*3+0x35);pp[0]=p[5];pp[1]=p[6];pp[2]=p[7];pk=1;for(i=0;i<n;i++)d[i]=p[i];return destination;}
void reset(void){observed=ri=fi=dk=pk=0;}
'''
D=r'''#include "types.h"
void fail(void){u32 msg[4]={word(row+52),observed,ri,fi};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(msg),"d"(16):"memory");__asm__ volatile("int $0x80"::"a"(1),"b"(42));__builtin_unreachable();}
__attribute__((used,noinline))static int run(void){const u32 pages[7]={0x30000,0x50000,0x70000,0x800a1000,0x800a5000,0x8009f000,0x80088000},bases[3]={0x30000,0x50000,0x70000},sizes[3]={4096,4096,512},rounding[4]={0,3,2,1};u32 count,i,j,k,route,rm;const u8*p;
 for(i=0;i<7;i++)if((u32)map_region32(pages[i],4096)!=pages[i])return 43;if(word(vectors)!=0x3638334e)return 90;count=word(vectors+4);row=vectors+8;
 for(k=0;k<count;k++){if(word(row)!=17552+748*word(row+40))return 91;for(route=0;route<2;route++){reset();p=row+64;for(i=0;i<3;i++)for(j=0;j<sizes[i];j++)((u8*)bases[i])[j]=*p++;load_globals(row+17472);rm=0x1f80|(rounding[word(row+4)]<<13);__asm__ volatile("ldmxcsr %0"::"m"(rm):"memory");if(route)table_call((struct127*)0x30000);else direct_call((struct127*)0x30000);if(observed!=word(row+40)||ri!=2||fi!=3)fail();compare_banks(row+8768);compare_globals(row+17512);}row+=word(row);}return row!=vectors_end;}
__asm__(".text\n.globl _start\n_start:\nand $-16,%esp\ncall run\nmov %eax,%ebx\nmov $1,%eax\nint $0x80\n");
'''
CALLER='#include "types.h"\nstatic void(*volatile callback)(struct127*)=func_150F0BEC;\nvoid direct_call(struct127*p){func_150F0BEC(p);}\nvoid table_call(struct127*p){callback(p);}\n'
def main():
    dest=O/'native-v19.json';assert not dest.exists();N.mkdir(exist_ok=True);rows=[]
    candidates=[replace(c,phase=0)for c in cases()if not(c.connected or c.private or c.alias)]
    for c in dict.fromkeys(candidates):
        initial=fixture(c);r=NativeReference(initial,c).run();actual=Machine(streams()[0],c).run();assert observation(actual)==(public(r.m,c),r.calls,r.snaps,r.ops,r.csr)
        h=[HEAD+EVENT*len(r.calls),c.rm,c.success,c.mutation,0,*c.integers,*c.reals,len(r.calls),c.seed,0,len(rows),len(DI),len(PI)];assert len(h)==16
        row=struct.pack('<16I',*map(U,h))+banks(initial)+banks(r.m,bool(c.success),bool(c.success))+globals_bytes(initial)+globals_bytes(r.m)
        for (t,a),snap,glob in zip(r.calls,r.snaps,r.globals):
            desc,pa,one,two,out=snap;views=[]
            for bank in(one,two):views +=[*struct.unpack_from('>3I',bank,0x14),bank[0x3b]]
            row+=struct.pack('<8I',t,len(a),*a,*([0]*(6-len(a))))+descriptor(desc)+payload_bytes(pa)+struct.pack('<8I',*views)+glob+output_bytes(out,t==COPY,False)
        assert len(row)==h[0];rows.append(row)
    vectors=N/'vectors.bin';vectors.write_bytes(struct.pack('<2I',0x3638334e,len(rows))+b''.join(rows))
    for n,s in(('types.h',H),('target.c','#include "types.h"\n'+body()),('providers.c',P),('driver.c',D),('caller.c',CALLER)):(N/n).write_text(s)
    (N/'vectors.s').write_text('.section .rodata\n.globl vectors,vectors_end\nvectors:\n.incbin "'+vectors.relative_to(R).as_posix()+'"\nvectors_end:\n.section .note.GNU-stack,"",@progbits\n')
    (N/'map.s').write_bytes((R/'tools/tests/fixtures/game_actor_quad_vertices_150ae36c_map.s').read_bytes())
    names=('D_800A5480','D_800A1860','D_800A1864','D_800A1868','D_800A186C');(N/'bindings.s').write_text('\n'.join('.globl '+n+'\n.set '+n+',0x%X'%SYMBOLS[n]for n in names)+'\n.section .note.GNU-stack,"",@progbits\n')
    variants={'first-RNG-bit':('? 0x40 : 0','? 0x20 : 0'),'first-position':('owner->x_position','owner->y_position'),'identity':('payload.identity = owner->unique_id','payload.identity = owner->id'),'first-scale':('* D_800A1864;','* D_800A1868;'),'payload-size':('NULL, 20, 255','NULL, 16, 255'),'output-offset':('created + 0xA8','created + 0xA4'),'last-scale':('* D_800A186C;','* D_800A1864;')};results=[]
    for opt in('-O0','-O2','-O3'):
        flags=native_command(opt)+['-fno-builtin','-frounding-math','-ftrapping-math','-fno-fast-math','-fstrict-aliasing','-Werror=lto-type-mismatch','-I',str(N)]+(['-flto']if opt!='-O0'else[])
        for label,change in[('positive',None),*variants.items()]:
            selected=N/'target.c'
            if change:
                a,b=change;assert a in body(),label;selected=N/(label+'.c');selected.write_text('#include "types.h"\n'+body().replace(a,b))
            exe=N/(opt[1:]+'-'+label+'.exe');cmd=flags+[str(selected),str(N/'providers.c'),str(N/'driver.c'),str(N/'caller.c'),str(N/'vectors.s'),str(N/'map.s'),str(N/'bindings.s'),'-o',str(exe)];x=subprocess.run(cmd,cwd=R,capture_output=True,text=True);exe.with_suffix('.log').write_text(x.stdout+x.stderr);assert x.returncode==0 and not(x.stdout or x.stderr),(label,x.stderr)
            x=subprocess.run([str(exe)],capture_output=True,timeout=30);assert x.returncode==(0 if label=='positive' else 42),(opt,label,x.returncode,x.stdout.hex(),x.stderr);results.append(dict(profile=opt,label=label,exit=x.returncode));print(opt,label,x.returncode,flush=True)
    report=dict(passed=True,vectors=len(rows),positive_entries=len(rows)*6,profiles=['O0','O2-LTO','O3-LTO'],source_translation_units=4,SDK32_strict_aliasing_UBSan_fatal_LTO_types=True,all_four_RM=True,actual_struct127_and_void_callback_ABI=True,complete4096_owner4096_other512_output_bytes_equal=True,all_known_provider_arguments_views_globals_and_initialized_packet_bytes_equal=True,all6_portable_padding_bytes_observed_and_transport_checked_not_assigned_expected_values=True,no_output_byte_exclusions=True,each_vector_checked_against_original_guest=True,providers_bounded_not_original_native_helpers=True,guest_private_home_writes_or_hardware_not_claimed=True,effective_C_controls=len(variants)*3,results=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='results'}),flush=True)
if __name__=='__main__':main()
