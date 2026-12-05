"""Execute the private complete callback in SDK32 with live external providers."""
from pathlib import Path
import itertools,json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_linked_emitter_150faaec_match as p
R,O=p.R,p.O
from tools.tests import game_linked_emitter_150faaec_models as e
REGIONS=((e.RECORD,128),(e.FIRST,64),(e.SECOND,64),(e.PAIRS,128),(e.SCALES,256),(e.MARK,32),(e.COUNT,12),(e.BASE,8),(e.STEP,4))
SIZE=sum(n for _,n in REGIONS);assert SIZE==696
flatten=lambda m:bytes(m[a+i] for a,n in REGIONS for i in range(n))
DECLS_ABI='typedef struct {\n    void *first;\n    void *second;\n    f32 accumulator;\n} LinkedEmitterPayload150FAAEC;\n\ntypedef struct {\n    u8 count;\n    u8 reserved[3];\n    u16 *identifiers;\n    f32 *scales;\n} LinkedEmissionResources150FAAEC;\nextern LinkedEmissionResources150FAAEC D_80088B2C;\nextern f32 D_800A1DB8, D_800A1DBC, D_800BE9A4;\ns32 func_150ADA20(void);\nf32 func_150ADA68(void);\nvoid func_1514470C(void *, void *);\ns32 func_150F4570(f32 *, f32 *, u8, f32, f32, f32, u8, s32, u8, s32);\n\n'
PREFIX='#include <ultra64.h>\n#include "structs.h"\n'+DECLS_ABI+'void func_150FAAEC(struct260 *);\n'
HARNESS=r'''
#include "native_runtime.h"
extern void call_target(struct260*);
u32 N237_route;
LinkedEmissionResources150FAAEC D_80088B2C;
#define D_80088B30 (D_80088B2C.identifiers)
#define D_80088B34 (D_80088B2C.scales)
f32 D_800A1DB8,D_800A1DBC,D_800BE9A4;
static struct{struct260 header;u8 pad24[4];LinkedEmitterPayload150FAAEC payload;u8 tail[76];} record;
static u8 descriptor0[64],descriptor1[64];static u16 pairs[64];static f32 scales[64];
static u32 marker[8],row[8],expectedCalls[64][15],ordinal,counts[4];
static u8 initial[696],expected[696],actual[696];
static const u32 integers[8]={0,1,0xffffffffu,0x80000000u,0x7fffffffu,17,254,255};
static const u32 fractions[6]={0x3e000000,0x3f400000,0x3ec00000,0x3f000000,0x3e800000,0x3f200000};
_Static_assert(sizeof(LinkedEmissionResources150FAAEC)==12 && __builtin_offsetof(LinkedEmissionResources150FAAEC,identifiers)==4 && __builtin_offsetof(LinkedEmissionResources150FAAEC,scales)==8,"Resource field aliases");
_Static_assert(sizeof(void*)==4 && sizeof(long)==4 && sizeof(record)==128,"SDK32 storage");
_Static_assert(__builtin_offsetof(__typeof__(record),payload)==0x28,"Payload offset");
static u32 get(const void*p){u32 x;memcpy(&x,p,4);return x;}
static void set(void*p,u32 x){memcpy(p,&x,4);}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void big(u8*p,u32 x){p[0]=x>>24;p[1]=x>>16;p[2]=x>>8;p[3]=x;}
static u32 descriptor(const void*p){if(p==descriptor0)return 0x40000;if(p==descriptor1)return 0x40040;exit(42);}
static void*desc(u32 n){if(n==0x40000)return descriptor0;if(n==0x40040)return descriptor1;exit(42);}
static void decode(void){u32 j;memcpy(&record,initial,128);record.payload.first=desc(be(initial+40));record.payload.second=desc(be(initial+44));set(&record.payload.accumulator,be(initial+48));memcpy(descriptor0,initial+128,64);memcpy(descriptor1,initial+192,64);for(j=0;j<64;j++)pairs[j]=((u16)initial[256+2*j]<<8)|initial[257+2*j];for(j=0;j<64;j++)set(scales+j,be(initial+384+4*j));for(j=0;j<8;j++)marker[j]=be(initial+640+4*j);memcpy(&D_80088B2C,initial+672,4);D_80088B30=pairs+(be(initial+676)-0x50000)/2;D_80088B34=scales+(be(initial+680)-0x60000)/4;set(&D_800A1DB8,be(initial+684));set(&D_800A1DBC,be(initial+688));set(&D_800BE9A4,be(initial+692));}
static void encode(void){u32 j;memcpy(actual,&record,128);big(actual+40,descriptor(record.payload.first));big(actual+44,descriptor(record.payload.second));big(actual+48,get(&record.payload.accumulator));memcpy(actual+128,descriptor0,64);memcpy(actual+192,descriptor1,64);for(j=0;j<64;j++){actual[256+2*j]=pairs[j]>>8;actual[257+2*j]=pairs[j];}for(j=0;j<64;j++)big(actual+384+4*j,get(scales+j));for(j=0;j<8;j++)big(actual+640+4*j,marker[j]);memcpy(actual+672,initial+672,4);memcpy(actual+672,&D_80088B2C,4);big(actual+676,0x50000+2*(D_80088B30-pairs));big(actual+680,0x60000+4*(D_80088B34-scales));big(actual+684,get(&D_800A1DB8));big(actual+688,get(&D_800A1DBC));big(actual+692,get(&D_800BE9A4));}
static u32 kind(u32 t){if(t==0x150ada20)return 0;if(t==0x150ada68)return 1;if(t==0x1514470c)return 2;if(t==0x150f4570)return 3;exit(42);}
static void enter(u32 t,const u32*a,u32 n){u32 j;if(ordinal>=row[4]||expectedCalls[ordinal][0]!=t){fprintf(stderr,"call order %u/%x\n",ordinal,t);exit(42);}for(j=0;j<n;j++)if(a[j]!=expectedCalls[ordinal][1+j]){fprintf(stderr,"call argument %u/%u got%x want%x\n",ordinal,j,a[j],expectedCalls[ordinal][1+j]);exit(42);}counts[kind(t)]++;ordinal++;}
static void effect(u32 t){marker[0]=ordinal;marker[1]=t;marker[2]=counts[3];if(row[1]&1){D_800A1DB8=.0625f;D_800A1DBC=.125f;D_800BE9A4=.5f;if(t==0x1514470c){static const u8 list[3]={3,7,16};D_80088B2C.count=list[ordinal%3];record.payload.second=(ordinal&1)?(void*)descriptor0:(void*)descriptor1;}if(t==0x150ada20){static const u8 list[3]={3,7,16};D_80088B2C.count=list[ordinal%3];D_80088B30=pairs+16*(ordinal&1);D_80088B34=scales+16*(ordinal&1);}if(t==0x150ada20||t==0x150ada68){((u8*)&record)[12]=(u8)(ordinal*19+129);((u8*)&record)[1]=(u8)(ordinal*31+128);}}if((row[1]&2)&&t==0x150f4570){record.payload.accumulator=counts[3]==1?1.25f:.5f;record.payload.first=(ordinal&1)?(void*)descriptor1:(void*)descriptor0;}}
f32 func_150ADA68(void){f32 v;enter(0x150ada68,0,0);effect(0x150ada68);set(&v,fractions[(counts[1]-1+row[0])%6]);return v;}
s32 func_150ADA20(void){enter(0x150ada20,0,0);effect(0x150ada20);return (s32)integers[(counts[0]-1+row[0])%8];}
void func_1514470C(void*d,void*out){u32 a[1]={descriptor(d)},j;f32*point=out;enter(0x1514470c,a,1);effect(0x1514470c);for(j=0;j<3;j++)point[j]=(a[0]-0x40000)/64.0f+j*.25f+ordinal*.125f+row[0]*.0625f;}
s32 func_150F4570(f32*a,f32*b,u8 resource,f32 duration,f32 reciprocal,f32 scale,u8 enabled,s32 lifetime,u8 slot,s32 context){u32 args[14]={get(a),get(a+1),get(a+2),get(b),get(b+1),get(b+2),resource,get(&duration),get(&reciprocal),get(&scale),enabled,(u32)lifetime,slot,(u32)context};enter(0x150f4570,args,14);effect(0x150f4570);return 0;}
static void rounding(u32 rm){static const u32 modes[4]={0,3,2,1};u32 x=0x1f80|(modes[rm]<<13);__asm__ volatile("ldmxcsr %0"::"m"(x):"memory");}
static u32 flags(void){u32 x,r;__asm__ volatile("stmxcsr %0":"=m"(x)::"memory");r=(x&1?0x40:0)|(x&4?0x20:0)|(x&8?0x10:0)|(x&16?8:0)|(x&32?4:0);return r|row[2];}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 n,k,j,status;if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&n,4,1,f)!=1)return 41;for(k=0;k<n;k++){if(fread(row,4,8,f)!=8||row[4]>64||fread(initial,1,696,f)!=696||fread(expected,1,696,f)!=696||fread(expectedCalls,60,row[4],f)!=row[4])return 41;decode();ordinal=0;memset(counts,0,sizeof(counts));N237_route=row[3];rounding(row[2]);call_target(&record.header);status=flags();if(ordinal!=row[4]||status!=(row[5]&127)){fprintf(stderr,"counts/status case%u got%u/%x want%u/%x\n",k,ordinal,status,row[4],row[5]&127);return 42;}encode();if(memcmp(actual,expected,696)){for(j=0;j<696;j++)if(actual[j]!=expected[j])break;fprintf(stderr,"memory case%u byte%u got%x want%x\n",k,j,actual[j],expected[j]);return 42;}}fclose(f);return 0;}
'''

