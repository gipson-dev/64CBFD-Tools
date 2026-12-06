"""Compile real SDK32 typed callbacks at O0/O2/O3/LTO and compare complete defined transcripts."""
from tools.experiments.game_sampled_burst_emitter_15109848_match import *
import gzip,shutil,tempfile
from tools.tests import game_sampled_burst_emitter_15109848_native_model as n
g=n.g

EXTRA=r'''
typedef struct {u8 bytes[96];} EffectArena;
typedef struct {u8 low[16];OwnerEffectVector1368C0 value;u8 high[36];} VectorArena;
typedef struct {u32 value,checksum;u8 tail[8];} Mark;
typedef struct {u32 seed,phase,rm,mutation,alias,entryCSR;u8 state[268];} Wire;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(f32)==4&&sizeof(struct17)==12,"SDK32");
_Static_assert(sizeof(OwnerEffectVector1368C0)==12&&_Alignof(OwnerEffectVector1368C0)==4,"shared actual vector objects");
_Static_assert(sizeof(SampledParticleDescriptor1368C0)==112&&__builtin_offsetof(SampledParticleDescriptor1368C0,position)==0x30&&__builtin_offsetof(SampledParticleDescriptor1368C0,acceleration)==0x48&&__builtin_offsetof(SampledParticleDescriptor1368C0,flags58)==0x58,"particle layout");
_Static_assert(sizeof(CompositeEffectInput)==116&&__builtin_offsetof(CompositeEffectInput,position)==8&&__builtin_offsetof(CompositeEffectInput,headerByteBase)==0x34&&__builtin_offsetof(CompositeEffectInput,fixed58)==0x58&&__builtin_offsetof(CompositeEffectInput,privateTail72)==0x72,"composite consumer layout");
_Static_assert(sizeof(EffectArena)==96&&sizeof(VectorArena)==64&&__builtin_offsetof(VectorArena,value)==16&&sizeof(Mark)==16&&sizeof(Wire)==292,"wire and fences");
extern Wire N_wire;extern EffectArena N_effect;extern VectorArena N_position,N_direction;
extern Mark N_mark;extern f32 N_constants[7];extern u32 N_calls,N_counts[4];
extern SampledParticleDescriptor1368C0*N_particle;
void func_15109848(u8*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*);
void N_caller(u8*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*);
void N_fail(void);void N_emit(const void*,u32);void N_public(void);void N_prepare(void);u32 N_csr(void);void N_setcsr(u32);
'''
PROVIDERS=r'''
Wire N_wire;EffectArena N_effect;VectorArena N_position,N_direction;Mark N_mark;
f32 N_constants[7] __attribute__((used,externally_visible));u32 N_calls,N_counts[4];SampledParticleDescriptor1368C0*N_particle;
__asm__(".globl D_800A2634\n.set D_800A2634,N_constants\n.globl D_800A2638\n.set D_800A2638,N_constants+4\n.globl D_800A263C\n.set D_800A263C,N_constants+8\n.globl D_800A2640\n.set D_800A2640,N_constants+12\n.globl D_800A2644\n.set D_800A2644,N_constants+16\n.globl D_800A2648\n.set D_800A2648,N_constants+20\n.globl D_800A264C\n.set D_800A264C,N_constants+24\n");
static f32 floating(u32 bits){f32 v;memcpy(&v,&bits,4);return v;}
u32 N_csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
void N_setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
static OwnerEffectVector1368C0*direction(void){return N_wire.alias?&N_position.value:&N_direction.value;}
void N_public(void){N_emit(&N_effect,96);N_emit(&N_position,64);N_emit(&N_direction,64);N_emit(&N_mark,16);N_emit(N_constants,28);}
static void particleBytes(u8*out,const SampledParticleDescriptor1368C0*in){u32 i;memcpy(out,in,112);for(i=0x5c;i<0x60;i++)out[i]=0;for(i=0x66;i<0x70;i++)out[i]=0;}
static void burstBytes(u8*out,const CompositeEffectInput*in){memcpy(out,in,116);out[0x59]=out[0x5a]=out[0x5b]=out[0x6b]=0;}
static void observe(u32 target,u32*a,u32 argc,u32 kind,const void*data){u32 row[7]={0},i;u8 first[112]={0},second[116]={0},retained[112]={0};row[0]=target;for(i=0;i<argc;i++)row[i+1]=a[i];row[6]=N_csr();if(kind==1)particleBytes(first,data);if(kind==2){burstBytes(second,data);if(!N_particle)N_fail();particleBytes(retained,N_particle);}N_emit(row,28);N_emit(first,112);N_emit(second,116);N_emit(retained,112);N_public();N_calls++;N_mark.value=N_calls;}
static void effect(u32 type){u32 i;u8*p=N_effect.bytes+16;
if((N_wire.mutation&1)&&type==0&&N_counts[0]==1){N_constants[0]=851.125f;N_constants[1]=524.875f;}
if((N_wire.mutation&2)&&type==1&&N_counts[1]==1){p[1]^=0xa5;p[12]^=0x5a;}
if((N_wire.mutation&4)&&type==0&&N_counts[0]==2){N_position.value.xyz[0]=-8.5f;N_position.value.xyz[1]=2.25f;N_position.value.xyz[2]=4.75f;direction()->xyz[0]=.125f;direction()->xyz[1]=-.5f;direction()->xyz[2]=.25f;}
if((N_wire.mutation&8)&&type==2){N_position.value.xyz[0]=13.25f;N_position.value.xyz[1]=-14.5f;N_position.value.xyz[2]=15.75f;p[1]^=0x55;p[12]^=0xaa;for(i=3;i<7;i++)N_constants[i]=((s32)i-4)*.375f;N_particle->extentX=99.5f;}
if(type==3){u8 b[112];u32 sum=0;particleBytes(b,N_particle);for(i=0;i<112;i++)sum+=b[i];N_mark.checksum=sum;}
__asm__ volatile("":::"memory");
if(N_wire.mutation&16){const u32 modes[4]={0,3,2,1};N_setcsr((N_csr()&~0x6000u)|(modes[(N_wire.rm+N_calls)&3]<<13));}}
f32 func_150ADA68(void){static const u32 values[6]={FLOAT_BITS};u32 out;N_counts[0]++;observe(G_RNGF,0,0,0,0);effect(0);out=values[(N_wire.seed+N_counts[0]*3)%6];return floating(out);}
s32 func_150ADA20(void){static const u32 values[6]={0,15,16,0x7fffffff,0x80000000u,0xffffffffu};u32 k,out;N_counts[1]++;observe(G_RNGI,0,0,0,0);effect(1);k=N_counts[1];out=k==1?values[N_wire.seed%6]:(0x8b400100u^(N_wire.seed*30))|((N_wire.seed>>(k-2))&1);return(s32)out;}
void*func_15130374(void*descriptor,u8 mode,s32 bytes,u8 slot,s32 context){u32 a[5]={0x300000,mode,bytes,slot,context};N_particle=descriptor;N_counts[2]++;observe(G_PARTICLE,a,5,1,descriptor);effect(2);return(void*)(0xb1000000u+N_calls);}
void func_15152B38(CompositeEffectInput*descriptor,u8 slot,s32 context){u32 a[3]={0x300100,slot,context};N_counts[3]++;observe(G_BURST,a,3,2,descriptor);effect(3);}
void N_prepare(void){const u8*b=N_wire.state;memcpy(&N_effect,b,96);memcpy(&N_position,b+96,64);memcpy(&N_direction,b+160,64);memcpy(&N_mark,b+224,16);memcpy(N_constants,b+240,28);N_calls=0;N_particle=0;memset(N_counts,0,sizeof(N_counts));__asm__ volatile("":::"memory");N_setcsr(N_wire.entryCSR);}
'''
CALLER=r'''
void N_caller(u8*effect,OwnerEffectVector1368C0*position,OwnerEffectVector1368C0*direction){
void(*volatile fn)(u8*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*)=func_15109848;
fn(effect,position,0,0,0,direction);}
'''
HARNESS=r'''
void N_fail(void){fprintf(stderr,"seed=%u mutation=%u call=%u csr=%x\n",N_wire.seed,N_wire.mutation,N_calls,N_csr());exit(42);}
void N_emit(const void*p,u32 n){const u8*b=p;while(n){int r;__asm__ volatile("int $0x80":"=a"(r):"a"(4),"b"(1),"c"(b),"d"(n):"memory");if(r<=0)exit(47);b+=r;n-=r;}}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 i,route,tail[3];if(argc!=2)return 44;f=fopen(argv[1],"rb");if(!f)return 45;for(i=0;i<512;i++){if(fread(&N_wire,sizeof(N_wire),1,f)!=1)return 46;for(route=0;route<2;route++){OwnerEffectVector1368C0*d;N_prepare();d=N_wire.alias?&N_position.value:&N_direction.value;if(route)N_caller(N_effect.bytes+16,&N_position.value,d);else func_15109848(N_effect.bytes+16,&N_position.value,0,0,0,d);tail[0]=0;tail[1]=N_calls;tail[2]=N_csr();N_emit(tail,12);N_public();}}fclose(f);return 0;}
'''

