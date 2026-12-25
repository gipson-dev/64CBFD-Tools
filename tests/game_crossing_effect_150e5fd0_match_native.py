"""SDK native32 source with full output comparison and observed retained transport."""
from tools.tests.game_crossing_effect_150e5fd0_match_guest import *
from tools.tests.game_crossing_effect_150e5fd0_match_interfaces import header,body
from tools.tests.test_game_projected_packet_draw import native_command
N=O/'native-v19';HEAD=3200;EVENT=1752
def flip(b,words=(),halves=()):
    b=bytearray(b)
    for i in words:b[i:i+4]=b[i:i+4][::-1]
    for i in halves:b[i:i+2]=b[i:i+2][::-1]
    return bytes(b)
def request(b):return flip(b,(8,12,*range(20,68,4)),(2,4))
def state_bytes(b):return flip(b,(4,8,12,16,20,40))
def banks(m,created=False,copied=False):
    out=bytearray(data(m,OUTPUT,512))
    if created:out[24:112]=request(out[24:112])
    if copied:out[272:320]=state_bytes(out[272:320])
    return flip(data(m,OWNER,512),(0,4,8))+flip(data(m,OTHER,512),(0,4,8))+bytes(out)
H=('#include "cbfd_function_names.h"\n' if INSTALLED else '')+header()+r'''
extern const u8 vectors[],vectors_end[];extern const u8 *row;extern u32 observed,ri;
void fail(void);void reset(void);void compare_banks(const u8*);void *map_region32(u32,u32);
void *direct_call(void);void *table_call(void);
static inline u32 word(const u8*p){return(u32)p[0]|(u32)p[1]<<8|(u32)p[2]<<16|(u32)p[3]<<24;}
static inline f32 number(u32 u){union{u32 u;f32 f;}v;v.u=u;return v.f;}
static inline u32 bits(f32 f){union{u32 u;f32 f;}v;v.f=f;return v.u;}
'''
P=r'''#include "types.h"
const u8 *row;u32 observed,ri;static u8 dp[88],pp[48];static u32 dk,pk;static u8*statep;
static void equal(u32 a,u32 b){if(a!=b)fail();}
static u32 di(u32 i){u32 j;for(j=2;j<=4;j+=2)if(i-j<2)return j+1-(i-j);for(j=8;j<=12;j+=4)if(i-j<4)return j+3-(i-j);for(j=20;j<68;j+=4)if(i-j<4)return j+3-(i-j);return i;}
static u32 pi(u32 i){u32 j;for(j=4;j<=20;j+=4)if(i-j<4)return j+3-(i-j);if(i-40<4)return 43-(i-40);return i;}
void compare_banks(const u8*p){u32 i,j;u8 v;const u32 bases[3]={0x30000,0x50000,0x70000};for(i=0;i<3;i++)for(j=0;j<512;j++){v=*p++;if(i==2&&dk&&j>=24&&j<112)v=dp[j-24];if(i==2&&pk&&j>=272&&j<320)v=pp[j-272];if(((u8*)bases[i])[j]!=v)fail();}}
static const u8*event(u32 target,u32 count){const u8*e=row+3200+1752*observed;if(observed++>=word(row+44)||word(e)!=target||word(e+4)!=count)fail();compare_banks(e+216);return e;}
static void mutate_vectors(u32 n){u32 i;for(i=0;i<3;i++){((f32*)0x30000)[i]=(f32)(n+i);((f32*)0x50000)[i]=(f32)(n+i);}}
s32 func_150AC9C0(f32 x,f32 y,f32 z,f32 dx,f32 dy,f32 dz,s32 aux,void*aux2,f32*nx,f32*ny,f32*nz,f32*nullp,s32*zone,s32 zero,f32 zerof){const u8*e=event(0x150ac9c0,15);u32 i;f32 a[6];a[0]=x;a[1]=y;a[2]=z;a[3]=dx;a[4]=dy;a[5]=dz;for(i=0;i<6;i++)equal(bits(a[i]),word(e+8+4*i));statep=(u8*)nx-4;equal((u32)ny,(u32)statep+8);equal((u32)nz,(u32)statep+12);equal((u32)aux,(u32)statep+16);equal((u32)aux2,(u32)statep+20);equal((u32)nullp,0);equal((u32)zero,0);equal(bits(zerof),0);if(!zone||((u32)zone&3))fail();if(word(row+12)&1)mutate_vectors(9);*nx=1.f;*ny=2.f;*nz=3.f;*(f32*)aux=7.f;*(f32*)aux2=9.f;*zone=(s32)word(row+24);return(s32)word(row+20);}
u8 func_15145C90(s32 zone){const u8*e=event(0x15145c90,1);equal((u32)zone,word(e+8));return(u8)(zone<0||(word(row+28)&128)!=0);}
f32 func_15144A74(f32*a,f32*b){const u8*e=event(0x15144a74,2);u32 i;if(!a||!b)fail();equal((u32)b,(u32)statep+4);for(i=0;i<3;i++){equal(bits(a[i]),word(e+204+4*i));equal(bits(b[i]),word(e+160+4*i));}return number(word(row+32));}
s32 func_150ADA20(void){event(0x150ada20,0);if(ri>=2)fail();if(word(row+12)&2)mutate_vectors(ri+13);return(s32)word(row+36+4*ri++);}
void *func_1513D524(void *desc,u8 kind,u8 mode,u8 first,u8 setup,u8 variant,s32 bytes,u8 channel,s32 context){const u8*e=event(0x1513d524,9);u8*d=desc;u32 i;equal(kind,word(e+12));equal(mode,word(e+16));equal(first,word(e+20));equal(setup,word(e+24));equal(variant,word(e+28));equal((u32)bytes,word(e+32));equal(channel,word(e+36));equal((u32)context,word(e+40));if(!d||((u32)d&3))fail();for(i=0;i<88;i++)if(i!=1&&i!=6&&i!=7&&i<70)equal(d[i],e[68+i]);if(word(row+12)&4){const u32 at[6]={0,1,6,7,70,87};for(i=0;i<6;i++)d[di(at[i])]^=0x5a;}if(!word(row+8))return NULL;for(i=0;i<88;i++){dp[i]=d[i];((u8*)0x70018)[i]=d[i];}dk=1;return(void*)0x70000;}
void *memcpy(void *dest,const void *src,u32 n){const u8*e=event(0x10022ec0,3);u8*p=(u8*)src,*d=dest;u32 i,mask=word(row+60),known;equal((u32)d,word(e+8));equal(n,word(e+16));if(!p||((u32)p&3))fail();if(word(row+16))equal((u32)p,(u32)statep);for(i=0;i<48;i++){known=i==0||i==44||((mask&1)&&i>=4&&i<24)||((mask&2)&&i>=40&&i<44);if(known)equal(p[i],e[156+i]);}if(word(row+12)&8){const u32 at[6]={0,1,24,40,44,47};for(i=0;i<6;i++)p[pi(at[i])]^=0x5a;}for(i=0;i<n;i++){pp[i]=p[i];d[i]=p[i];}pk=1;return dest;}
void reset(void){observed=ri=dk=pk=0;statep=NULL;}
'''
D=r'''#include "types.h"
void fail(void){u32 msg[4]={word(row+56),observed,ri,word(row+12)};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(msg),"d"(16):"memory");__asm__ volatile("int $0x80"::"a"(1),"b"(42));__builtin_unreachable();}
__attribute__((used,noinline))static int run(void){u32 k,i,j,route,rm;void*v;const u8*p;const u32 bases[3]={0x30000,0x50000,0x70000},rounding[4]={0,3,2,1};for(i=0;i<3;i++)if((u32)map_region32(bases[i],4096)!=bases[i])return 43;if(word(vectors)!=0x3938334e)return 90;row=vectors+8;for(k=0;k<word(vectors+4);k++){if(word(row)!=3200+1752*word(row+44))return 91;for(route=0;route<2;route++){reset();p=row+128;for(i=0;i<3;i++)for(j=0;j<512;j++)((u8*)bases[i])[j]=*p++;rm=0x1f80|(rounding[word(row+4)]<<13);__asm__ volatile("ldmxcsr %0"::"m"(rm):"memory");v=route?table_call():direct_call();equal_return:if((u32)v!=word(row+52))fail();if(observed!=word(row+44)||ri!=2)fail();compare_banks(row+1664);}row+=word(row);}return row!=vectors_end;}
__asm__(".text\n.globl _start\n_start:\nand $-16,%esp\ncall run\nmov %eax,%ebx\nmov $1,%eax\nint $0x80\n");
'''.replace('equal_return:','')
CALLER=r'''#include "types.h"
static void*(*volatile callback)(struct17*,struct17*,f32,f32,f32,u8,s32,u8,u8,s16,s8)=func_150E5FD0;
void*direct_call(void){return func_150E5FD0((struct17*)0x30000,(struct17*)(word(row+48)?0x30000:0x50000),number(word(row+64)),number(word(row+68)),number(word(row+72)),(u8)word(row+76),(s32)word(row+80),(u8)word(row+16),(u8)word(row+84),(s16)word(row+88),(s8)word(row+92));}
void*table_call(void){return callback((struct17*)0x30000,(struct17*)(word(row+48)?0x30000:0x50000),number(word(row+64)),number(word(row+68)),number(word(row+72)),(u8)word(row+76),(s32)word(row+80),(u8)word(row+16),(u8)word(row+84),(s16)word(row+88),(s8)word(row+92));}
'''
def main():
    dest=O/'native-v19.json';assert not dest.exists();N.mkdir(exist_ok=True);rows=[]
    corpus=[Case(trace=t,hit=hit,zone=z,zoneflag=f,dot=dot,success=s,mutation=e,integers=ints,alias=alias,rm=rm,seed=i)for i,(t,hit,z,f,dot,s,e,ints,alias,rm)in enumerate(itertools.product((0,1),(0,1),(-1,0),(0,128),(BITS(-1.),0,BITS(1.)),(0,1),(0,15),((0,0),(1,0),(0,1),(1,1)),(0,1),range(4)))][::19]
    corpus +=[Case(channel=v,context=v,subtype=v,lifetime=v,callback=v,rm=rm,seed=i)for i,(v,rm)in enumerate(itertools.product((0,127,128,255,32767,32768,65535,0xffffffff),range(4)))]
    retail = struct.unpack('>152I', (O/'original-target.bin').read_bytes())
    for c in corpus:
        m=Machine(retail,c);r=Reference(m.initial,c).run();m.run();assert observation(m)==(public(r.m,c),r.calls,r.snaps,r.ops,r.csr,r.value)
        accepted=bool((c.trace&255)and c.hit and(c.zone<0 or c.zoneflag&128));mask=int(bool(c.trace&255))|2*int(accepted)
        h=[HEAD+EVENT*len(r.calls),c.rm,c.success,c.mutation,c.trace&255,c.hit,c.zone,c.zoneflag,c.dot,*c.integers,len(r.calls),c.alias,r.value,len(rows),mask,c.speed,c.width,c.height,c.channel,c.context,c.subtype,c.lifetime,c.callback,*([0]*8)]
        assert len(h)==32;row=struct.pack('<32I',*map(U,h))+banks(m.initial)+banks(r.m,bool(c.success),bool(c.success))
        for (t,a),snap in zip(r.calls,r.snaps):
            d,p,one,two,out=snap;delta=b''.join(read(r.m,r.h-156+4*i).to_bytes(4,'little')for i in range(3))
            view=flip(one,(0,4,8))+flip(two,(0,4,8));oo=bytearray(out)
            if t==COPY:oo[24:112]=request(oo[24:112])
            row+=struct.pack('<17I',t,len(a),*a,*([0]*(15-len(a))))+request(d)+state_bytes(p)+delta+view+bytes(oo)
        assert len(row)==h[0];rows.append(row)
    vectors=N/'vectors.bin';vectors.write_bytes(struct.pack('<2I',0x3938334e,len(rows))+b''.join(rows))
    for n,s in(('types.h',H),('target.c','#include "types.h"\n'+body()),('providers.c',P),('driver.c',D),('caller.c',CALLER)):(N/n).write_text(s)
    (N/'vectors.s').write_text('.section .rodata\n.globl vectors,vectors_end\nvectors:\n.incbin "'+vectors.relative_to(R).as_posix()+'"\nvectors_end:\n.section .note.GNU-stack,"",@progbits\n');(N/'map.s').write_bytes((R/'tools/tests/fixtures/game_actor_quad_vertices_150ae36c_map.s').read_bytes())
    changes={'kind':('request.kind = 0x41','request.kind = 0x40'),'lifetime':('request.lifetime = lifetime','request.lifetime = lifetime + 1'),'position':('request.position = *position','request.position = *direction'),'trace':('if (trace &&','if (!trace &&'),'first-RNG-bit':('? 2 : 0','? 4 : 0'),'copy-size':('&state, 48','&state, 44'),'output-offset':('created + 0x110','created + 0x114'),'callback':('state.callback = callback','state.callback = callback + 1')};results=[]
    for opt in('-O0','-O2','-O3'):
        flags=native_command(opt)+['-fno-builtin','-frounding-math','-ftrapping-math','-fno-fast-math','-fstrict-aliasing','-Werror=lto-type-mismatch','-I',str(N)]+(['-flto']if opt!='-O0'else[])
        for label,change in[('positive',None),*changes.items()]:
            selected=N/'target.c'
            if change:
                a,b=change;assert a in body(),label;selected=N/(label+'.c');selected.write_text('#include "types.h"\n'+body().replace(a,b))
            exe=N/(opt[1:]+'-'+label+'.exe');q=subprocess.run(flags+[str(selected),str(N/'providers.c'),str(N/'driver.c'),str(N/'caller.c'),str(N/'vectors.s'),str(N/'map.s'),'-o',str(exe)],cwd=R,capture_output=True,text=True);exe.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr)
            q=subprocess.run([str(exe)],capture_output=True,timeout=30);assert q.returncode==(0 if label=='positive'else 42),(opt,label,q.returncode,q.stdout.hex(),q.stderr);results.append(dict(profile=opt,label=label,exit=q.returncode));print(opt,label,q.returncode,flush=True)
    row=dict(passed=True,vectors=len(rows),positive_entries=len(rows)*6,profiles=['O0','O2-LTO','O3-LTO'],source_translation_units=4,SDK32_strict_aliasing_UBSan_fatal_LTO_types=True,all_four_RM=True,eleven_argument_direct_and_table_pointer_ABI=True,complete_three512_byte_banks_equal=True,known_descriptor_and_path_defined_payload_fields_checked=True,all_retained_packet_bytes_provider_observed_and_full_transport_checked=True,no_output_byte_exclusions=True,each_vector_checked_against_original_guest=True,providers_bounded=True,private_home_mutations_or_hardware_not_claimed=True,effective_C_controls=len(changes)*3,results=results,source_installed=INSTALLED,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='results'}),flush=True)
if __name__=='__main__':main()
