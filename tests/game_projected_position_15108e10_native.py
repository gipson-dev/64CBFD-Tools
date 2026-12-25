"""Defined SDK32 owner/model/node objects and complete call/state/FP transcripts."""
from pathlib import Path
import gzip,hashlib,json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_projected_position_15108e10_match as p;from tools.tests import game_projected_position_15108e10_models as g
def pack(v):return struct.pack('<%dI'%len(v),*[g.U(x)for x in v])
def swap(b,o,n):b[o:o+n]=b[o:o+n][::-1]
def state(m):
    b=bytearray(g.data(m,g.OWNER-16,64))
    for off,n in((32,2),(36,4),(40,4)):swap(b,off,n)
    result=bytes(b)
    for a in(g.MODEL,g.ALT_MODEL):
        b=bytearray(g.data(m,a-16,544));swap(b,96,4)
        for base in(264,328):
            for j in range(5):swap(b,base+4*j,4)
        result+=bytes(b)
    for a in(g.TARGET,g.ALT_TARGET):
        b=bytearray(g.data(m,a-16,64))
        for off in(30,32,34):swap(b,off,2)
        result+=bytes(b)
    result+=pack((g.read(m,g.MARK),))+g.data(m,g.MARK+4,28)+pack((g.read(m,g.SCALE),));assert len(result)==1316;return result
def mxcsr(csr):
    flags=sum(1<<a for a,b in((5,2),(4,3),(3,4),(2,5),(0,6))if csr&(1<<b))
    return 0x1f80|((0,3,2,1)[csr&3]<<13)|flags
def cases():return list(g.corpus())[:512]
def wire():
    inputs=bytearray();expected=bytearray();types={g.ROTATE:1,g.TRANSFORM:2,g.RAY:3};rounding=set()
    for c in cases():
        initial=g.fixture(c);final,calls,obs,events,csr,value=g.reference(initial,c)
        inputs+=pack((c.seed,c.mutation,c.rm,c.hit,c.model,c.offset,c.mode,*c.matrix,*c.projected,*c.position,*c.projected_after,*c.matrix_after,mxcsr(g.initial_csr(c))))+state(initial)
        for route in range(2):
            for(t,a),(m,payload,callcsr)in zip(calls,obs):
                a=list(a);private=bytes(128)
                if t==g.ROTATE:a[0]=0
                elif t==g.TRANSFORM:
                    a[0]=a[4]=a[5]=a[6]=0;private=pack(struct.unpack('>16I',payload[0]))+bytes(64);rounding.add((payload[0],mxcsr(callcsr)))
                else:
                    a[8]=a[9]=a[10]=0;private=pack(struct.unpack('>16I',payload[0]))+pack(struct.unpack('>3I',payload[1]))+bytes(52)
                expected+=pack((types[t],*a,*([0]*(15-len(a))),mxcsr(callcsr)))+private+state(m)
            expected+=pack((value,mxcsr(csr),len(calls)))+state(final)
    assert len(inputs)==512*1512 and len(rounding)>4;return bytes(inputs),bytes(expected),len(rounding)

