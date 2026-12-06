"""SDK32 matrix producer, real shared payload/unions, retained objects and complete transcripts."""
from tools.experiments.game_owner_matrix_emitter_15109fb8_match import *
import gzip,shutil,tempfile
from tools.tests import game_owner_matrix_emitter_15109fb8_native_model as n
g=n.g;
EXTRA=r'''
typedef struct{u8 prefix[14];s16 lifetime;u8 middle[24];OwnerMatrixEmissionState1368C0 state;u8 tail[8];} NativeEffect;
typedef struct{u8 low[16];NativeEffect value;u8 high[48];} EffectArena;
typedef struct{u8 bytes[96];} OwnerArena;
typedef struct{f32 weights[7],retainedReferences[6][3],points[7][3],references[6][3];u8 tail[8];} Geometry;
typedef void(*Emitter)(u8*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*);
typedef struct{void(*update[1])(u8*);Emitter emit[2];} CallbackTables;
typedef struct{u32 value,checksum;u8 tail[8];} Mark;
typedef struct{u32 seed,phase,rm,mutation,emit,update,initialPhase,rate,time,entryCSR;u8 state[616];} Wire;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(struct17)==12,"SDK32");
_Static_assert(sizeof(OwnerMatrixEmissionState1368C0)==16&&__builtin_offsetof(OwnerMatrixEmissionState1368C0,phase)==4&&__builtin_offsetof(OwnerMatrixEmissionState1368C0,rate)==8&&__builtin_offsetof(OwnerMatrixEmissionState1368C0,emitCallback)==13,"shared payload");
_Static_assert(sizeof(NativeEffect)==64&&sizeof(EffectArena)==128&&__builtin_offsetof(NativeEffect,state)==40,"actual effect object");
_Static_assert(sizeof(Geometry)==264&&__builtin_offsetof(Geometry,points)==100&&__builtin_offsetof(Geometry,references)==184&&sizeof(CallbackTables)==12&&sizeof(Wire)==656,"aliased resources");
_Static_assert(sizeof(OwnerEffectVector1368C0)==12&&_Alignof(OwnerEffectVector1368C0)==4,"shared actual vector unions");
extern Wire N_wire;extern EffectArena N_effect;extern OwnerArena N_owner,N_other;extern Geometry N_geometry;extern CallbackTables N_callbacks;extern Mark N_mark;
extern u32 N_calls,N_counts[7],N_defined;extern f32*N_buffers[6];
void func_15109FB8(u8*);void N_caller(u8*);void N_fail(void);void N_emit(const void*,u32);void N_public(void);void N_prepare(void);u32 N_csr(void);void N_setcsr(u32);
'''
PROVIDERS=r'''
Wire N_wire;EffectArena N_effect;OwnerArena N_owner,N_other;Geometry N_geometry __attribute__((used,externally_visible));CallbackTables N_callbacks __attribute__((used,externally_visible));Mark N_mark;
u32 N_calls,N_counts[7],N_defined;f32*N_buffers[6];f32 D_800BE9A4;
RESOURCE_ALIASES
static void emit0(u8*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*);
static void emit1(u8*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*,OwnerEffectVector1368C0*);
static void update(u8*);
static u32 bits(f32 f){u32 n;memcpy(&n,&f,4);return n;}
static f32 floating(u32 n){f32 f;memcpy(&f,&n,4);return f;}
u32 N_csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
void N_setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
static u32 ownerWord(const u8*p){if(p==N_owner.bytes+16)return G_OWNER;if(p==N_other.bytes+16)return G_OTHER;N_fail();return 0;}
static void bind(u32 key,f32*p){if(N_buffers[key]&&N_buffers[key]!=p)N_fail();N_buffers[key]=p;}
static u32 pointer(const void*p){u32 v=(u32)p,i,n;if(!p)return 0;for(i=0;i<6;i++){n=i?12:64;if(N_buffers[i]&&v>=(u32)N_buffers[i]&&v<(u32)N_buffers[i]+n)return G_PRIVATE+(i?64+16*(i-1):0)+v-(u32)N_buffers[i];}if(p==(void*)&N_effect.value)return G_EFFECT;if(p==N_owner.bytes+16)return G_OWNER;if(p==N_other.bytes+16)return G_OTHER;if(v>=(u32)&N_geometry&&v<(u32)&N_geometry+264)return G_WEIGHTS+v-(u32)&N_geometry;N_fail();return 0;}
void N_public(void){u8 b[616];u32 v;memcpy(b,&N_effect,128);v=ownerWord(N_effect.value.state.owner);memcpy(b+56,&v,4);memcpy(b+128,&N_owner,96);memcpy(b+224,&N_other,96);memcpy(b+320,&N_mark,16);memcpy(b+336,&N_geometry,264);memcpy(b+600,&D_800BE9A4,4);if(N_callbacks.update[0]!=update||N_callbacks.emit[0]!=emit0||N_callbacks.emit[1]!=emit1)N_fail();v=G_UPDATE;memcpy(b+604,&v,4);v=G_EMIT0;memcpy(b+608,&v,4);v=G_EMIT1;memcpy(b+612,&v,4);N_emit(b,616);}
static void retained(u32*data){u32 i,j,at=0,n;for(i=0;i<6;i++){n=i?3:16;for(j=0;j<n;j++)data[at++]=(N_defined&(1U<<i))?bits(N_buffers[i][j]):0;}if(at!=31)N_fail();}
static void observe(u32 target,u32*args,u32 argc){u32 row[41]={0},i;row[0]=target;for(i=0;i<argc;i++)row[i+1]=args[i];row[8]=N_defined;retained(row+9);row[40]=N_csr();N_emit(row,164);N_public();N_calls++;N_mark.value=N_calls;}
static void effect(u32 type){u32 i;
if((N_wire.mutation&1)&&N_calls==1)N_effect.value.state.owner=N_other.bytes+16;
if((N_wire.mutation&2)&&type==1&&N_counts[1]==1)N_owner.bytes[16+59]^=3;
if((N_wire.mutation&4)&&type==2&&N_counts[2]==1)for(i=0;i<7;i++)N_geometry.points[i][1]=((s32)i-3)*4.5f;
if((N_wire.mutation&8)&&type==0&&N_counts[0]==1){N_geometry.weights[6]=floating(0x43afee94-1);N_geometry.weights[0]=floating(0x430a4b0a+1);}
if((N_wire.mutation&16)&&type==2&&N_counts[2]==2){N_buffers[5][1]=-7.25f;N_buffers[0][3]=7.5f;}
if((N_wire.mutation&32)&&(type==4||type==5))N_effect.value.state.emitCallback^=1;
if((N_wire.mutation&128)&&(type==4||type==5)&&N_counts[4]+N_counts[5]==1)N_effect.value.state.phase=2.0f;
if((N_wire.mutation&256)&&type==3)N_effect.value.state.updateCallback=0;
__asm__ volatile("":::"memory");}
static void finish(void){const u32 modes[4]={0,3,2,1};u32 rm=(N_wire.mutation&64)?(N_wire.rm+N_calls)&3:N_wire.rm;N_setcsr(0x1f80|(modes[rm]<<13));}
void func_1511490C(f32 matrix[4][4],u8*owner){u32 a[2],i,id;f32*p=&matrix[0][0];N_counts[1]++;bind(0,p);a[0]=pointer(matrix);a[1]=ownerWord(owner);observe(G_BUILD,a,2);effect(1);id=owner[59];for(i=0;i<16;i++)p[i]=(i/4==i%4?1.0f:0.0f)+(i+(id&7))/64.0f;p[12]=id/8.0f;p[13]=N_wire.seed/32.0f;p[14]=-(f32)id/16.0f;p[15]=1.0f;N_defined|=1;finish();}
f32 func_150ADA68(void){f32 out;N_counts[0]++;observe(G_RANDOM,0,0);effect(0);out=((N_wire.seed*13+(N_counts[0]-1)*19)%64)/64.0f;finish();return out;}
void func_150A7960(f32 matrix[4][4],f32 x,f32 y,f32 z,f32*outX,f32*outY,f32*outZ){u32 a[7],key,j;f32 result[3];N_counts[2]++;key=(N_counts[2]-1)%4;key=key==0?5:key==1?4:key==2?3:2;bind(key,outX);if(outY!=outX+1||outZ!=outX+2||&matrix[0][0]!=N_buffers[0])N_fail();a[0]=pointer(matrix);a[1]=bits(x);a[2]=bits(y);a[3]=bits(z);a[4]=pointer(outX);a[5]=pointer(outY);a[6]=pointer(outZ);observe(G_TRANSFORM,a,7);effect(2);for(j=0;j<3;j++)result[j]=((x*matrix[0][j]+y*matrix[1][j])+z*matrix[2][j])+matrix[3][j];*outX=result[0];*outY=result[1];*outZ=result[2];N_defined|=1U<<key;finish();}
s32 func_15145128(struct17*in,struct17*out,f32*length,f32*inverse){u32 a[4],words[3],i;if(in!=out||length||inverse)N_fail();bind(1,(f32*)in);N_defined|=2;N_counts[3]++;a[0]=pointer(in);a[1]=pointer(out);a[2]=a[3]=0;observe(G_NORMALIZE,a,4);effect(3);memcpy(words,in,12);for(i=0;i<3;i++)words[i]^=0x80000000U;memcpy(out,words,12);finish();return 1;}
static void emit(u32 type,u8*e,OwnerEffectVector1368C0*p,OwnerEffectVector1368C0*s,OwnerEffectVector1368C0*z,OwnerEffectVector1368C0*r,OwnerEffectVector1368C0*d){u32 a[6]={pointer(e),pointer(p),pointer(s),pointer(z),pointer(r),pointer(d)};N_counts[type]++;observe(type==4?G_EMIT0:G_EMIT1,a,6);effect(type);finish();}
static void emit0(u8*a,OwnerEffectVector1368C0*b,OwnerEffectVector1368C0*c,OwnerEffectVector1368C0*d,OwnerEffectVector1368C0*e,OwnerEffectVector1368C0*f){emit(4,a,b,c,d,e,f);}
static void emit1(u8*a,OwnerEffectVector1368C0*b,OwnerEffectVector1368C0*c,OwnerEffectVector1368C0*d,OwnerEffectVector1368C0*e,OwnerEffectVector1368C0*f){emit(5,a,b,c,d,e,f);}
static void update(u8*p){u32 a[1]={pointer(p)},values[31],i,sum=0;N_counts[6]++;observe(G_UPDATE,a,1);effect(6);if(N_defined){retained(values);for(i=0;i<31;i++)sum+=values[i];N_mark.checksum=sum;}finish();}
void N_prepare(void){const u8*b=N_wire.state;memcpy(&N_effect,b,128);memcpy(&N_owner,b+128,96);memcpy(&N_other,b+224,96);memcpy(&N_mark,b+320,16);memcpy(&N_geometry,b+336,264);memcpy(&D_800BE9A4,b+600,4);N_effect.value.state.owner=N_owner.bytes+16;N_callbacks.update[0]=update;N_callbacks.emit[0]=emit0;N_callbacks.emit[1]=emit1;memset(N_buffers,0,sizeof(N_buffers));memset(N_counts,0,sizeof(N_counts));N_defined=N_calls=0;__asm__ volatile("":::"memory");N_setcsr(N_wire.entryCSR);}
'''
CALLER='void N_caller(u8*p){void(*volatile fn)(u8*)=func_15109FB8;fn(p);}\n'
HARNESS=r'''
void N_fail(void){fprintf(stderr,"seed=%u mutation=%u call=%u csr=%x\n",N_wire.seed,N_wire.mutation,N_calls,N_csr());exit(42);}
void N_emit(const void*p,u32 n){const u8*b=p;while(n){int r;__asm__ volatile("int $0x80":"=a"(r):"a"(4),"b"(1),"c"(b),"d"(n):"memory");if(r<=0)exit(47);b+=r;n-=r;}}
__attribute__((used,externally_visible))int main(int argc,char**argv){FILE*f;u32 i,route,tail[3];if(argc!=2)return 44;f=fopen(argv[1],"rb");if(!f)return 45;for(i=0;i<512;i++){if(fread(&N_wire,sizeof(N_wire),1,f)!=1)return 46;for(route=0;route<2;route++){N_prepare();if(route)N_caller((u8*)&N_effect.value);else func_15109FB8((u8*)&N_effect.value);tail[0]=0;tail[1]=N_calls;tail[2]=N_csr();N_emit(tail,12);N_public();}}fclose(f);return 0;}
'''

