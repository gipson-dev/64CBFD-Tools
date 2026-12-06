"""Real SDK32 objects, direct/typed callback routes, complete observable bytes at four profiles."""
from tools.experiments.game_sampled_sprite_emitter_15109c20_match import *
import gzip, shutil, tempfile
from tools.tests import game_sampled_sprite_emitter_15109c20_native_model as n
g=n.g

EXTRA=r'''
typedef struct {u8 header[40];OwnerEmissionState1368C0 state;u8 tail[4];} EffectValue;
typedef struct {u8 low[16];EffectValue value;u8 high[16];} EffectArena;
typedef struct {u8 low[16];OwnerEffectVector1368C0 value;u8 high[36];} VectorArena;
typedef struct {u8 bytes[96];} OwnerArena;
typedef struct {u32 value,checksum;u8 tail[8];} Mark;
typedef struct {u32 seed,phase,rm,mutation,alias,entryCSR;u8 state[484];} Wire;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(struct17)==12,"SDK32");
_Static_assert(sizeof(OwnerEmissionState1368C0)==20&&sizeof(EffectValue)==64&&sizeof(EffectArena)==96,"actual effect payload");
_Static_assert(sizeof(OwnerEffectVector1368C0)==12&&sizeof(VectorArena)==64,"actual vector unions");
_Static_assert(sizeof(SampledSpriteDescriptor1368C0)==124&&__builtin_offsetof(SampledSpriteDescriptor1368C0,position)==0x28&&__builtin_offsetof(SampledSpriteDescriptor1368C0,owner)==0x6c&&__builtin_offsetof(SampledSpriteDescriptor1368C0,field74)==0x74,"sprite layout");
_Static_assert(sizeof(Wire)==508,"wire layout");
extern Wire N_wire;extern EffectArena N_effect;extern VectorArena N_position,N_direction;
extern OwnerArena N_owner1,N_owner2;extern Mark N_mark;extern f32 N_constants[13];extern u32 N_calls,N_counts[3];
void func_15109C20(u8*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*);
void N_caller(u8*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*);
void N_fail(void);void N_emit(const void*,u32);void N_public(void);void N_prepare(void);u32 N_csr(void);void N_setcsr(u32);
'''
PROVIDERS=r'''
Wire N_wire;EffectArena N_effect;VectorArena N_position,N_direction;OwnerArena N_owner1,N_owner2;Mark N_mark;
f32 N_constants[13] __attribute__((used,externally_visible));u32 N_calls,N_counts[3];
CONSTANT_ALIASES
static f32 floating(u32 bits){f32 v;memcpy(&v,&bits,4);return v;}
u32 N_csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
void N_setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
static OwnerEffectVector1368C0*direction(void){return N_wire.alias?&N_position.value:&N_direction.value;}
static u32 ownerWord(const u8*p){if(p==N_owner1.bytes+16)return G_OWNER1;if(p==N_owner2.bytes+16)return G_OWNER2;N_fail();return 0;}
void N_public(void){u8 effect[96];u32 owner=ownerWord(N_effect.value.state.owner);memcpy(effect,&N_effect,96);memcpy(effect+56,&owner,4);N_emit(effect,96);N_emit(&N_position,64);N_emit(&N_direction,64);N_emit(&N_owner1,96);N_emit(&N_owner2,96);N_emit(&N_mark,16);N_emit(N_constants,52);}
static void spriteBytes(u8*out,const SampledSpriteDescriptor1368C0*in){u32 i,v=ownerWord(in->owner);memcpy(out,in,124);out[0x59]=out[0x5a]=out[0x5b]=out[0x69]=out[0x6b]=out[0x71]=0;for(i=0x76;i<0x7c;i++)out[i]=0;memcpy(out+0x6c,&v,4);}
static void observe(u32 target,u32*a,u32 argc,const SampledSpriteDescriptor1368C0*p){u32 row[8]={0},i;u8 data[124]={0};row[0]=target;for(i=0;i<argc;i++)row[i+1]=a[i];row[7]=N_csr();if(p)spriteBytes(data,p);N_emit(row,32);N_emit(data,124);N_public();N_calls++;N_mark.value=N_calls;}
static void effect(u32 type){u32 j,k=N_counts[type];u8*p=(u8*)&N_effect.value;
if((N_wire.mutation&1)&&type==0&&k==1){N_effect.value.state.owner=N_owner2.bytes+16;N_owner1.bytes[16+59]^=0x3c;N_constants[0]=851.125f;N_constants[1]=524.875f;N_constants[2]=.00125f;}
if((N_wire.mutation&2)&&type==0&&k==5){N_position.value.xyz[0]=-8.5f;N_position.value.xyz[1]=2.25f;N_position.value.xyz[2]=4.75f;direction()->xyz[0]=.125f;direction()->xyz[1]=-.5f;direction()->xyz[2]=.25f;}
if((N_wire.mutation&4)&&type==0&&(k==2||k==6||k==7||k==8)){u32 start=k==2?3:k==6?6:k==7?9:12;for(j=start;j<start+3&&j<13;j++)N_constants[j]=((s32)j-6)*.125f;}
if((N_wire.mutation&8)&&type==1&&k==2){p[1]^=0xa5;p[12]^=0x5a;p[19]=(N_wire.seed&1)?26:27;N_owner1.bytes[16+59]^=0x55;N_owner2.bytes[16+59]^=0xaa;}
if(type==2){p[7]^=0x5a;N_owner1.bytes[16+5]^=0xa5;N_mark.checksum=0x51425678u;}
__asm__ volatile("":::"memory");
if(N_wire.mutation&16){const u32 modes[4]={0,3,2,1};N_setcsr((N_csr()&~0x6000u)|(modes[(N_wire.rm+N_calls)&3]<<13));}}
f32 func_150ADA68(void){static const u32 values[6]={FLOAT_BITS};u32 out;N_counts[0]++;observe(G_RNGF,0,0,0);effect(0);out=values[(N_wire.seed+N_counts[0]*3)%6];return floating(out);}
s32 func_150ADA20(void){static const u32 values[7]={0,14,15,16,0x7fffffffu,0x80000000u,0xffffffffu};u32 out;N_counts[1]++;observe(G_RNGI,0,0,0);effect(1);out=N_counts[1]==1?values[N_wire.seed%7]:(0x8b400100u^(N_wire.seed*30))|((N_wire.seed>>1)&1);return(s32)out;}
void*func_15132A4C(void*descriptor,s32 resource,s32 value,s32 bytes,u8 slot,s32 context){u32 a[6]={0x300000,resource,value,bytes,slot,context};N_counts[2]++;observe(G_SUBMIT,a,6,descriptor);effect(2);return 0;}
void N_prepare(void){const u8*b=N_wire.state;memcpy(&N_effect,b,96);memcpy(&N_position,b+96,64);memcpy(&N_direction,b+160,64);memcpy(&N_owner1,b+224,96);memcpy(&N_owner2,b+320,96);memcpy(&N_mark,b+416,16);memcpy(N_constants,b+432,52);N_effect.value.state.owner=N_owner1.bytes+16;N_calls=0;memset(N_counts,0,sizeof(N_counts));__asm__ volatile("":::"memory");N_setcsr(N_wire.entryCSR);}
'''
CALLER=r'''
void N_caller(u8*effect,OwnerEffectVector1368C0*position,OwnerEffectVector1368C0*direction){
void(*volatile fn)(u8*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*)=func_15109C20;
fn(effect,position,0,0,0,direction);}
'''
HARNESS=r'''
void N_fail(void){fprintf(stderr,"seed=%u mutation=%u call=%u csr=%x\n",N_wire.seed,N_wire.mutation,N_calls,N_csr());exit(42);}
void N_emit(const void*p,u32 n){const u8*b=p;while(n){int r;__asm__ volatile("int $0x80":"=a"(r):"a"(4),"b"(1),"c"(b),"d"(n):"memory");if(r<=0)exit(47);b+=r;n-=r;}}
__attribute__((used,externally_visible))int main(int argc,char**argv){FILE*f;u32 i,route,tail[3];if(argc!=2)return 44;f=fopen(argv[1],"rb");if(!f)return 45;for(i=0;i<512;i++){if(fread(&N_wire,sizeof(N_wire),1,f)!=1)return 46;for(route=0;route<2;route++){OwnerEffectVector1368C0*d;N_prepare();d=N_wire.alias?&N_position.value:&N_direction.value;if(route)N_caller((u8*)&N_effect.value,&N_position.value,d);else func_15109C20((u8*)&N_effect.value,&N_position.value,0,0,0,d);tail[0]=0;tail[1]=N_calls;tail[2]=N_csr();N_emit(tail,12);N_public();}}fclose(f);return 0;}
'''

