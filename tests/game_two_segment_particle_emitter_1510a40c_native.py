"""Actual SDK32 payload, descriptor and union arrays with complete bounded call transcripts."""
from tools.experiments.game_two_segment_particle_emitter_1510a40c_match import *
import gzip,shutil,tempfile
from tools.tests import game_two_segment_particle_emitter_1510a40c_native_model as n
g=n.g;

EXTRA=r'''
typedef struct{u8 prefix[14];s16 lifetime;u8 middle[24];OwnerParticleEmissionState1368C0 state;} NativeEffect;
typedef struct{u8 low[16];NativeEffect value;u8 high[52];} EffectArena;
typedef struct{s32 active;u8 beforeId[55];u8 identity;u8 middle[408];u8*matrix;} NativeOwner;
typedef struct{u8 low[16];NativeOwner value;u8 high[56];} OwnerArena;
typedef struct{f32 values[37];} Geometry;
typedef struct{u32 value,integers;u8 tail[8];} Mark;
typedef struct{u32 seed,phase,rm,mutation,active,identity,matrix,initialPhase,baseRate,rateRange,time,entryCSR;u8 state[3176];} Wire;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(f32)==4,"SDK32 ABI");
_Static_assert(sizeof(OwnerParticleEmissionState1368C0)==20&&__builtin_offsetof(OwnerParticleEmissionState1368C0,ownerId)==4&&__builtin_offsetof(OwnerParticleEmissionState1368C0,phase)==8&&__builtin_offsetof(OwnerParticleEmissionState1368C0,baseRate)==12&&__builtin_offsetof(OwnerParticleEmissionState1368C0,rateRange)==16,"shared state layout");
_Static_assert(sizeof(EffectArena)==128&&sizeof(NativeEffect)==60&&__builtin_offsetof(NativeEffect,state)==40,"real effect object");
_Static_assert(sizeof(OwnerArena)==544&&sizeof(NativeOwner)==472&&__builtin_offsetof(NativeOwner,identity)==59&&__builtin_offsetof(NativeOwner,matrix)==468,"real owner object");
_Static_assert(sizeof(SampledParticleDescriptor1368C0)==112&&__builtin_offsetof(SampledParticleDescriptor1368C0,lifetime)==10&&__builtin_offsetof(SampledParticleDescriptor1368C0,position)==48&&__builtin_offsetof(SampledParticleDescriptor1368C0,flags58)==88,"real particle descriptor");
_Static_assert(sizeof(OwnerEffectVector1368C0)==12&&_Alignof(OwnerEffectVector1368C0)==4&&sizeof(Geometry)==148&&sizeof(Wire)==3224,"actual unions and complete wire");
extern Wire N_wire;extern EffectArena N_effect;extern OwnerArena N_owner,N_other;extern Geometry N_geometry;extern Mark N_mark;
extern u8 N_matrix[1280],N_output[512];extern u32 N_calls,N_counts[5],N_defined;extern u8*N_buffers[6];
void func_1510A40C(u8*);void N_caller(u8*);void*N_copy(void*,const void*,u32);void N_fail(void);void N_emit(const void*,u32);void N_public(void);void N_prepare(void);u32 N_csr(void);void N_setcsr(u32);
'''