def main():
    e.prepare_fp();label='selected';where=O/'native-sdk32-v5';assert not where.exists();where.mkdir()
    for suffix in ('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    (where/'harness.c').write_text(PREFIX+HARNESS)
    (where/'caller.c').write_text(PREFIX+'extern u32 N237_route;\nvoid call_target(struct260*p){void(*volatile fn)(struct260*)=func_150FAAEC;if(N237_route)fn(p);else func_150FAAEC(p);}\n')
    text=(O/(label+'-source.c')).read_text();a,b=p.function_span(text,p.FN);body=text[a:b]
    vectors=where/'vectors.bin';cases=[(route,e.Case(acc,seed,effects,rm,0)) for route,seed,acc,effects,rm in itertools.product(range(2),range(8),(-1.,0.,1.,1.125,2.125,3.875),range(4),range(4))]
    with vectors.open('wb') as f:
        f.write(struct.pack('<I',len(cases)))
        for route,c in cases:
            initial=e.fixture(c);want=e.reference(initial,c);calls=want['calls'];assert len(calls)<=64
            f.write(struct.pack('<8I',c.seed,c.effects,c.rm,route,len(calls),want['fcsr'],0,0));f.write(flatten(initial));f.write(flatten({**initial,**want['memory']}))
            for t,args in calls:
                flat=(*args[0],*args[1],*args[2:]) if t==e.EMIT else args;assert len(flat)<=14
                f.write(struct.pack('<15I',t,*flat,*([0]*(14-len(flat)))))
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(where),'-mfpmath=sse','-msse2','-frounding-math','-fstrict-aliasing','-fno-builtin','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    root=Path(tempfile.mkdtemp(prefix='cbfd-n237-native-'));shutil.copyfile(vectors,root/'vectors.bin')
    def run(name,content,opt='-O2',lto=False,expected=0):
        src=where/(name+'-target.c');src.write_text(PREFIX+content+'\n');exe=where/(name+'.elf');cmd=flags+[opt]+(['-flto'] if lto else [])+[str(src),str(where/'caller.c'),str(where/'harness.c'),str(where/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2200:])
        dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(root/'vectors.bin')],capture_output=True,text=True);(where/(name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(name,q.returncode,q.stderr)
        row=dict(profile=name,exit=q.returncode,executions=len(cases) if expected==0 else 0);print(json.dumps(row),flush=True);return row
    profiles=[run(n,body,opt,lto) for n,opt,lto in (('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    changes=(('inclusive-limit','payload->accumulator > 1.0f','payload->accumulator >= 1.0f'),('wrong-reciprocal','1.0f / duration','0.5f / duration'),('wrong-duration','* 25.0f + 30.0f','* 25.0f + 31.0f'),('wrong-lifetime','% variants + 750','% variants + 751'),('wrong-slot','((u8 *)record)[0xC]','((u8 *)record)[1]'))
    for n,old,new in changes:assert old in body;run(n,body.replace(old,new),expected=42)
    old='lifetime = (u32)func_150ADA20();\n            selection = lifetime % D_80088B2C.count;';assert old in body;bad=body.replace(old,'selection = (u32)func_150ADA20() % D_80088B2C.count;');run('unsequenced-count-reload',bad,expected=42)
    row=dict(candidate=label,cases_per_profile=len(cases),executions=len(cases)*4,profiles=profiles,SDK32_real_owned_record_and_vector_arrays=True,one_word_callback_direct_and_volatile_routes=True,provider_in_separate_translation_unit=True,all_four_rounding_modes=True,modeled_status_flags_equal=True,public_bytes_compared=696,effective_negative_controls=len(changes)+1,trapping_UBSan_and_strict_aliasing=True,typed_opaque_services=True,original_helper_execution_or_hardware_traps_or_gameplay_claimed=False,source_installed=False,matching_credit=0,vectors_sha256=p.sha(vectors),owned_temp_root=str(root))
    (O/'native-sdk32-v5.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items() if k!='profiles'}),flush=True)
if __name__=='__main__':main()