def declarations(source):
    names=list(parse_object(O/'before-owner.o')[1]);body=source[slice(*function_span(source,FN))]
    for a,b in sorted((function_span(source,name)for name in names),reverse=True):source=source[:a]+source[b:]
    return source,body

def main():
    where=O/'native-sdk32-v19';assert not where.exists();where.mkdir();root=Path(tempfile.mkdtemp(prefix='cbfd-n258-native-'))
    inputs,expected=n.wire();(where/'cases.bin').write_bytes(inputs);(where/'expected.bin.gz').write_bytes(gzip.compress(expected,mtime=0))
    decl,body=declarations((O/'selected-source-v17.c').read_text())
    names=dict(RNGF=g.RNGF,RNGI=g.RNGI,PARTICLE=g.PARTICLE,BURST=g.BURST)
    header='#ifndef N258_CONTRACT_H\n#define N258_CONTRACT_H\n#include <ultra64.h>\n#include "structs.h"\n#include "native_runtime.h"\n'+decl+'\n'+''.join('#define G_'+k+' '+hex(v)+'u\n'for k,v in names.items())+EXTRA+'\n#endif\n'
    for suffix in('runtime.c','runtime.h'):
        text=(TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)).read_text()
        old='memcpy(void *out, const void *in, unsigned n)'if suffix=='runtime.c'else'memcpy(void *, const void *, unsigned)'
        new=old.replace('unsigned','unsigned long')
        assert text.count(old)==1
        (where/('native_'+suffix)).write_text(text.replace(old,new))
    (where/'contract.h').write_text(header)
    providers=PROVIDERS.replace('FLOAT_BITS',','.join(hex(g.fp.bits(x))+'u'for x in(0.,.25,.5,.75,.999,1.)))
    for name,text in(('providers',providers),('caller',CALLER),('harness',HARNESS)):(where/(name+'.c')).write_text('#include "contract.h"\n'+text)
    flags=['-m32','-msse2','-mfpmath=sse','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector',
        '-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-fstrict-aliasing','-fno-builtin',
        '-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch',
        '-I'+str(R/'conker/include'),'-I'+str(R/'conker/include/2.0L'),'-I'+str(where)]
    rows=[]
    def run(name,options,text=body,positive=True):
        src=where/(name+'-target.c');src.write_text('#include "contract.h"\n'+text);binary=where/(name+'.elf')
        cmd=['gcc',*flags,*options,str(src),*[str(where/(p+'.c'))for p in('providers','caller','harness','native_runtime')],'-o',str(binary)]
        q=subprocess.run(cmd,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr)
        assert q.returncode==0,q.stderr[-2500:]
        target=root/(name+'.elf');shutil.copyfile(binary,target);target.chmod(0o755)
        q=subprocess.run([str(target),str(where/'cases.bin')],capture_output=True)
        (where/(name+'-stderr.txt')).write_bytes(q.stderr);(where/(name+'-actual.bin.gz')).write_bytes(gzip.compress(q.stdout,mtime=0))
        same=q.returncode==0 and q.stdout==expected
        if positive and not same:
            i=next((i for i,(a,b)in enumerate(zip(q.stdout,expected))if a!=b),min(len(q.stdout),len(expected)))
            (where/(name+'-first-difference.json')).write_text(json.dumps(dict(offset=i,actual_bytes=len(q.stdout),expected_bytes=len(expected),
                actual=q.stdout[max(0,i-24):i+32].hex(),expected=expected[max(0,i-24):i+32].hex(),exit_code=q.returncode),indent=2)+'\n')
            raise AssertionError(('Native transcript mismatch',name,q.returncode,i,q.stderr.decode()[-500:]))
        if not positive:assert not same,('Ineffective native source control',name)
        row=dict(name=name,command=cmd,exit_code=q.returncode,transcript_bytes=len(q.stdout),
            transcript_sha256=hashlib.sha256(q.stdout).hexdigest(),positive=positive,agrees=same)
        rows.append(row);print(json.dumps({k:v for k,v in row.items()if k!='command'}),flush=True)
    for name,options in(('O0',['-O0']),('O2',['-O2']),('O3',['-O3']),('LTO',['-O3','-flto'])):run(name,options)
    bad=[]
    bad.append(('wrong-speed',body.replace('* D_800A263C;','* (D_800A263C * 2.0f);')))
    cached=body.replace('position->composite','cachedPosition').replace('    SampledParticleDescriptor1368C0 particle;',
        '    CompositeEffectPosition cachedPosition;\n    SampledParticleDescriptor1368C0 particle;')
    cached=cached.replace('    speed =','    cachedPosition = position->composite;\n    speed =',1);bad.append(('cached-position',cached))
    bad.append(('swapped-flags',body.replace('? 0x40 : 0','? 0x80 : 0').replace('secondFlag = (func_150ADA20() & 1) ? 0x80 : 0','secondFlag = (func_150ADA20() & 1) ? 0x40 : 0')))
    cached=body.replace('effect[0xC]','cachedSlot').replace('effect[1]','cachedContext')
    cached=cached.replace('    SampledParticleDescriptor1368C0 particle;','    u8 cachedSlot, cachedContext;\n    SampledParticleDescriptor1368C0 particle;')
    cached=cached.replace('    speed =','    cachedSlot = effect[0xC]; cachedContext = effect[1];\n    speed =',1);bad.append(('cached-effect-context',cached))
    bad.append(('wrong-vector',body.replace('particle.position = position->composite;','particle.position = direction->composite;')))
    bad.append(('wrong-tail-byte',body.replace('((s8 *)burst.privateTail72)[1] = -1;','((s8 *)burst.privateTail72)[1] = 0;')))
    for name,text in bad:assert text!=body;run('wrong-'+name,['-O2'],text,False)
    row=dict(function=FN,cases=512,routes=2,profiles=4,executions=4096,public_state_bytes=268,
        exact_transcript_bytes=len(expected),all_seeded_public_bytes_and_defined_descriptors_retained_buffer_arguments_and_FP_flags=True,
        real_SDK32_actual_union_vector_storage_and_compatible_function_pointer_types=True,native_byte_copy_runtime_count_matches_SDK_u32=True,
        strict_aliasing_UBSan_traps_and_LTO_type_checks=True,opaque_provider_barriers_not_target_barriers=True,
        indeterminate_native_padding_masked_without_modifying_target=True,effective_source_controls=[k for k,_ in bad],
        bounded_providers_only=True,shared_producer_native_execution_and_full_guest_caller_pending=True,
        source_installed=False,matching_credit=0,profiles_and_controls=rows)
    (O/'native-qualification-v19.json').write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps({k:v for k,v in row.items()if k!='profiles_and_controls'}),flush=True)
if __name__=='__main__':main()