PROVIDERS=r'''
Wire N_wire;EffectArena N_effect;OwnerArena N_owner,N_other;Geometry N_geometry __attribute__((used,externally_visible));Mark N_mark;
u8 N_matrix[1280],N_output[512];u32 N_calls,N_counts[5],N_defined;u8*N_buffers[6];f32 D_800BE9A4;
RESOURCE_ALIASES
static u32 bits(f32 f){u32 v;memcpy(&v,&f,4);return v;}
static f32 floating(u32 v){f32 f;memcpy(&f,&v,4);return f;}
static u32 word(const void*p){u32 v;memcpy(&v,p,4);return v;}
static void putword(void*p,u32 v){memcpy(p,&v,4);}
static f32 getfloat(const void*p){f32 v;memcpy(&v,p,4);return v;}
static void putfloat(void*p,f32 v){memcpy(p,&v,4);}
u32 N_csr(void){return __builtin_ia32_stmxcsr();}
void N_setcsr(u32 v){__builtin_ia32_ldmxcsr((unsigned int)v);}
static void bind(u32 key,void*p){if(N_buffers[key]&&N_buffers[key]!=(u8*)p)N_fail();N_buffers[key]=(u8*)p;}
static u32 pointer(const void*p){u32 v=(u32)p,i,n;const u32 sizes[6]={12,12,12,12,112,4},offsets[6]={0,12,24,36,48,160};
 if(!p)return 0;
 for(i=0;i<6;i++)if(N_buffers[i]){n=sizes[i];if(v>=(u32)N_buffers[i]&&v<(u32)N_buffers[i]+n)return G_PRIVATE+offsets[i]+v-(u32)N_buffers[i];}
 if(v>=(u32)&N_effect&&v<(u32)&N_effect+128)return G_EFFECT-16+v-(u32)&N_effect;
 if(v>=(u32)&N_owner&&v<(u32)&N_owner+544)return G_OWNER-16+v-(u32)&N_owner;
 if(v>=(u32)&N_other&&v<(u32)&N_other+544)return G_OTHER-16+v-(u32)&N_other;
 if(v>=(u32)N_matrix&&v<(u32)N_matrix+1280)return G_MATRIX+v-(u32)N_matrix;
 if(v>=(u32)N_output&&v<(u32)N_output+512)return G_OUTPUT+v-(u32)N_output;
 if(v>=(u32)&N_geometry&&v<(u32)&N_geometry+148)return G_GEOMETRY+v-(u32)&N_geometry;
 N_fail();return 0;
}
void N_public(void){u8 b[3176];u32 v;
 memcpy(b,&N_effect,128);v=pointer(N_effect.value.state.owner);memcpy(b+56,&v,4);
 memcpy(b+128,&N_owner,544);v=pointer(N_owner.value.matrix);memcpy(b+612,&v,4);
 memcpy(b+672,&N_other,544);v=pointer(N_other.value.matrix);memcpy(b+1156,&v,4);
 memcpy(b+1216,N_matrix,1280);memcpy(b+2496,N_output,512);memcpy(b+3008,&N_mark,16);
 memcpy(b+3024,&N_geometry,148);memcpy(b+3172,&D_800BE9A4,4);N_emit(b,3176);
}
static u32 unwritten(u32 p){return(p>=0x5c&&p<0x60)||(p>=0x66&&p<0x70);}
static void observe(u32 target,const u32*args,u32 argc){u32 row[8]={0},i,j,at=0,escaped=0;u8 data[164]={0};const u32 sizes[6]={12,12,12,12,112,4};
 row[0]=target;for(i=0;i<argc;i++)row[1+i]=args[i];
 for(i=0;i<6;i++){if(N_buffers[i])escaped|=1U<<i;for(j=0;j<sizes[i];j++)if(N_buffers[i]&&(N_defined&(1U<<i))&&!(i==4&&unwritten(j)))data[at+j]=N_buffers[i][j];at+=sizes[i];}
 if(at!=164)N_fail();row[6]=escaped;row[7]=N_defined&escaped;N_emit(row,32);N_emit(data,164);i=N_csr();N_emit(&i,4);N_public();
 N_calls++;N_mark.value=N_calls;N_mark.integers=N_counts[1];
}
static void effect(u32 type){u8*e=(u8*)&N_effect.value;
 if((N_wire.mutation&1)&&N_calls==1)N_effect.value.state.owner=(u8*)&N_other.value;
 if((N_wire.mutation&2)&&type==2&&N_counts[2]==1)N_owner.value.matrix=N_matrix+128;
 if((N_wire.mutation&4)&&type==2&&N_counts[2]==1)N_geometry.values[4]=-3.25f;
 if((N_wire.mutation&8)&&type==0&&N_counts[0]==1){N_effect.value.state.baseRate=.03125f;N_effect.value.state.rateRange=.125f;D_800BE9A4=1.0f;}
 if((N_wire.mutation&16)&&type==3&&N_counts[3]==1){putfloat(N_buffers[0]+8,-7.25f);putfloat(N_buffers[3],.875f);putword(N_buffers[4]+88,word(N_buffers[4]+88)^0x2000);e[1]^=0x83;e[12]^=0x85;}
 if((N_wire.mutation&32)&&type==3&&N_counts[3]==1){putfloat(N_matrix+576,.25f);N_geometry.values[36]=.125f;}
 if((N_wire.mutation&128)&&type==3&&N_counts[3]==1)N_effect.value.state.phase=1.5f;
 if((N_wire.mutation&256)&&type==3&&N_counts[3]==2&&N_buffers[5])putfloat(N_buffers[5],-.25f);
 if((N_wire.mutation&512)&&type==2&&N_counts[2]==4)N_effect.value.state.phase=.5f;
 __asm__ volatile("":::"memory");
}
static void finish(void){const u32 modes[4]={0,3,2,1};u32 rm=(N_wire.mutation&64)?(N_wire.rm+N_calls)&3:N_wire.rm;N_setcsr(0x1f80|(modes[rm]<<13));}
__attribute__((noipa)) f32 func_150ADA68(void){f32 out;N_counts[0]++;observe(G_FRANDOM,0,0);effect(0);out=((N_wire.seed*13+(N_counts[0]-1)*19)%64)/64.0f;finish();return out;}
__attribute__((noipa)) s32 func_150ADA20(void){u32 out;N_counts[1]++;observe(G_IRANDOM,0,0);effect(1);out=N_wire.seed*0x9e3779b9UL+N_counts[1]*0x7f4a7c15UL;finish();return(s32)out;}
__attribute__((noipa)) void func_15143134(f32*in,f32*out,u8*matrix){u32 args[3],key,j;f32 values[3];N_counts[2]++;key=(N_counts[2]-1)%4;bind(key,out);args[0]=pointer(in);args[1]=pointer(out);args[2]=pointer(matrix);observe(G_TRANSFORM,args,3);effect(2);
 for(j=0;j<3;j++)values[j]=in[j]*getfloat(matrix+4*j)+getfloat(matrix+12+4*j);
 memcpy(out,values,12);N_defined|=1U<<key;finish();
}
__attribute__((noipa)) void*func_15130374(void*packet,u8 mode,s32 payload,u8 slot,s32 context){u32 args[5],i;u8*out=0;N_counts[3]++;bind(4,packet);N_defined|=16;args[0]=pointer(packet);args[1]=mode;args[2]=payload;args[3]=slot;args[4]=context;observe(G_ALLOCATE,args,5);effect(3);
 if((N_wire.seed+N_counts[3])%5){out=N_output+192*(N_counts[3]&1);putword(out,0x51000000|N_counts[3]);for(i=0;i<112;i++)if(!unwritten(i))out[40+i]=((u8*)packet)[i];}
 finish();return out;
}
__attribute__((noipa)) void*N_copy(void*out,const void*in,u32 size){u32 args[3];if(size!=4)N_fail();N_counts[4]++;bind(5,(void*)in);N_defined|=32;args[0]=pointer(out);args[1]=pointer(in);args[2]=size;observe(G_COPY,args,3);effect(4);memcpy(out,in,size);finish();return out;}
void N_prepare(void){const u8*b=N_wire.state;
 memcpy(&N_effect,b,128);memcpy(&N_owner,b+128,544);memcpy(&N_other,b+672,544);memcpy(N_matrix,b+1216,1280);memcpy(N_output,b+2496,512);memcpy(&N_mark,b+3008,16);memcpy(&N_geometry,b+3024,148);memcpy(&D_800BE9A4,b+3172,4);
 N_effect.value.state.owner=(u8*)&N_owner.value;N_owner.value.matrix=N_wire.matrix?N_matrix+128*(N_wire.matrix-1):0;N_other.value.matrix=N_matrix+128;
 memset(N_buffers,0,sizeof(N_buffers));memset(N_counts,0,sizeof(N_counts));N_calls=N_defined=0;__asm__ volatile("":::"memory");N_setcsr(N_wire.entryCSR);
}
'''

