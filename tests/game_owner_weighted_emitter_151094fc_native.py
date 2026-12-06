"""SDK32 defined objects, aliased linker storage, retained buffers and complete transcripts."""
from tools.experiments.game_owner_weighted_emitter_151094fc_match import *
import gzip,shutil,tempfile
from tools.tests import game_owner_weighted_emitter_151094fc_models as g
pack=lambda values:struct.pack('<%dI'%len(values),*[g.U(x)for x in values])
def snapshot(m):
    pieces=[]
    for base,n,fields in((g.EFFECT-16,128,((30,2),(56,4),(64,4),(68,4))),(g.OWNER-16,544,((16,4),(484,4))),(g.OTHER-16,544,((16,4),(484,4))),(g.MATRIX,1280,()),(g.MARK,16,((0,4),)),(g.POINTS,192,tuple((j*4,4)for j in range(46))),(g.TIME,4,((0,4),)),(g.UPDATES,12,((0,4),(4,4),(8,4)))):
        b=bytearray(m[base+j]for j in range(n))
        for at,size in fields:b[at:at+size]=b[at:at+size][::-1]
        pieces.append(bytes(b))
    result=b''.join(pieces);assert len(result)==2720;return result
def mxcsr(csr):return 0x1f80|((0,3,2,1)[csr&3]<<13)|sum(1<<a for a,b in((5,2),(4,3),(3,4),(2,5),(0,6))if csr&(1<<b))
def wire():
    inputs=bytearray();expected=bytearray()
    for c in g.corpus():
        initial=g.fixture(c);assert len(g.public(initial,c))==2720
        inputs+=pack((c.seed,c.phase,c.rm,c.mutation,c.active,c.identity,c.matrix,c.emit,c.update,c.initial_phase,c.rate,c.time,mxcsr(g.initial_csr(c))))+snapshot(initial)
        final,obs,events,csr,segments=g.reference(initial,c)
        for route in range(2):
            for(t,args),values,m,env in obs:
                args=[g.VIRTUAL[x]if isinstance(x,str)else x for x in args];flat=[x for v in values for x in v]
                expected+=pack([t,*args,*([0]*(6-len(args))),*flat,*([0]*(15-len(flat))),mxcsr(env)])+snapshot(m)
            expected+=pack((0,len(obs),mxcsr(csr)))+snapshot(final)
    assert len(inputs)==512*2772;return bytes(inputs),bytes(expected)