HEADER=r'''
#ifndef N255_CONTRACT_H
#define N255_CONTRACT_H
#include <ultra64.h>
#include "native_runtime.h"
typedef struct {f32 x,y,z;} ProjectedPoint15108E10;
typedef struct {u8 prefix[14],flags;s8 callback;s16 timer;u16 reserved12;u8*target;u8*model;u8 tail[4];} ProjectionOwner;
typedef struct {f32 x,z,phase0,phase1,height;u8 middle[12],mode,tail[3];} ProjectionState;
typedef struct {u8 head[80];s32 stateOffset;u8 middle[164];ProjectionState first;u8 gap[28];ProjectionState second;u8 tail[164];} ProjectionModel;
typedef struct {u8 prefix[9],mode,reserved0A[4];s16 x,y,z;u8 tail[12];} ProjectionNode;
typedef struct {u8 low[16];ProjectionOwner value;u8 high[16];} OwnerArena;
typedef struct {u8 low[16];ProjectionModel value;u8 high[16];} ModelArena;
typedef struct {u8 low[16];ProjectionNode value;u8 high[16];} NodeArena;
typedef struct {u32 seed,mutation,rm,hit,model,offset,mode,matrix[16],projected[3],position[3],projectedAfter[3],matrixAfter[16],entryCSR;u8 state[1316];} Wire;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(s16)==2&&sizeof(ProjectionOwner)==32,"SDK32 owner");
_Static_assert(__builtin_offsetof(ProjectionOwner,target)==20&&__builtin_offsetof(ProjectionOwner,model)==24&&__builtin_offsetof(ProjectionOwner,timer)==16,"owner fields");
_Static_assert(sizeof(ProjectionState)==36&&__builtin_offsetof(ProjectionState,mode)==32&&__builtin_offsetof(ProjectionState,height)==16,"state fields");
_Static_assert(sizeof(ProjectionModel)==512&&__builtin_offsetof(ProjectionModel,stateOffset)==80&&__builtin_offsetof(ProjectionModel,first)==248&&__builtin_offsetof(ProjectionModel,second)==312,"captured states");
_Static_assert(sizeof(ProjectionNode)==32&&__builtin_offsetof(ProjectionNode,x)==14&&__builtin_offsetof(ProjectionNode,mode)==9,"node fields");
_Static_assert(sizeof(OwnerArena)==64&&sizeof(ModelArena)==544&&sizeof(NodeArena)==64&&sizeof(Wire)==1512,"complete state wire and fences");
extern Wire N255_wire;extern OwnerArena N255_owner;extern ModelArena N255_models[2];extern NodeArena N255_targets[2];extern ProjectionState*N255_state;extern u32 N255_mark,N255_call;extern u8 N255_markTail[28];extern f32 D_800A2494;
s32 func_15108E10(u8*);void func_150A8050(f32[4][4],f32,f32,f32);void func_150A7960(f32[4][4],f32,f32,f32,f32*,f32*,f32*);
s32 func_150AC9C0(f32,f32,f32,f32,f32,f32,s32,void*,f32*,f32*,f32*,f32*,s32*,s32,f32);
s32 N255_caller(void);void N255_fail(void);void N255_emit(const void*,u32);u32 N255_csr(void);void N255_setcsr(u32);u32 N255_bits(f32);void N255_finish(void);void N255_public(void);void N255_reset_retained(void);
#endif
'''
PROVIDERS=r'''
Wire N255_wire;OwnerArena N255_owner;ModelArena N255_models[2];NodeArena N255_targets[2];ProjectionState*N255_state;u32 N255_mark,N255_call;u8 N255_markTail[28];f32 D_800A2494;
static f32(*matrixHeld)[4];static f32*projectedHeld[3];
void N255_reset_retained(void){matrixHeld=0;projectedHeld[0]=projectedHeld[1]=projectedHeld[2]=0;}
u32 N255_csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
void N255_setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
u32 N255_bits(f32 f){u32 v;memcpy(&v,&f,4);return v;}
static u32 mxcsr(u32 c){static const u32 mode[4]={0,3,2,1};return 0x1f80|(mode[c&3]<<13)|((c&4)?32:0)|((c&8)?16:0)|((c&16)?8:0)|((c&32)?4:0)|((c&64)?1:0);}
static void snapshot(u8*out){u32 v;memcpy(out,&N255_owner,64);if(N255_owner.value.target==(u8*)&N255_targets[0].value)v=0x230000;else if(N255_owner.value.target==(u8*)&N255_targets[1].value)v=0x240000;else N255_fail();memcpy(out+36,&v,4);if(N255_owner.value.model==(u8*)&N255_models[0].value)v=0x210000;else if(N255_owner.value.model==(u8*)&N255_models[1].value)v=0x220000;else N255_fail();memcpy(out+40,&v,4);memcpy(out+64,N255_models,1088);memcpy(out+1152,N255_targets,128);memcpy(out+1280,&N255_mark,4);memcpy(out+1284,N255_markTail,28);memcpy(out+1312,&D_800A2494,4);}
void N255_public(void){u8 b[1316];snapshot(b);N255_emit(b,1316);}
static void observe(u32 type,const u32*a,u32 n){u32 row[17]={0},j;u8 b[128]={0};row[0]=type;for(j=0;j<n;j++)row[j+1]=a[j];row[16]=N255_csr();if(N255_call>=1){if(!matrixHeld)N255_fail();memcpy(b,matrixHeld,64);}if(N255_call>=2){for(j=0;j<3;j++){if(!projectedHeld[j])N255_fail();memcpy(b+64+4*j,projectedHeld[j],4);}}N255_emit(row,68);N255_emit(b,128);N255_public();N255_call++;N255_mark++;}
static void effect(void){u32 n=N255_call;if(N255_wire.mutation&1)N255_owner.value.target=(u8*)&N255_targets[n&1].value;if(N255_wire.mutation&2){N255_owner.value.model=(u8*)&N255_models[n&1].value;N255_models[n&1].value.stateOffset=(n&1)?64:0;}if(N255_wire.mutation&4){N255_state->height=(N255_wire.seed%11+n)/4.0f;N255_state->mode=(u8)(N255_wire.mode+n-3);}if(N255_wire.mutation&8)D_800A2494=(n+N255_wire.seed%17+1)/8.0f;}
void N255_finish(void){N255_setcsr(mxcsr(((N255_wire.rm+N255_call)&3)|((N255_call&31)<<2)));}
void func_150A8050(f32 matrix[4][4],f32 x,f32 y,f32 z){u32 a[4]={0,N255_bits(x),N255_bits(y),N255_bits(z)};observe(1,a,4);effect();matrixHeld=matrix;memcpy(matrix,N255_wire.matrix,64);N255_finish();}
void func_150A7960(f32 matrix[4][4],f32 x,f32 y,f32 z,f32*outX,f32*outY,f32*outZ){u32 a[7]={0,N255_bits(x),N255_bits(y),N255_bits(z),0,0,0};if(matrix!=matrixHeld)N255_fail();observe(2,a,7);effect();projectedHeld[0]=outX;projectedHeld[1]=outY;projectedHeld[2]=outZ;memcpy(outX,N255_wire.projected,4);memcpy(outY,N255_wire.projected+1,4);memcpy(outZ,N255_wire.projected+2,4);if(N255_wire.mutation&32)memcpy(matrixHeld,N255_wire.matrixAfter,64);N255_finish();}
s32 func_150AC9C0(f32 x,f32 y,f32 z,f32 dx,f32 dy,f32 dz,s32 option,void*excluded,f32*outX,f32*outY,f32*outZ,f32*normal,s32*material,s32 flags,f32 range){u32 a[15]={N255_bits(x),N255_bits(y),N255_bits(z),N255_bits(dx),N255_bits(dy),N255_bits(dz),(u32)option,(u32)excluded,0,0,0,(u32)normal,(u32)material,(u32)flags,N255_bits(range)},j;observe(3,a,15);effect();memcpy(outX,N255_wire.position,4);memcpy(outY,N255_wire.position+1,4);memcpy(outZ,N255_wire.position+2,4);if(N255_wire.mutation&16)for(j=0;j<3;j++)memcpy(projectedHeld[j],N255_wire.projectedAfter+j,4);N255_finish();return(s32)N255_wire.hit;}
'''
CALLER=r'''
s32 N255_caller(void){s32(*volatile fn)(u8*)=func_15108E10;return fn((u8*)&N255_owner.value);}
'''
HARNESS=r'''
void N255_fail(void){fprintf(stderr,"seed=%u mutation=%u call=%u csr=%x\n",N255_wire.seed,N255_wire.mutation,N255_call,N255_csr());exit(42);}
void N255_emit(const void*p,u32 n){const u8*b=p;while(n){int r;__asm__ volatile("int $0x80":"=a"(r):"a"(4),"b"(1),"c"(b),"d"(n):"memory");if(r<=0)exit(47);b+=r;n-=r;}}
static void prepare(void){const u8*b=N255_wire.state;memcpy(&N255_owner,b,64);memcpy(N255_models,b+64,1088);memcpy(N255_targets,b+1152,128);memcpy(&N255_mark,b+1280,4);memcpy(N255_markTail,b+1284,28);memcpy(&D_800A2494,b+1312,4);N255_owner.value.target=(u8*)&N255_targets[0].value;N255_owner.value.model=(u8*)&N255_models[N255_wire.model].value;N255_state=(ProjectionState*)(N255_owner.value.model+N255_wire.offset+248);N255_call=0;N255_reset_retained();N255_setcsr(N255_wire.entryCSR);}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*fd;u32 i,route,tail[3];if(argc!=2)return 44;fd=fopen(argv[1],"rb");if(!fd)return 45;for(i=0;i<512;i++){if(fread(&N255_wire,sizeof(N255_wire),1,fd)!=1)return 46;for(route=0;route<2;route++){prepare();tail[0]=route?(u32)N255_caller():(u32)func_15108E10((u8*)&N255_owner.value);tail[1]=N255_csr();tail[2]=N255_call;N255_emit(tail,12);N255_public();}}fclose(fd);return 0;}
'''
def body():
    text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]