CALLER='void N_caller(u8*p){void(*volatile fn)(u8*)=func_1510A40C;fn(p);}\n'
HARNESS=r'''
void N_fail(void){fprintf(stderr,"seed=%u mutation=%u call=%u csr=%x\n",N_wire.seed,N_wire.mutation,N_calls,N_csr());exit(42);}
void N_emit(const void*p,u32 n){const u8*b=p;while(n){int r;__asm__ volatile("int $0x80":"=a"(r):"a"(4),"b"(1),"c"(b),"d"(n):"memory");if(r<=0)exit(47);b+=r;n-=r;}}
__attribute__((used,externally_visible))int main(int argc,char**argv){FILE*f;u32 i,route,tail[3];if(argc!=2)return 44;f=fopen(argv[1],"rb");if(!f)return 45;
 for(i=0;i<N_CASES;i++){if(fread(&N_wire,sizeof(N_wire),1,f)!=1)return 46;for(route=0;route<2;route++){N_prepare();if(route)N_caller((u8*)&N_effect.value);else func_1510A40C((u8*)&N_effect.value);tail[0]=0;tail[1]=N_calls;tail[2]=N_csr();N_emit(tail,12);N_public();}}
 fclose(f);return 0;}
'''

def declarations(source):
    body=source[slice(*function_span(source,FN))]
    for a,b in sorted((function_span(source,name)for name in parse_object(O/'before-owner.o')[1]),reverse=True):source=source[:a]+source[b:]
    return source,body