def declarations(source):
    body=source[slice(*function_span(source,FN))]
    for a,b in sorted((function_span(source,name) for name in parse_object(O/'before-owner.o')[1]),reverse=True):
        source=source[:a]+source[b:]
    return source,body

def main():
    where=O/'native-sdk32-v10'
    assert where.parent==O and not where.exists(); where.mkdir()
    root=Path(tempfile.mkdtemp(prefix='cbfd-n259-native-'))
    inputs,expected=n.wire()
    (where/'cases.bin').write_bytes(inputs); (where/'expected.bin.gz').write_bytes(gzip.compress(expected,mtime=0))
    decl,body=declarations((O/'selected-source-v9.c').read_text())
    names=dict(RNGF=g.RNGF,RNGI=g.RNGI,SUBMIT=g.SUBMIT,OWNER1=g.OWNER1,OWNER2=g.OWNER2)
    header='#ifndef N259_CONTRACT_H\n#define N259_CONTRACT_H\n#include <ultra64.h>\n#include "structs.h"\n#include "native_runtime.h"\n'+decl+'\n'+''.join('#define G_'+k+' '+hex(v)+'u\n' for k,v in names.items())+EXTRA+'\n#endif\n'
    for suffix in ('runtime.c','runtime.h'):
        text=(TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)).read_text()
        old='memcpy(void *out, const void *in, unsigned n)' if suffix=='runtime.c' else 'memcpy(void *, const void *, unsigned)'
        assert text.count(old)==1
        (where/('native_'+suffix)).write_text(text.replace(old,old.replace('unsigned','unsigned long')))
    (where/'contract.h').write_text(header)
    aliases='__asm__('+json.dumps(''.join('.globl D_800A%04X\n.set D_800A%04X,N_constants+%d\n'%(0x2650+4*i,0x2650+4*i,4*i) for i in range(13)))+');'
    providers=PROVIDERS.replace('CONSTANT_ALIASES',aliases).replace('FLOAT_BITS',','.join(hex(g.fp.bits(x))+'u' for x in (0.,.25,.5,.75,.999,1.)))
    for name,text in (('providers',providers),('caller',CALLER),('harness',HARNESS)):
        (where/(name+'.c')).write_text('#include "contract.h"\n'+text)
    flags=['-m32','-msse2','-mfpmath=sse','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector',
           '-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-fstrict-aliasing','-fno-builtin',
           '-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch',
           '-I'+str(R/'conker/include'),'-I'+str(R/'conker/include/2.0L'),'-I'+str(where)]
    rows=[]
    def run(name,options,text=body,positive=True):
        src=where/(name+'-target.c'); src.write_text('#include "contract.h"\n'+text); binary=where/(name+'.elf')
        cmd=['gcc',*flags,*options,str(src),*[str(where/(p+'.c')) for p in ('providers','caller','harness','native_runtime')],'-o',str(binary)]
        q=subprocess.run(cmd,capture_output=True,text=True); (where/(name+'-build.log')).write_text(q.stdout+q.stderr)
        assert q.returncode==0,q.stderr[-2500:]
        target=root/(name+'.elf'); shutil.copyfile(binary,target); target.chmod(0o755)
        q=subprocess.run([str(target),str(where/'cases.bin')],capture_output=True)
        (where/(name+'-stderr.txt')).write_bytes(q.stderr); (where/(name+'-actual.bin.gz')).write_bytes(gzip.compress(q.stdout,mtime=0))
        same=q.returncode==0 and q.stdout==expected
        if positive and not same:
            i=next((i for i,(a,b) in enumerate(zip(q.stdout,expected)) if a!=b),min(len(q.stdout),len(expected)))
            (where/(name+'-first-difference.json')).write_text(json.dumps(dict(offset=i,actual_bytes=len(q.stdout),expected_bytes=len(expected),actual=q.stdout[max(0,i-24):i+32].hex(),expected=expected[max(0,i-24):i+32].hex(),exit_code=q.returncode),indent=2)+'\n')
            raise AssertionError(('Native transcript mismatch',name,q.returncode,i,q.stderr.decode()[-500:]))
        if not positive: assert q.returncode==0 and not same,('Ineffective or trapping source control',name,q.returncode)
        return dict(name=name,command=cmd,exit_code=q.returncode,complete_bytes=len(q.stdout),all_bytes_equal=same,source_sha256=sha(src),binary_sha256=sha(binary),transcript_sha256=hashlib.sha256(q.stdout).hexdigest())
    for name,opts in (('O0',['-O0']),('O2',['-O2']),('O3',['-O3']),('LTO',['-O2','-flto'])):
        rows.append(run(name,opts)); print(json.dumps(dict(profile=name,passed=True,complete_bytes=len(expected))),flush=True)
    controls=[]
    for name,old,new in (
        ('speed','* D_800A2658;','* D_800A2658 * 2.0f;'),
        ('lifetime','% 15U','% 14U'),
        ('direction','direction->xyz','position->xyz'),
        ('owner','sprite.owner = owner;\n    sprite.ownerId = owner[0x3B];','sprite.owner = state->owner;\n    sprite.ownerId = state->owner[0x3B];'),
        ('kind','effect[0x13] == 0x1A ? 1 : 2','effect[0x13] == 0x1A ? 2 : 1'),
        ('tail','sprite.field74 = 25;','sprite.field74 = 26;')):
        assert old in body,name
        controls.append(run('wrong-'+name,['-O2'],body.replace(old,new),False))
    report=dict(function=FN,executions=4096,cases_per_route_profile=512,profiles=rows,
                transcript_bytes_per_profile=len(expected),transcript_sha256=hashlib.sha256(expected).hexdigest(),
                complete_484_public_bytes_and_defined_descriptor_fields_arguments_and_FP_flags=True,
                actual_SDK32_effect_payload_owner_pointer_and_shared_union_objects=True,
                direct_and_volatile_compatible_six_word_callback=True,strict_aliasing_UBSan_LTO_type_checks=True,
                six_effective_nontrapping_source_controls=controls,only_indeterminate_padding_masked=True,
                bounded_providers_only=True,source_installed=False,matching_credit=0)
    (O/'native-qualification-v10.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('profiles','six_effective_nontrapping_source_controls')}),flush=True)
    for path in root.iterdir(): path.unlink()
    root.rmdir()
    return report

if __name__=='__main__': main()
