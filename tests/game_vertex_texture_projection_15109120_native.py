"""Native SDK32 resource, vertices, retained buffers, typed caller and full transcripts."""
from pathlib import Path
import gzip,hashlib,json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_vertex_texture_projection_15109120_match as p;from tools.tests import game_vertex_texture_projection_15109120_models as g
def pack(values):
    values=tuple(values);return struct.pack('<%dI'%len(values),*[g.U(v)for v in values])
def swap(b,o,n):b[o:o+n]=b[o:o+n][::-1]
def state(m):
    b=bytearray(g.data(m,g.OWNER-16,544))
    for off in(96,100,*range(104,136,4)):swap(b,off,4)
    for base in(264,328):
        for j in range(5):swap(b,base+4*j,4)
    result=bytes(b)
    for bank in range(2):
        for view in range(4):
            b=bytearray(g.data(m,g.vertex(bank,view)-16,288))
            for i in range(16):
                for off in(0,2,4,6,8,10):swap(b,16+i*16+off,2)
            result+=bytes(b)
    b=bytearray(g.data(m,g.VECTORS-16,80))
    for j in range(12):swap(b,16+4*j,4)
    result+=bytes(b)+pack(g.read(m,a)for a in(g.SCALE,g.THRESHOLD,g.HORIZONTAL,g.VERTICAL))+g.data(m,g.BANK,4)+pack((g.read(m,g.MARK),))+g.data(m,g.MARK+4,28)
    assert len(result)==2980;return result
def mxcsr(csr):
    flags=sum(1<<a for a,b in((5,2),(4,3),(3,4),(2,5),(0,6))if csr&(1<<b));return 0x1f80|((0,3,2,1)[csr&3]<<13)|flags
def cases():return list(g.corpus())[:512]
def wire():
    inputs=bytearray();expected=bytearray();types={g.ROTATE:1,g.FIXED:2,g.VIEW:3,g.TRANSFORM:4};pairs=set()
    for c in cases():
        initial=g.fixture(c);final,calls,obs,events,csr,value=g.reference(initial,c)
        inputs+=pack((c.seed,c.mutation,c.rm,c.view,c.bank,c.offset,mxcsr(g.initial_csr(c)),*c.matrix,*c.direction,*c.projected))+state(initial)
        for route in range(2):
            for(t,a),(m,payload,callcsr)in zip(calls,obs):
                a=list(a);private=bytes(80)
                if t in(g.ROTATE,g.FIXED,g.TRANSFORM):a[0]=0
                if t==g.TRANSFORM:a[4]=a[5]=a[6]=0
                if payload:
                    private=pack(struct.unpack('>16I',payload[0]))+(pack(struct.unpack('>3I',payload[1]))if len(payload)>1 else bytes(12))+bytes(4);pairs.add((payload[0],mxcsr(callcsr)))
                expected+=pack((types[t],*a,*([0]*(7-len(a))),mxcsr(callcsr)))+private+state(m)
            expected+=pack((value,mxcsr(csr),len(calls)))+state(final)
    assert len(inputs)==512*3276;return bytes(inputs),bytes(expected),len(pairs)