EXTRA_HEADER=r'''
typedef struct {u8 prefix[14];s16 lifetime;u8 middle[24];OwnerEmissionState1368C0 state;} NativeEffect;
typedef struct {u8 low[16];NativeEffect value;u8 high[52];} EffectArena;
typedef struct {s32 active;u8 beforeId[55];u8 identity;u8 middle[408];u8*matrix;} NativeOwner;
typedef struct {u8 low[16];NativeOwner value;u8 high[56];} OwnerArena;
typedef struct {f32 points[7][3];f32 weights[7];f32 references[6][3];u8 tail[8];} Geometry;
typedef struct {void(*update[1])(u8*);void(*emit[2])(u8*,f32*,f32*,f32*,f32*,f32*);} CallbackTables;
typedef struct {u32 seed,phase,rm,mutation,active,identity,matrix,emit,update,initialPhase,rate,time,entryCSR;u8 state[2720];} Wire;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(f32)==4&&sizeof(struct17)==12,"SDK32 ABI");
_Static_assert(sizeof(OwnerEmissionState1368C0)==20&&__builtin_offsetof(OwnerEmissionState1368C0,phase)==8,"state layout");
_Static_assert(sizeof(NativeEffect)==60&&__builtin_offsetof(NativeEffect,state)==40&&__builtin_offsetof(NativeEffect,lifetime)==14,"effect layout");
_Static_assert(sizeof(NativeOwner)==472&&__builtin_offsetof(NativeOwner,identity)==59&&__builtin_offsetof(NativeOwner,matrix)==468,"owner layout");
_Static_assert(sizeof(EffectArena)==128&&sizeof(OwnerArena)==544&&sizeof(Geometry)==192&&sizeof(CallbackTables)==12&&sizeof(Wire)==2772,"complete wire and fences");
_Static_assert(__builtin_offsetof(Geometry,weights)==84&&__builtin_offsetof(Geometry,references)==112,"geometry aliases");
extern Wire N_wire;extern EffectArena N_effect;extern OwnerArena N_owner,N_other;extern u8 N_matrix[1280];extern Geometry N_geometry;extern CallbackTables N_callbacks;
extern struct NativeMark {u32 value;u8 tail[12];} N_mark;extern u32 N_calls,N_counts[6];extern f32*N_buffers[6];
void func_151094FC(u8*);void N_caller(u8*);void N_fail(void);void N_emit(const void*,u32);void N_public(void);u32 N_csr(void);void N_setcsr(u32);u32 N_bits(f32);f32 N_float(u32);void N_prepare(void);void N_reset(void);
'''
PROVIDERS=r'''
Wire N_wire;EffectArena N_effect;OwnerArena N_owner,N_other;u8 N_matrix[1280];Geometry N_geometry __attribute__((used,externally_visible));CallbackTables N_callbacks __attribute__((used,externally_visible));struct NativeMark N_mark;u32 N_calls,N_counts[6];f32*N_buffers[6];f32 D_800BE9A4;
__asm__(".globl D_800A24B0\n.set D_800A24B0,N_geometry\n.globl D_800A2504\n.set D_800A2504,N_geometry+84\n.globl D_800A251C\n.set D_800A251C,N_geometry+108\n.globl D_800A2520\n.set D_800A2520,N_geometry+112\n.globl D_80088C60\n.set D_80088C60,N_callbacks\n.globl D_80088C64\n.set D_80088C64,N_callbacks+4\n");
u32 N_bits(f32 v){u32 u;memcpy(&u,&v,4);return u;}
f32 N_float(u32 u){f32 v;memcpy(&v,&u,4);return v;}
u32 N_csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
void N_setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
static u32 nativeCSR(u32 mode){const u32 modes[4]={0,3,2,1};return 0x1f80|(modes[mode&3]<<13);}
static u32 ownerAddress(u8*p){if(p==(u8*)&N_owner.value)return G_OWNER;if(p==(u8*)&N_other.value)return G_OTHER;N_fail();return 0;}
static u32 pointer(const void*p){u32 v=(u32)p,j;if(!p)return 0;for(j=0;j<6;j++)if(p==N_buffers[j])return G_PRIVATE+j*16;if(p==(void*)&N_effect.value)return G_EFFECT;if(v>=(u32)N_matrix&&v<(u32)N_matrix+1280)return G_MATRIX+v-(u32)N_matrix;if(v>=(u32)&N_geometry&&v<(u32)&N_geometry+192)return G_POINTS+v-(u32)&N_geometry;N_fail();return 0;}
void N_public(void){u8 b[2720];u32 p,v;__asm__ volatile("":::"memory");memcpy(b,&N_effect,128);v=ownerAddress(N_effect.value.state.owner);memcpy(b+56,&v,4);memcpy(b+128,&N_owner,544);v=pointer(N_owner.value.matrix);memcpy(b+128+484,&v,4);memcpy(b+672,&N_other,544);v=pointer(N_other.value.matrix);memcpy(b+672+484,&v,4);memcpy(b+1216,N_matrix,1280);memcpy(b+2496,&N_mark,16);memcpy(b+2512,&N_geometry,192);memcpy(b+2704,&D_800BE9A4,4);v=G_UPDATE;memcpy(b+2708,&v,4);v=G_EMIT0;memcpy(b+2712,&v,4);v=G_EMIT1;memcpy(b+2716,&v,4);N_emit(b,2720);}
static void observe(u32 t,const void**args,u32 argc,const f32**vectors,u32 count){u32 row[23]={0},i,j;row[0]=t;for(i=0;i<argc;i++)row[1+i]=pointer(args[i]);for(i=0;i<count;i++)for(j=0;j<3;j++)row[7+i*3+j]=N_bits(vectors[i][j]);row[22]=N_csr();N_emit(row,92);N_public();N_calls++;N_mark.value=N_calls;}
static void bind(u32 slot,f32*p){if(N_buffers[slot]&&N_buffers[slot]!=p)N_fail();N_buffers[slot]=p;}
static void effect(u32 type){u32 i;if((N_wire.mutation&1)&&N_calls==1)N_effect.value.state.owner=(u8*)&N_other.value;if((N_wire.mutation&2)&&type==1&&N_counts[1]==1)N_owner.value.matrix=N_matrix+128;if((N_wire.mutation&4)&&type==1&&N_counts[1]==1)for(i=0;i<7;i++)N_geometry.points[i][1]=((s32)i-3)*4.5f;if((N_wire.mutation&8)&&type==0&&N_counts[0]==1){N_geometry.weights[6]=N_float(0x43afee94-1);N_geometry.weights[0]=N_float(0x430a4b0a+1);}if((N_wire.mutation&16)&&type==1&&N_counts[1]==2)N_buffers[5][1]=-7.25f;if((N_wire.mutation&32)&&(type==3||type==4))N_effect.value.state.emitCallback^=1;if((N_wire.mutation&128)&&(type==3||type==4)&&N_counts[3]+N_counts[4]==1)N_effect.value.state.phase=2.0f;if((N_wire.mutation&256)&&type==2)N_effect.value.state.updateCallback=0;__asm__ volatile("":::"memory");}
static void finish(void){N_setcsr(nativeCSR((N_wire.mutation&64)?(N_wire.rm+N_calls)&3:N_wire.rm));}
f32 func_150ADA68(void){f32 v;N_counts[0]++;observe(G_RANDOM,0,0,0,0);effect(0);v=((N_wire.seed*13+(N_counts[0]-1)*19)%64)/64.0f;finish();return v;}
void func_15143134(f32*in,f32*out,u8*matrix){const void*a[3]={in,out,matrix};const f32*v[1]={in};u32 slot,j;f32 result[3];N_counts[1]++;slot=(N_counts[1]-1)%4;if(slot==0){bind(0,in);bind(5,out);}else bind(slot==1?4:slot==2?3:2,out);observe(G_TRANSFORM,a,3,v,1);effect(1);for(j=0;j<3;j++)result[j]=in[j]+(((u32)matrix-(u32)N_matrix)/128+j+1)/4.0f;memcpy(out,result,12);finish();}
s32 func_15145128(struct17*in,struct17*out,f32*length,f32*inverse){const void*a[4]={in,out,length,inverse};const f32*v[1]={(f32*)in};u32 bits[3],j;if(in!=out||length||inverse)N_fail();bind(1,(f32*)in);N_counts[2]++;observe(G_NORMALIZE,a,4,v,1);effect(2);memcpy(bits,in,12);for(j=0;j<3;j++)bits[j]^=0x80000000u;memcpy(out,bits,12);finish();return 1;}
static void emit(u32 type,u8*effectPtr,f32*p,f32*s,f32*e,f32*r,f32*d){const void*a[6]={effectPtr,p,s,e,r,d};const f32*v[5]={p,s,e,r,d};if(p!=N_buffers[5]||s!=N_buffers[4]||e!=N_buffers[3]||r!=N_buffers[2]||d!=N_buffers[1])N_fail();N_counts[type]++;observe(type==3?G_EMIT0:G_EMIT1,a,6,v,5);effect(type);finish();}
static void emit0(u8*a,f32*b,f32*c,f32*d,f32*e,f32*f){emit(3,a,b,c,d,e,f);}
static void emit1(u8*a,f32*b,f32*c,f32*d,f32*e,f32*f){emit(4,a,b,c,d,e,f);}
static void update(u8*p){const void*a[1]={p};N_counts[5]++;observe(G_UPDATE,a,1,0,0);effect(5);finish();}
void N_reset(void){memset(N_buffers,0,sizeof(N_buffers));memset(N_counts,0,sizeof(N_counts));N_calls=0;N_callbacks.update[0]=update;N_callbacks.emit[0]=emit0;N_callbacks.emit[1]=emit1;}
void N_prepare(void){const u8*b=N_wire.state;u32 v;memcpy(&N_effect,b,128);memcpy(&N_owner,b+128,544);memcpy(&N_other,b+672,544);memcpy(N_matrix,b+1216,1280);memcpy(&N_mark,b+2496,16);memcpy(&N_geometry,b+2512,192);memcpy(&D_800BE9A4,b+2704,4);memcpy(&v,b+56,4);if(v!=G_OWNER)N_fail();N_effect.value.state.owner=(u8*)&N_owner.value;memcpy(&v,b+128+484,4);if(v!=G_MATRIX&&v)N_fail();N_owner.value.matrix=v?N_matrix:0;N_other.value.matrix=N_matrix+128;N_reset();__asm__ volatile("":::"memory");N_setcsr(N_wire.entryCSR);}
'''
CALLER='void N_caller(u8*p){void(*volatile fn)(u8*)=func_151094FC;fn(p);}\n'
HARNESS=r'''
void N_fail(void){fprintf(stderr,"seed=%u mutation=%u call=%u csr=%x\n",N_wire.seed,N_wire.mutation,N_calls,N_csr());exit(42);}
void N_emit(const void*p,u32 n){const u8*b=p;while(n){int r;__asm__ volatile("int $0x80":"=a"(r):"a"(4),"b"(1),"c"(b),"d"(n):"memory");if(r<=0)exit(47);b+=r;n-=r;}}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*file;u32 i,route,tail[3];if(argc!=2)return 44;file=fopen(argv[1],"rb");if(!file)return 45;for(i=0;i<512;i++){if(fread(&N_wire,sizeof(N_wire),1,file)!=1)return 46;for(route=0;route<2;route++){N_prepare();if(route)N_caller((u8*)&N_effect.value);else func_151094FC((u8*)&N_effect.value);tail[0]=0;tail[1]=N_calls;tail[2]=N_csr();N_emit(tail,12);N_public();}}fclose(file);return 0;}
'''
def main():
    where=O/'native-sdk32-v4';assert not where.exists();where.mkdir();root=Path(tempfile.mkdtemp(prefix='cbfd-n257-native-'));inputs,expected=wire();(where/'cases.bin').write_bytes(inputs);(where/'expected.bin.gz').write_bytes(gzip.compress(expected,mtime=0))
    source=(O/'candidate-v14.txt').read_text();a=source.index('/* Emit weighted');declarations=SOURCE_STATE+'\n'+source[:a];body=source[a:];assert source[:a]+body==source
    names=dict(RANDOM=g.RANDOM,TRANSFORM=g.TRANSFORM,NORMALIZE=g.NORMALIZE,EMIT0=g.EMIT0,EMIT1=g.EMIT1,UPDATE=g.UPDATE,OWNER=g.OWNER,OTHER=g.OTHER,EFFECT=g.EFFECT,MATRIX=g.MATRIX,POINTS=g.POINTS,PRIVATE=g.PRIVATE)
    header='#ifndef N257_CONTRACT_H\n#define N257_CONTRACT_H\n#include <ultra64.h>\n#include "structs.h"\n#include "native_runtime.h"\n'+declarations+'\n'+''.join('#define G_'+n+' '+hex(v)+'u\n'for n,v in names.items())+EXTRA_HEADER+'\n#endif\n'
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    (where/'contract.h').write_text(header)
    for name,text in(('providers',PROVIDERS),('caller',CALLER),('harness',HARNESS)):(where/(name+'.c')).write_text('#include "contract.h"\n'+text)
    flags=['-m32','-msse2','-mfpmath=sse','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-fstrict-aliasing','-fno-builtin','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-I'+str(R/'conker/include'),'-I'+str(R/'conker/include/2.0L'),'-I'+str(where)]
    rows=[]
    def run(name,options,text=body,positive=True):
        src=where/(name+'-target.c');src.write_text('#include "contract.h"\n'+text);binary=where/(name+'.elf');cmd=['gcc',*flags,*options,str(src),*[str(where/(n+'.c'))for n in('providers','caller','harness','native_runtime')],'-o',str(binary)];q=subprocess.run(cmd,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-2500:]
        target=root/(name+'.elf');shutil.copyfile(binary,target);target.chmod(0o755);q=subprocess.run([str(target),str(where/'cases.bin')],capture_output=True);(where/(name+'-stderr.txt')).write_bytes(q.stderr);(where/(name+'-actual.bin.gz')).write_bytes(gzip.compress(q.stdout,mtime=0));same=q.returncode==0 and q.stdout==expected
        if positive and not same:
            i=next((j for j,(a,b)in enumerate(zip(q.stdout,expected))if a!=b),min(len(q.stdout),len(expected)));(where/(name+'-first-difference.json')).write_text(json.dumps(dict(offset=i,actual_bytes=len(q.stdout),expected_bytes=len(expected),actual=q.stdout[max(0,i-24):i+32].hex(),expected=expected[max(0,i-24):i+32].hex(),exit_code=q.returncode),indent=2)+'\n');raise AssertionError(('Native transcript mismatch',name,q.returncode,i,q.stderr.decode()[-500:]))
        if not positive:assert not same,('Ineffective native source control',name)
        rows.append(dict(name=name,command=cmd,exit_code=q.returncode,transcript_bytes=len(q.stdout),transcript_sha256=hashlib.sha256(q.stdout).hexdigest(),positive=positive,agrees=same));print(json.dumps(rows[-1]),flush=True)
    for name,options in(('O0',['-O0']),('O2',['-O2']),('O3',['-O3']),('LTO',['-O3','-flto'])):run(name,options)
    bad=[]
    bad.append(('strict-threshold',body.replace('state->phase > 1.0f','state->phase >= 1.0f')))
    bad.append(('captured-owner',body.replace('*(u8 **)(owner + 0x1D4) + 0x240','*(u8 **)(state->owner + 0x1D4) + 0x240')))
    bad.append(('captured-matrix',body.replace('func_15143134(point[0], start, matrix);','func_15143134(point[0], start, *(u8 **)(owner + 0x1D4) + 0x240);')))
    bad.append(('live-callback',body.replace('        while (state->phase > 1.0f) {\n            remaining','        s8 cached = state->emitCallback;\n        while (state->phase > 1.0f) {\n            remaining').replace('D_80088C64[state->emitCallback]','D_80088C64[cached]')))
    bad.append(('weighted-link',body.replace('point = &D_800A24B0[segment];','point = &D_800A24B0[(segment + 1) % 6];')))
    bad.append(('callback-arguments',body.replace('(effect, position, start, end, reference, direction.xyz)','(effect, position, end, start, reference, direction.xyz)')))
    for name,text in bad:assert text!=body;run('wrong-'+name,['-O2'],text,False)
    row=dict(function=FN,cases=512,routes=2,profiles=4,executions=4096,complete_public_state_bytes=2720,exact_transcript_bytes=len(expected),all_seeded_public_bytes_all_callback_arguments_defined_named_vectors_and_FP_flags_at_every_call=True,real_32_bit_SDK_layout_and_pointer_callback_ABI=True,aliased_geometry_total_and_callback_tables=True,defined_objects_and_live_retained_buffers=True,opaque_provider_memory_barriers_not_target_barriers=True,strict_aliasing_UBSan_traps_and_LTO_type_checks=True,effective_source_controls=[n for n,_ in bad],bounded_providers_not_full_retail_helpers=True,source_installed=False,matching_credit=0,profiles_and_controls=rows)
    (O/'native-qualification-v4.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='profiles_and_controls'}),flush=True)
if __name__=='__main__':main()