def main():
    where=p.O/'native-sdk32-v1';assert not where.exists();where.mkdir();root=Path(tempfile.mkdtemp(prefix='cbfd-n255-native-'));inputs,expected,rounding=wire();(where/'cases.bin').write_bytes(inputs);(where/'expected.bin.gz').write_bytes(gzip.compress(expected,mtime=0));BODY=body()
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    for name,text in(('contract.h',HEADER),('providers.c','#include "contract.h"\n'+PROVIDERS),('caller.c','#include "contract.h"\n'+CALLER),('harness.c','#include "contract.h"\n'+HARNESS)):(where/name).write_text(text)
    flags=['-m32','-msse2','-mfpmath=sse','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-fstrict-aliasing','-fno-builtin','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-I'+str(p.R/'conker/include'),'-I'+str(p.R/'conker/include/2.0L'),'-I'+str(where)]
    def run(name,extra,body=BODY,positive=True):
        src=where/(name+'-target.c');src.write_text('#include "contract.h"\n'+body);target=where/(name+'.elf');cmd=['gcc',*flags,*extra,str(src),*[str(where/(n+'.c'))for n in('providers','caller','harness','native_runtime')],'-o',str(target)]
        q=subprocess.run(cmd,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2500:]);exe=root/target.name;shutil.copyfile(target,exe);exe.chmod(0o700);q=subprocess.run([str(exe),str(where/'cases.bin')],capture_output=True,timeout=30);(where/(name+'-actual.bin.gz')).write_bytes(gzip.compress(q.stdout,mtime=0));(where/(name+'-run.log')).write_bytes(q.stderr)
        equal=q.returncode==0 and q.stdout==expected
        if positive:assert equal,(name,q.returncode,q.stderr[:1500],len(q.stdout),len(expected),next((j for j,(a,b)in enumerate(zip(q.stdout,expected))if a!=b),None))
        else:assert not equal,('Ineffective control',name)
        row=dict(profile=name,exit=q.returncode,full_transcript_equal=equal,bytes=len(q.stdout));print(json.dumps(row),flush=True);return row
    profiles=[run(name,extra)for name,extra in(('O0',['-O0']),('O2',['-O2']),('O3',['-O3']),('LTO',['-O2','-flto']))];controls=[]
    for name,old,new in(('matrix-height','matrix[3][1] =','matrix[3][2] ='),('scale','matrix[0][0] *= D_800A2494','matrix[0][0] *= D_800A2494 + 1.0f'),('fixed-point','-1108.0f','-1109.0f'),('ray-delta','projected.y - height','projected.y + height'),('hit-fallback','0.0f) == 0)','0.0f) != 0)'),('coordinate','= (s32)position.x;','= (s32)(position.x + 1.0f);'),('mode','state[0x20] != 0','state[0x20] == 0'),('return','return 1;','return 0;')):
        if name=='ray-delta' and 'projected.y - *height' in BODY:
            old,new='projected.y - *height','projected.y + *height'
        assert BODY.count(old)==1;run('wrong-'+name,['-O2'],BODY.replace(old,new),False);controls.append(name)
    row=dict(cases_per_route=512,executions=4096,profiles=profiles,separate_SDK32_target_providers_and_one_pointer_typed_caller=True,direct_and_volatile_routes=True,canonical_typed_owner_model_states_and_target_nodes=True,full_public_state_and_FP_status_at_every_call=True,all_64_matrix_and_12_retained_projected_bytes_observed_when_initialized=True,all_15_query_arguments_and_formal_float_values=True,retained_private_buffers_only_read_while_their_lifetime_is_active=True,no_output_or_expired_automatic_storage_reads=True,retained_projected_fallback_mutations=True,captured_state_and_live_target_pointer_mutations=True,strict_aliasing_trapping_UBSan_and_LTO_types=True,all_four_rounding_modes=True,distinct_matrix_status_pairs=rounding,finite_binary32_and_signed32_conversion_domain=True,three_low_halfword_coordinate_stores_and_return_one=True,effective_controls=controls,source_sha256=p.sha(p.O/'selected-source.c'),corpus_sha256=hashlib.sha256(inputs).hexdigest(),expected_transcript_sha256=hashlib.sha256(expected).hexdigest(),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