def declarations(source):
    body=source[slice(*function_span(source,FN))]
    for a,b in sorted((function_span(source,name) for name in parse_object(O/'before-owner.o')[1]),reverse=True):source=source[:a]+source[b:]
    return source,body

def main():
    where=O/'native-sdk32-v15';assert where.parent==O and not where.exists();where.mkdir()
    root=Path(tempfile.mkdtemp(prefix='cbfd-n260-native-'));inputs,expected=n.wire()
    (where/'cases.bin').write_bytes(inputs);(where/'expected.bin.gz').write_bytes(gzip.compress(expected,mtime=0))
    decl,body=declarations((O/'selected-source-v11.c').read_text())
    names={k:getattr(g,k) for k in ('RANDOM','BUILD','TRANSFORM','NORMALIZE','EMIT0','EMIT1','UPDATE','EFFECT','OWNER','OTHER','WEIGHTS','PRIVATE')}
    header='#ifndef N260_CONTRACT_H\n#define N260_CONTRACT_H\n#include <ultra64.h>\n#include "structs.h"\n#include "native_runtime.h"\n'+decl+'\n'+''.join('#define G_'+k+' '+hex(v)+'u\n' for k,v in names.items())+EXTRA+'\n#endif\n'
    for suffix in ('runtime.c','runtime.h'):
        text=(TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)).read_text()
        old='memcpy(void *out, const void *in, unsigned n)' if suffix=='runtime.c' else 'memcpy(void *, const void *, unsigned)'
        assert text.count(old)==1;(where/('native_'+suffix)).write_text(text.replace(old,old.replace('unsigned','unsigned long')))
    (where/'contract.h').write_text(header)
    aliases='__asm__('+json.dumps('.globl D_800A2504\n.set D_800A2504,N_geometry\n.globl D_800A251C\n.set D_800A251C,N_geometry+24\n.globl D_800A2568\n.set D_800A2568,N_geometry+100\n.globl D_800A25BC\n.set D_800A25BC,N_geometry+184\n.globl D_80088C60\n.set D_80088C60,N_callbacks\n.globl D_80088C64\n.set D_80088C64,N_callbacks+4\n')+');'
    for name,text in (('providers',PROVIDERS.replace('RESOURCE_ALIASES',aliases)),('caller',CALLER),('harness',HARNESS)):(where/(name+'.c')).write_text('#include "contract.h"\n'+text)
    flags=['-m32','-msse2','-mfpmath=sse','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector',
           '-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-fstrict-aliasing','-fno-builtin',
           '-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch',
           '-I'+str(R/'conker/include'),'-I'+str(R/'conker/include/2.0L'),'-I'+str(where)]
    rows=[]
    def run(name,options,text=body,positive=True):
        src=where/(name+'-target.c');src.write_text('#include "contract.h"\n'+text);binary=where/(name+'.elf')
        cmd=['gcc',*flags,*options,str(src),*[str(where/(p+'.c')) for p in ('providers','caller','harness','native_runtime')],'-o',str(binary)]
        q=subprocess.run(cmd,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-2500:]
        target=root/(name+'.elf');shutil.copyfile(binary,target);target.chmod(0o755);q=subprocess.run([str(target),str(where/'cases.bin')],capture_output=True)
        (where/(name+'-stderr.txt')).write_bytes(q.stderr);(where/(name+'-actual.bin.gz')).write_bytes(gzip.compress(q.stdout,mtime=0))
        same=q.returncode==0 and q.stdout==expected
        if positive and not same:
            i=next((i for i,(a,b) in enumerate(zip(q.stdout,expected)) if a!=b),min(len(q.stdout),len(expected)))
            (where/(name+'-first-difference.json')).write_text(json.dumps(dict(offset=i,actual_bytes=len(q.stdout),expected_bytes=len(expected),actual=q.stdout[max(0,i-24):i+32].hex(),expected=expected[max(0,i-24):i+32].hex(),exit_code=q.returncode),indent=2)+'\n')
            raise AssertionError(('Native transcript mismatch',name,q.returncode,i,q.stderr.decode()[-500:]))
        if not positive:assert q.returncode==0 and not same,('Ineffective or trapping source control',name,q.returncode)
        return dict(name=name,command=cmd,exit_code=q.returncode,complete_bytes=len(q.stdout),all_bytes_equal=same,source_sha256=sha(src),binary_sha256=sha(binary),transcript_sha256=hashlib.sha256(q.stdout).hexdigest())
    for name,opts in (('O0',['-O0']),('O2',['-O2']),('O3',['-O3']),('LTO',['-O2','-flto'])):
        rows.append(run(name,opts));print(json.dumps(dict(profile=name,passed=True,complete_bytes=len(expected))),flush=True)
    controls=[]
    for name,old,new in (
        ('threshold','state->phase > 1.0f','state->phase >= 1.0f'),
        ('owner','state = (OwnerMatrixEmissionState1368C0 *)(effect + 0x28);','state = (OwnerMatrixEmissionState1368C0 *)(effect + 0x28);\n    u8 *capturedOwner = state->owner;'),
        ('matrix','state = (OwnerMatrixEmissionState1368C0 *)(effect + 0x28);','state = (OwnerMatrixEmissionState1368C0 *)(effect + 0x28);\n    u8 built = 0;'),
        ('callback','state = (OwnerMatrixEmissionState1368C0 *)(effect + 0x28);','state = (OwnerMatrixEmissionState1368C0 *)(effect + 0x28);\n    s8 capturedCallback = state->emitCallback;'),
        ('point','point = &D_800A2568[segment];','point = &D_800A2568[(segment + 1) % 6];'),
        ('arguments','(effect, &position, &start, &end, &reference, &direction)','(effect, &position, &end, &start, &reference, &direction)')):
        assert old in body,name;changed=body.replace(old,new)
        if name=='owner':changed=changed.replace('func_1511490C(matrix, state->owner);','func_1511490C(matrix, capturedOwner);')
        if name=='matrix':changed=changed.replace('func_1511490C(matrix, state->owner);','if (!built) { func_1511490C(matrix, state->owner); built = 1; }')
        if name=='callback':changed=changed.replace('D_80088C64[state->emitCallback]','D_80088C64[capturedCallback]')
        controls.append(run('wrong-'+name,['-O2'],changed,False))
    report=dict(function=FN,cases_per_route_profile=512,executions=4096,profiles=rows,
                transcript_bytes_per_profile=len(expected),transcript_sha256=hashlib.sha256(expected).hexdigest(),
                complete_616_public_bytes_all_arguments_retained_matrix_vectors_and_FP_flags=True,
                actual_SDK32_shared_payload_union_vectors_matrix_and_aliased_geometry=True,
                direct_and_volatile_compatible_callback=True,strict_aliasing_UBSan_LTO_type_checks=True,
                six_effective_nontrapping_source_controls=controls,only_unwritten_private_objects_masked_before_definition=True,
                bounded_providers_only=True,source_installed=False,matching_credit=0)
    (O/'native-qualification-v15.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('profiles','six_effective_nontrapping_source_controls')}),flush=True)
    for p in root.iterdir():p.unlink()
    root.rmdir();return report

if __name__=='__main__':main()