HEADER=r'''
#ifndef N256_CONTRACT_H
#define N256_CONTRACT_H
#include <ultra64.h>
#include "native_runtime.h"
typedef struct {f32 x,z,phase0,phase1,height;u8 middle[12],mode,tail[3];} ProjectionState;
typedef struct {u8 prefix[80];s32 stateOffset;u32 displayList;Vtx*vertices[2][4];Mtx matrices[2];ProjectionState first;u8 gap[28];ProjectionState second;u8 tail[164];} Resource;
typedef struct {u8 low[16];Resource value;u8 high[16];} ResourceArena;
typedef struct {u8 low[16];Vtx value[16];u8 high[16];} VertexArena;
typedef struct {f32 x,y,z;} Vector;
typedef struct {u8 low[16];Vector value[4];u8 high[16];} VectorArena;
typedef struct {u32 seed,mutation,rm,view,bank,offset,entryCSR,matrix[16],direction[3],projected[48];u8 state[2980];} Wire;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(Vtx)==16&&sizeof(Mtx)==64,"SDK32 graphics");
_Static_assert(sizeof(Resource)==512&&__builtin_offsetof(Resource,stateOffset)==80&&__builtin_offsetof(Resource,vertices)==88&&__builtin_offsetof(Resource,matrices)==120,"resource fields");
_Static_assert(__builtin_offsetof(Resource,first)==248&&__builtin_offsetof(Resource,second)==312&&sizeof(ProjectionState)==36,"captured state homes");
_Static_assert(sizeof(ResourceArena)==544&&sizeof(VertexArena)==288&&sizeof(VectorArena)==80&&sizeof(Wire)==3276,"complete state and fences");
_Static_assert(__builtin_offsetof(Vtx,v.ob)==0&&__builtin_offsetof(Vtx,v.tc)==8,"vertex coordinates");
extern Wire N256_wire;extern ResourceArena N256_owner;extern VertexArena N256_vertices[2][4];extern VectorArena N256_vectors;extern ProjectionState*N256_state;extern u32 N256_mark,N256_call;extern u8 N256_markTail[28];extern f32 D_800A2498,D_800A249C,D_800A24A0,D_800A24A4;extern u8 D_800BE9C0,N256_bankTail[3];
s32 func_15109120(u8*,s16);void func_150A8050(f32[4][4],f32,f32,f32);void func_150A7960(f32[4][4],f32,f32,f32,f32*,f32*,f32*);f32*func_15144B34(s32);
s32 N256_caller(void);void N256_fail(void);void N256_emit(const void*,u32);u32 N256_csr(void);void N256_setcsr(u32);u32 N256_bits(f32);void N256_finish(void);void N256_public(void);void N256_reset_retained(void);
static inline f32 N256_sqrt(f32 x){__asm__ volatile("sqrtss %0,%0":"+x"(x));return x;}
static inline f32 N256_abs(f32 x){u32 v;memcpy(&v,&x,4);v&=0x7fffffff;memcpy(&x,&v,4);return x;}
#define sqrtf N256_sqrt
#define fabsf N256_abs
#endif
'''
PROVIDERS=r'''
Wire N256_wire;ResourceArena N256_owner;VertexArena N256_vertices[2][4];VectorArena N256_vectors;ProjectionState*N256_state;u32 N256_mark,N256_call;u8 N256_markTail[28];f32 D_800A2498,D_800A249C,D_800A24A0,D_800A24A4;u8 D_800BE9C0,N256_bankTail[3];
static f32(*matrixHeld)[4];static f32*projectedHeld[3];
void N256_reset_retained(void){matrixHeld=0;projectedHeld[0]=projectedHeld[1]=projectedHeld[2]=0;}
u32 N256_csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
void N256_setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
u32 N256_bits(f32 f){u32 v;memcpy(&v,&f,4);return v;}
static u32 mxcsr(u32 c){static const u32 mode[4]={0,3,2,1};return 0x1f80|(mode[c&3]<<13)|((c&4)?32:0)|((c&8)?16:0)|((c&16)?8:0)|((c&32)?4:0)|((c&64)?1:0);}
static u32 canonical(Vtx*p){u32 b,v;for(b=0;b<2;b++)for(v=0;v<4;v++)if(p==N256_vertices[b][v].value)return 0x210000+b*0x2000+v*0x400;N256_fail();return 0;}
static void snapshot(u8*out){u32 b,v,n;memcpy(out,&N256_owner,544);for(b=0;b<2;b++)for(v=0;v<4;v++){n=canonical(N256_owner.value.vertices[b][v]);memcpy(out+104+b*16+v*4,&n,4);}memcpy(out+544,N256_vertices,2304);memcpy(out+2848,&N256_vectors,80);memcpy(out+2928,&D_800A2498,4);memcpy(out+2932,&D_800A249C,4);memcpy(out+2936,&D_800A24A0,4);memcpy(out+2940,&D_800A24A4,4);out[2944]=D_800BE9C0;memcpy(out+2945,N256_bankTail,3);memcpy(out+2948,&N256_mark,4);memcpy(out+2952,N256_markTail,28);}
void N256_public(void){u8 b[2980];snapshot(b);N256_emit(b,2980);}
static void observe(u32 type,const u32*a,u32 n){u32 row[9]={0},j;u8 b[80]={0};row[0]=type;for(j=0;j<n;j++)row[j+1]=a[j];row[8]=N256_csr();if(N256_call>=1){if(!matrixHeld)N256_fail();memcpy(b,matrixHeld,64);}if(N256_call>=4){for(j=0;j<3;j++){if(!projectedHeld[j])N256_fail();memcpy(b+64+4*j,projectedHeld[j],4);}}N256_emit(row,36);N256_emit(b,80);N256_public();N256_call++;N256_mark++;}
static u32 view(void){return(u32)(s16)N256_wire.view;}
static void effect(u32 type){u32 n=N256_call,b,v,j,bits;Vtx*selected=type==4?N256_owner.value.vertices[D_800BE9C0][view()]+n-4:0;if(N256_wire.mutation&1)D_800BE9C0=(N256_wire.bank+n)&1;if(N256_wire.mutation&2)for(b=0;b<2;b++)for(v=0;v<4;v++)N256_owner.value.vertices[b][v]=N256_vertices[b^(n&1)][v].value;if(N256_wire.mutation&4)N256_owner.value.stateOffset=(n&1)?64:0;if(N256_wire.mutation&8)N256_state->height=(N256_wire.seed%11+n)/4.0f;if(N256_wire.mutation&16){D_800A2498=(n+N256_wire.seed%17+1)/16.0f;D_800A249C=(n&1)?0.0001f:0.125f;D_800A24A0=(n%7+1)/16.0f;D_800A24A4=(n%5+1)/16.0f;}if(N256_wire.mutation&64)for(j=0;j<3;j++){f32*item=&N256_vectors.value[view()].x+j;memcpy(&bits,item,4);bits^=0x80000000u;memcpy(item,&bits,4);}if(selected&&(N256_wire.mutation&256))selected->v.ob[0]=(s16)((u16)selected->v.ob[0]^1u);}
static void retained(void){u32 j,v;if((N256_wire.mutation&32)&&N256_call!=1)for(j=0;j<16;j++){v=N256_wire.matrix[j]^((N256_call&1)?0x80000000u:0);memcpy((u8*)matrixHeld+4*j,&v,4);}}
void N256_finish(void){N256_setcsr(mxcsr(((N256_wire.rm+N256_call)&3)|((N256_call&15)<<2)));}
void func_150A8050(f32 matrix[4][4],f32 x,f32 y,f32 z){u32 a[4]={0,N256_bits(x),N256_bits(y),N256_bits(z)};observe(1,a,4);effect(1);matrixHeld=matrix;memcpy(matrix,N256_wire.matrix,64);N256_finish();}
void guMtxF2L(f32 matrix[4][4],Mtx*out){u32 a[2]={0,0x200000+(u32)((u8*)out-(u8*)&N256_owner.value)},j;if(matrix!=matrixHeld||(out!=&N256_owner.value.matrices[0]&&out!=&N256_owner.value.matrices[1]))N256_fail();observe(2,a,2);effect(2);for(j=0;j<64;j++)((u8*)out)[j]=(u8)(N256_wire.seed+j*7+N256_call*11);retained();N256_finish();}
f32*func_15144B34(s32 index){u32 a[1]={(u32)index};if(index!=(s16)N256_wire.view)N256_fail();observe(3,a,1);effect(3);retained();N256_finish();return &N256_vectors.value[view()].x;}
void func_150A7960(f32 matrix[4][4],f32 x,f32 y,f32 z,f32*outX,f32*outY,f32*outZ){u32 a[7]={0,N256_bits(x),N256_bits(y),N256_bits(z),0,0,0},j,v;if(matrix!=matrixHeld)N256_fail();observe(4,a,7);effect(4);if((N256_wire.mutation&128)&&N256_call>=5)for(j=0;j<3;j++){memcpy(&v,projectedHeld[j],4);v^=0x80000000u;memcpy(projectedHeld[j],&v,4);}projectedHeld[0]=outX;projectedHeld[1]=outY;projectedHeld[2]=outZ;for(j=0;j<3;j++)memcpy(projectedHeld[j],N256_wire.projected+3*(N256_call-4)+j,4);retained();N256_finish();}
'''
CALLER=r'''
s32 N256_caller(void){s32(*volatile fn)(u8*,s16)=func_15109120;return fn((u8*)&N256_owner.value,(s16)N256_wire.view);}
'''
HARNESS=r'''
void N256_fail(void){fprintf(stderr,"seed=%u mutation=%u call=%u csr=%x\n",N256_wire.seed,N256_wire.mutation,N256_call,N256_csr());exit(42);}
void N256_emit(const void*p,u32 n){const u8*b=p;while(n){int r;__asm__ volatile("int $0x80":"=a"(r):"a"(4),"b"(1),"c"(b),"d"(n):"memory");if(r<=0)exit(47);b+=r;n-=r;}}
static void prepare(void){const u8*b=N256_wire.state;u32 bank,v;memcpy(&N256_owner,b,544);memcpy(N256_vertices,b+544,2304);memcpy(&N256_vectors,b+2848,80);memcpy(&D_800A2498,b+2928,4);memcpy(&D_800A249C,b+2932,4);memcpy(&D_800A24A0,b+2936,4);memcpy(&D_800A24A4,b+2940,4);D_800BE9C0=b[2944];memcpy(N256_bankTail,b+2945,3);memcpy(&N256_mark,b+2948,4);memcpy(N256_markTail,b+2952,28);for(bank=0;bank<2;bank++)for(v=0;v<4;v++)N256_owner.value.vertices[bank][v]=N256_vertices[bank][v].value;N256_state=(ProjectionState*)((u8*)&N256_owner.value+N256_wire.offset+248);N256_call=0;N256_reset_retained();N256_setcsr(N256_wire.entryCSR);}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*fd;u32 i,route,tail[3];if(argc!=2)return 44;fd=fopen(argv[1],"rb");if(!fd)return 45;for(i=0;i<512;i++){if(fread(&N256_wire,sizeof(N256_wire),1,fd)!=1)return 46;for(route=0;route<2;route++){prepare();tail[0]=route?(u32)N256_caller():(u32)func_15109120((u8*)&N256_owner.value,(s16)N256_wire.view);tail[1]=N256_csr();tail[2]=N256_call;N256_emit(tail,12);N256_public();}}fclose(fd);return 0;}
'''
def body():
    text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]