def main():
    where=O/'native-sdk32-v23';assert not where.exists();where.mkdir();root=Path(tempfile.mkdtemp(prefix='cbfd-n261-native-'));inputs,expected,cases=n.wire()
    (where/'cases.bin').write_bytes(inputs);(where/'expected.bin.gz').write_bytes(gzip.compress(expected,mtime=0));decl,body=declarations((O/'selected-source-v16.c').read_text())
    names={k:getattr(g,k)for k in('FRANDOM','IRANDOM','TRANSFORM','ALLOCATE','COPY','EFFECT','OWNER','OTHER','MATRIX','OUTPUT','GEOMETRY','PRIVATE')}
    header='#ifndef N261_CONTRACT_H\n#define N261_CONTRACT_H\n#include <ultra64.h>\n#include "structs.h"\n#include "native_runtime.h"\n'+decl+'\n'+''.join('#define G_'+k+' '+hex(v)+'u\n'for k,v in names.items())+'#define N_CASES '+str(cases)+'\n'+EXTRA+'\n#endif\n'
    for suffix in('runtime.c','runtime.h'):
        text=(TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)).read_text();old='memcpy(void *out, const void *in, unsigned n)'if suffix=='runtime.c'else'memcpy(void *, const void *, unsigned)';assert text.count(old)==1
        (where/('native_'+suffix)).write_text(text.replace(old,old.replace('unsigned','unsigned long')))
    (where/'contract.h').write_text(header)
    aliases='__asm__('+json.dumps(''.join('.globl '+name+'\n.set '+name+',N_geometry'+('+'+str(offset)if offset else'')+'\n'for name,offset in(('D_800A2604',0),('D_800A2610',12),('D_800A261C',24),('D_800A2628',36),('D_800A2684',128),('D_800A2688',132),('D_800A268C',136),('D_800A2690',140),('D_800A2694',144))))+');'
    for name,text in(('providers',PROVIDERS.replace('RESOURCE_ALIASES',aliases)),('caller',CALLER),('harness',HARNESS)):(where/(name+'.c')).write_text('#include "contract.h"\n'+text)
    flags=['-m32','-msse2','-mfpmath=sse','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-fstrict-aliasing','-fno-builtin','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-Werror=attributes','-I'+str(R/'conker/include'),'-I'+str(R/'conker/include/2.0L'),'-I'+str(where)]
    def run(name,options,text=body,positive=True):
        src=where/(name+'-target.c');src.write_text('#include "contract.h"\n#define memcpy N_copy\n'+text);binary=where/(name+'.elf')
        cmd=['gcc',*flags,*options,str(src),*[str(where/(p+'.c'))for p in('providers','caller','harness','native_runtime')],'-o',str(binary)]
        q=subprocess.run(cmd,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3500:]
        target=root/(name+'.elf');shutil.copyfile(binary,target);target.chmod(0o755);q=subprocess.run([str(target),str(where/'cases.bin')],capture_output=True);(where/(name+'-stderr.txt')).write_bytes(q.stderr)
        same=q.returncode==0 and q.stdout==expected
        # Keep a complete successful transcript once; every profile is compared
        # byte-for-byte in memory and records its independently executed digest.
        if positive and name=='O0':(where/'complete-actual-O0.bin.gz').write_bytes(gzip.compress(q.stdout,mtime=0))
        if positive and not same:
            i=next((i for i,(a,b)in enumerate(zip(q.stdout,expected))if a!=b),min(len(q.stdout),len(expected)));(where/(name+'-actual-failure.bin.gz')).write_bytes(gzip.compress(q.stdout,mtime=0));(where/(name+'-first-difference.json')).write_text(json.dumps(dict(offset=i,actual_bytes=len(q.stdout),expected_bytes=len(expected),actual=q.stdout[max(0,i-24):i+32].hex(),expected=expected[max(0,i-24):i+32].hex(),exit_code=q.returncode),indent=2)+'\n');raise AssertionError(('Native transcript mismatch',name,q.returncode,i,q.stderr.decode()[-600:]))
        if not positive:assert q.returncode==0 and not same,('Ineffective or trapping control',name,q.returncode)
        return dict(name=name,command=cmd,exit_code=q.returncode,complete_bytes=len(q.stdout),all_bytes_equal=same,source_sha256=sha(src),binary_sha256=sha(binary),transcript_sha256=hashlib.sha256(q.stdout).hexdigest())
    rows=[]
    for name,opts in(('O0',['-O0']),('O2',['-O2']),('O3',['-O3']),('LTO',['-O2','-flto'])):
        rows.append(run(name,opts));print(json.dumps(dict(profile=name,passed=True,complete_bytes=len(expected))),flush=True)
    controls=[]
    for name in('threshold','live-owner','signed-identity','first-iteration','side','cached-phase','extra','rebuild'):
        changed=body
        if name=='threshold':changed=changed.replace('state->phase > 1.0f','state->phase >= 1.0f')
        elif name=='live-owner':
            old='    if (state->phase > 1.0f &&';assert old in changed;changed=changed.replace(old,'    owner = state->owner;\n'+old)
        elif name=='signed-identity':changed=changed.replace('state->ownerId != owner[0x3B]','(s8)state->ownerId != owner[0x3B]')
        elif name=='first-iteration':changed=changed.replace('        do {','        while (state->phase > 1.0f) {').replace('        } while (state->phase > 1.0f);','        }')
        elif name=='side':changed=changed.replace('(func_150ADA20() & 1) != 0','func_150ADA20() != 0')
        elif name=='cached-phase':
            old='            created = (u8 *)func_15130374';assert old in changed;changed=changed.replace(old,'            f32 cachedPhase = state->phase;\n'+old).replace('            state->phase -= 1.0f;','            state->phase = cachedPhase - 1.0f;',1)
        elif name=='extra':changed=changed.replace('extra = D_800A268C;','extra = D_800A268C + 1.0f;')
        else:
            a=changed.index('        func_15143134(D_800A2604');b=changed.index('        extra = D_800A268C;',a);block=changed[a:b];changed=changed[:a]+changed[b:];changed=changed.replace('        do {','        do {\n'+''.join('    '+line+'\n'for line in block.splitlines()),1)
        assert changed!=body,name;controls.append(run('wrong-'+name,['-O2'],changed,False))
    dis=subprocess.check_output(['objdump','-d',str(where/'LTO.elf')]).decode();(where/'LTO-complete-disassembly.txt').write_text(dis)
    required=('func_150ADA68','func_150ADA20','func_15143134','func_15130374','N_copy')
    for helper in required:assert re.search(r'\bcall\s+[^\n]*<'+helper+r'>',dis),('Opaque helper call disappeared under LTO',helper)
    assert '__attribute__'not in body
    row=dict(modeled_helpers_opaque_to_IPA=True,target_and_caller_LTO_and_type_checks_retained=True,actual_LTO_calls_to_all_five_providers_verified=True,recovered_target_source_has_no_optimization_attributes=True,function=FN,cases_per_route_profile=cases,executions=cases*8,profiles=rows,transcript_bytes_per_profile=len(expected),transcript_sha256=hashlib.sha256(expected).hexdigest(),complete_3176_public_bytes_arguments_escaped_defined_private_objects_and_FP_flags=True,actual_SDK32_payload_owner_descriptor_union_arrays_and_geometry=True,direct_and_volatile_compatible_routes=True,strict_aliasing_UBSan_LTO_type_checks=True,eight_effective_nontrapping_source_controls=controls,unescaped_objects_unobserved_and_only_14_unwritten_descriptor_bytes_masked=True,no_private_reads_after_target_return=True,bounded_providers_only=True,source_installed=False,matching_credit=0)
    (O/'native-qualification-v23.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k not in('profiles','eight_effective_nontrapping_source_controls')}),flush=True)
    for p in root.iterdir():p.unlink()
    root.rmdir();return row

if __name__=='__main__':main()