def main():
    where=p.O/'native-sdk32-v2';assert not where.exists();where.mkdir();root=Path(tempfile.mkdtemp(prefix='cbfd-n256-native-'));inputs,expected,pairs=wire();(where/'cases.bin').write_bytes(inputs);(where/'expected.bin.gz').write_bytes(gzip.compress(expected,mtime=0));BODY=body()
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    for name,text in(('contract.h',HEADER),('providers.c','#include "contract.h"\n'+PROVIDERS),('caller.c','#include "contract.h"\n'+CALLER),('harness.c','#include "contract.h"\n'+HARNESS)):(where/name).write_text(text)
    flags=['-m32','-msse2','-mfpmath=sse','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-fstrict-aliasing','-fno-builtin','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-I'+str(p.R/'conker/include'),'-I'+str(p.R/'conker/include/2.0L'),'-I'+str(where)]
    def run(name,extra,body=BODY,positive=True):
        src=where/(name+'-target.c');src.write_text('#include "contract.h"\n'+body);target=where/(name+'.elf');cmd=['gcc',*flags,*extra,str(src),*[str(where/(n+'.c'))for n in('providers','caller','harness','native_runtime')],'-o',str(target)]
        q=subprocess.run(cmd,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2500:]);exe=root/target.name;shutil.copyfile(target,exe);exe.chmod(0o700);q=subprocess.run([str(exe),str(where/'cases.bin')],capture_output=True,timeout=45);(where/(name+'-actual.bin.gz')).write_bytes(gzip.compress(q.stdout,mtime=0));(where/(name+'-run.log')).write_bytes(q.stderr)
        equal=q.returncode==0 and q.stdout==expected
        if positive:assert equal,(name,q.returncode,q.stderr[:1500],len(q.stdout),len(expected),next((j for j,(a,b)in enumerate(zip(q.stdout,expected))if a!=b),None))
        else:assert not equal,('Ineffective control',name)
        row=dict(profile=name,exit=q.returncode,full_transcript_equal=equal,bytes=len(q.stdout));print(json.dumps(row),flush=True);return row
    profiles=[run(name,extra)for name,extra in(('O0',['-O0']),('O2',['-O2']),('O3',['-O3']),('LTO',['-O2','-flto']))];controls=[]
    for name,old,new in(('matrix-height','matrix[3][1] =','matrix[3][2] ='),('scale','matrix[0][0] *= D_800A2498','matrix[0][0] *= D_800A2498 + 1.0f'),('axis-test','fabsf(direction[1])','fabsf(direction[2])'),('axis-sign','-direction[0] * inverse','direction[0] * inverse'),('cached-scale','projected[1] * verticalScale','projected[1] * D_800A24A4'),('loop','index < 16','index < 15'),('coordinate','vertex->v.tc[0] =','vertex->v.tc[1] ='),('return','return 1;','return 0;')):
        assert BODY.count(old)==1,(name,old);run('wrong-'+name,['-O2'],BODY.replace(old,new),False);controls.append(name)
    row=dict(cases_per_route=512,executions=4096,profiles=profiles,separate_SDK32_target_providers_and_two_argument_typed_caller=True,direct_and_volatile_routes=True,canonical_typed_resource_states_vertex_arrays_and_vector_objects=True,all_16_vertices_and_signed16_inputs_and_low_halfword_wraps=True,all_public_state_and_FP_flags_at_every_call=True,all_initialized_retained_matrix_and_projected_bytes_observed=True,no_output_or_expired_automatic_storage_reads=True,live_bank_pointer_state_constants_and_vertex_mutations=True,captured_state_axes_loop_scales_and_current_vertex=True,strict_aliasing_trapping_UBSan_and_LTO_types=True,all_four_rounding_modes=True,distinct_matrix_status_pairs=pairs,finite_binary32_and_signed32_conversion_domain=True,helpers_are_bounded_providers_not_full_original_math_execution=True,effective_controls=controls,source_sha256=p.sha(p.O/'selected-source.c'),corpus_sha256=hashlib.sha256(inputs).hexdigest(),expected_transcript_sha256=hashlib.sha256(expected).hexdigest(),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
