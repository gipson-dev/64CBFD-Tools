"""Actual SDK32 emitter objects and literal per-call/public transcripts."""
from pathlib import Path
from dataclasses import replace
import gzip,hashlib,json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_sequential_trail_emitter_151072bc_match as p;from tools.tests import game_sequential_trail_emitter_151072bc_models as g
def pack(v):return struct.pack('<%dI'%len(v),*[g.U(x)for x in v])
def swap(b,o,n):b[o:o+n]=b[o:o+n][::-1]
def packet(blob):
    b=bytearray(blob)
    for off,n in((0,2),*[(j,4)for j in range(4,52,4)],(56,4),(60,4),(64,4),(68,2),(70,2)):swap(b,off,n)
    for j in g.PACKET_UNWRITTEN:b[j]=0
    return bytes(b)
def state(m,seen=False,copied=()):
    owner=bytearray(g.data(m,g.OWNER-16,144))
    for off,n in((30,2),*[(j,4)for j in range(56,92,4)],*[(j,2)for j in range(92,102,2)],(104,4),(108,4)):swap(owner,off,n)
    record=bytearray(g.data(m,g.RECORD-16,192));swap(record,112,4)
    if seen:record[32:112]=packet(record[32:112])
    result=bytes(owner)+bytes(record)
    for a in(g.EXTRA,g.ALT_EXTRA):
        b=bytearray(g.data(m,a-16,64))
        if a in copied:swap(b,16,4)
        result+=bytes(b)
    for a in(g.POINTS,g.ALT_POINTS):
        b=bytearray(g.data(m,a-16,128))
        for j in range(16,112,4):swap(b,j,4)
        result+=bytes(b)
    result+=pack((g.read(m,g.MARK),))+g.data(m,g.MARK+4,28);assert len(result)==752;return result
def mxcsr(csr):
    flags=sum(1<<a for a,b in((5,2),(4,3),(3,4),(2,5),(0,6))if csr&(1<<b))
    return 0x1f80|((0,3,2,1)[csr&3]<<13)|flags
def cases():
    for i,c in enumerate(list(g.corpus())[:512]):
        yield replace(c,floats=tuple(g.fp.bits(((i+j)%31)/30)for j in range(3)),directions=tuple(g.fp.bits(((i+j)%37-18)/7)for j in range(6)))
def wire():
    inputs=bytearray();expected=bytearray();types={g.FLOAT:1,g.INTEGER:2,g.DIRECTION:3,g.ALLOC:4,g.COPY:5};rounding=set()
    for c in cases():
        initial=g.fixture(c);final,calls,obs,events,csr=g.reference(initial,c)
        inputs+=pack((c.seed,c.mutation,c.rm,int(c.allocated),*c.floats,*c.integers,*c.directions,mxcsr(g.initial_csr(c))))+state(initial)
        transcript=bytearray();seen=False;copied=set()
        for(t,a),(m,payload,callcsr)in zip(calls,obs):
            a=list(a);private=bytes(80)
            if t==g.DIRECTION:a[3]=0;rounding.add((a[2],mxcsr(callcsr)))
            elif t==g.ALLOC:a[0]=0;private=packet(payload[0])
            elif t==g.COPY:a[1]=0;private=pack(struct.unpack('>I',payload[0]))+bytes(76)
            transcript+=pack((types[t],*a,*([0]*(15-len(a))),mxcsr(callcsr)))+private+state(m,seen,copied)
            if t==g.ALLOC:seen=True
            if t==g.COPY:copied.add(a[0])
        transcript+=pack((mxcsr(csr),len(calls)))+state(final,seen,copied);expected+=transcript*2
    assert len(inputs)==512*836 and len(rounding)>4;return bytes(inputs),bytes(expected),len(rounding)

HEADER=r'''
#ifndef N254_CONTRACT_H
#define N254_CONTRACT_H
#include <ultra64.h>
#include "structs.h"
#include "game/map_trail.h"
#include "native_runtime.h"
typedef struct {u8 header[16];MapTrailPacket packet;void*extra;f32 reciprocal;s16 timer;u16 reserved6A;void*children[2];u8 scratch[16];s32 segmentBytes;} MapTrailRecord133190;
typedef struct {f32 spreadBase,spreadRange,width,radiusBase,radiusRange;s16 angleRange,minimum,maximum,durationBase,durationRange;u8 reserved1E[2];s32 piecesBase,piecesRange;u8 red,green,blue,alphaBase,alphaRange,reserved2D[3];} TrailEmitterParameters151072BC;
typedef struct {s32 pointCount,index;MapTrailRecord133190*active;MapTrailPoint*points;TrailEmitterParameters151072BC parameters;} TrailEmitterState151072BC;
typedef struct {u8 leading[13],flags;s16 timer;u8 middle[24];TrailEmitterState151072BC state;} EmitterOwner;
typedef struct {u8 low[16];EmitterOwner value;u8 high[24];} OwnerArena;
typedef struct {u8 low[16];MapTrailRecord133190 value;u8 high[40];} RecordArena;
typedef struct {u8 low[16],value[32],high[16];} ExtraArena;
typedef struct {u8 low[16];MapTrailPoint value[8];u8 high[16];} PointArena;
typedef struct {u32 seed,mutation,rm,allocated,floats[3],integers[7],directions[6],entryCSR;u8 state[752];} Wire;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(TrailEmitterParameters151072BC)==48&&sizeof(TrailEmitterState151072BC)==64,"SDK32 typed state");
_Static_assert(__builtin_offsetof(EmitterOwner,state)==40&&__builtin_offsetof(EmitterOwner,timer)==14&&sizeof(EmitterOwner)==104,"owner scalar fields");
_Static_assert(sizeof(OwnerArena)==144&&sizeof(RecordArena)==192&&sizeof(ExtraArena)==64&&sizeof(PointArena)==128&&sizeof(Wire)==836,"complete wire and fences");
extern Wire N254_wire;extern OwnerArena N254_owner;extern RecordArena N254_record;extern ExtraArena N254_extra[2];extern PointArena N254_points[2];extern u32 N254_mark,N254_call,N254_packet,N254_copied[2];extern u8 N254_markTail[28];
void func_151072BC(u8*);f32 func_150ADA68(void);s32 func_150ADA20(void);void func_15143794(s16,s16,f32,vertex*);void *N254_copy(void*,const void*,u32);
void N254_caller(void);void N254_fail(void);void N254_emit(const void*,u32);u32 N254_csr(void);void N254_setcsr(u32);u32 N254_bits(f32);void N254_finish(void);void N254_public(void);
#endif
'''
PROVIDERS=r'''
Wire N254_wire;OwnerArena N254_owner;RecordArena N254_record;ExtraArena N254_extra[2];PointArena N254_points[2];u32 N254_mark,N254_call,N254_packet,N254_copied[2];u8 N254_markTail[28];
u32 N254_csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
void N254_setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
u32 N254_bits(f32 f){u32 v;memcpy(&v,&f,4);return v;}
static u32 mxcsr(u32 c){static const u32 mode[4]={0,3,2,1};return 0x1f80|(mode[c&3]<<13)|((c&4)?32:0)|((c&8)?16:0)|((c&16)?8:0)|((c&32)?4:0)|((c&64)?1:0);}
static int unknown(u32 j){return j==3||j==53||j==54||j==55||j==77||j==78||j==79;}
static void packetBytes(u8*out,const MapTrailPacket*packet){u32 j;memset(out,0,80);for(j=0;j<80;j++)if(!unknown(j))out[j]=((const u8*)packet)[j];}
static void snapshot(u8*out){u32 v,j;memcpy(out,&N254_owner,144);if(N254_owner.value.state.active&&N254_owner.value.state.active!=&N254_record.value)N254_fail();v=N254_owner.value.state.active?0x210000:0;memcpy(out+64,&v,4);if(N254_owner.value.state.points==N254_points[0].value)v=0x240000;else if(N254_owner.value.state.points==N254_points[1].value)v=0x250000;else N254_fail();memcpy(out+68,&v,4);memcpy(out+144,&N254_record,192);if(N254_record.value.extra==N254_extra[0].value)v=0x220000;else if(N254_record.value.extra==N254_extra[1].value)v=0x230000;else N254_fail();memcpy(out+256,&v,4);if(N254_packet)for(j=0;j<80;j++)if(unknown(j))out[176+j]=0;for(j=0;j<2;j++){memcpy(out+336+j*64,&N254_extra[j],64);if(N254_copied[j]){memcpy(&v,N254_extra[j].value,4);if(v!=(u32)&N254_owner.value)N254_fail();v=0x200000;memcpy(out+352+j*64,&v,4);}}memcpy(out+464,N254_points,256);memcpy(out+720,&N254_mark,4);memcpy(out+724,N254_markTail,28);}
void N254_public(void){u8 b[752];snapshot(b);N254_emit(b,752);}
static void observe(u32 type,const u32*a,u32 n,const u8*b){u32 row[17]={0},j;u8 zero[80]={0};row[0]=type;for(j=0;j<n;j++)row[j+1]=a[j];row[16]=N254_csr();N254_emit(row,68);N254_emit(b?b:zero,80);N254_public();N254_call++;N254_mark++;}
static void effect(void){u32 n=N254_call,j;TrailEmitterParameters151072BC*p=&N254_owner.value.state.parameters;if(N254_wire.mutation&1){N254_owner.value.leading[1]=(u8)(n*3+N254_wire.seed);N254_owner.value.leading[12]=(u8)(n*5+N254_wire.seed);p->red=(u8)(n*7+N254_wire.seed);p->green=(u8)(n*7+11+N254_wire.seed);p->blue=(u8)(n*7+22+N254_wire.seed);p->alphaBase=(u8)(n*7+33+N254_wire.seed);p->alphaRange=(u8)(n*7+44+N254_wire.seed);p->durationBase=(s16)(n-9);p->durationRange=(s16)(3+n%7);}if(N254_wire.mutation&2)N254_record.value.extra=N254_extra[1].value;if(N254_wire.mutation&8)N254_owner.value.state.index=n%4;if(N254_wire.mutation&16){f32 f[5];N254_owner.value.state.points=N254_points[n&1].value;for(j=0;j<5;j++)f[j]=(n+j+1)/4.0f;memcpy(p,f,20);}if(N254_wire.mutation&32)N254_owner.value.state.pointCount=n%3;}
void N254_finish(void){N254_setcsr(mxcsr(((N254_wire.rm+N254_call)&3)|((N254_call&31)<<2)));}
f32 func_150ADA68(void){u32 slot;f32 v;observe(1,0,0,0);effect();if(N254_call==1)slot=0;else if(N254_call==4)slot=1;else if(N254_call==8)slot=2;else{N254_fail();slot=0;}memcpy(&v,&N254_wire.floats[slot],4);N254_finish();return v;}
s32 func_150ADA20(void){u32 slot;observe(2,0,0,0);effect();switch(N254_call){case 2:slot=0;break;case 3:slot=1;break;case 6:slot=2;break;case 7:slot=3;break;case 10:slot=4;break;case 11:slot=5;break;case 12:slot=6;break;default:N254_fail();slot=0;}N254_finish();return(s32)N254_wire.integers[slot];}
void func_15143794(s16 heading,s16 pitch,f32 radius,vertex*out){u32 a[4]={(s32)heading,(s32)pitch,N254_bits(radius),0},slot;observe(3,a,4,0);effect();if(N254_call==5)slot=0;else if(N254_call==9)slot=3;else{N254_fail();slot=0;}memcpy(out,N254_wire.directions+slot,12);N254_finish();}
void *func_15105CE0(MapTrailPacket*packet,s32 bytes,u8 priority,s32 context){u32 a[4]={0,(u32)bytes,priority,(u32)context},j;u8 b[80];packetBytes(b,packet);observe(4,a,4,b);effect();for(j=0;j<80;j++)if(!unknown(j))((u8*)&N254_record.value.packet)[j]=((u8*)packet)[j];N254_packet=1;if(N254_wire.mutation&4)for(j=0;j<80;j++)((u8*)packet)[j]=(u8)(N254_call*13+j*7);N254_finish();return N254_wire.allocated?&N254_record.value:NULL;}
void *N254_copy(void*dst,const void*src,u32 n){u32 a[3]={dst==N254_extra[0].value?0x220000:0x230000,0,n},v,j;u8 b[80]={0};if(n!=4||(dst!=N254_extra[0].value&&dst!=N254_extra[1].value))N254_fail();memcpy(&v,src,4);if(v!=(u32)&N254_owner.value)N254_fail();v=0x200000;memcpy(b,&v,4);observe(5,a,3,b);effect();memcpy(dst,src,4);j=dst==N254_extra[1].value;N254_copied[j]=1;N254_finish();return dst;}
'''
CALLER=r'''
void N254_caller(void){void(*volatile fn)(u8*)=func_151072BC;fn((u8*)&N254_owner.value);}
'''
HARNESS=r'''
void N254_fail(void){fprintf(stderr,"seed=%u mutation=%u call=%u csr=%x\n",N254_wire.seed,N254_wire.mutation,N254_call,N254_csr());exit(42);}
void N254_emit(const void*p,u32 n){const u8*b=p;while(n){int r;__asm__ volatile("int $0x80":"=a"(r):"a"(4),"b"(1),"c"(b),"d"(n):"memory");if(r<=0)exit(47);b+=r;n-=r;}}
static void prepare(void){const u8*b=N254_wire.state;memcpy(&N254_owner,b,144);memcpy(&N254_record,b+144,192);memcpy(N254_extra,b+336,128);memcpy(N254_points,b+464,256);memcpy(&N254_mark,b+720,4);memcpy(N254_markTail,b+724,28);N254_owner.value.state.active=N254_owner.value.state.active?&N254_record.value:NULL;N254_owner.value.state.points=N254_points[0].value;N254_record.value.extra=N254_extra[0].value;N254_call=N254_packet=N254_copied[0]=N254_copied[1]=0;N254_setcsr(N254_wire.entryCSR);}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*fd;u32 i,route,tail[2];if(argc!=2)return 44;fd=fopen(argv[1],"rb");if(!fd)return 45;for(i=0;i<512;i++){if(fread(&N254_wire,sizeof(N254_wire),1,fd)!=1)return 46;for(route=0;route<2;route++){prepare();if(route)N254_caller();else func_151072BC((u8*)&N254_owner.value);tail[0]=N254_csr();tail[1]=N254_call;N254_emit(tail,8);N254_public();}}fclose(fd);return 0;}
'''
def body():
    s=(p.O/'selected-source.c').read_text();a,b=p.function_span(s,p.FN);return s[a:b]
def main():
    where=p.O/'native-sdk32-v3';assert not where.exists();where.mkdir();root=Path(tempfile.mkdtemp(prefix='cbfd-n254-native-'));inputs,expected,rounding=wire();(where/'cases.bin').write_bytes(inputs);(where/'expected.bin.gz').write_bytes(gzip.compress(expected,mtime=0));BODY=body()
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    for name,text in(('contract.h',HEADER),('providers.c','#include "contract.h"\n'+PROVIDERS),('caller.c','#include "contract.h"\n'+CALLER),('harness.c','#include "contract.h"\n'+HARNESS)):(where/name).write_text(text)
    flags=['-m32','-msse2','-mfpmath=sse','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-fstrict-aliasing','-fno-builtin','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-I'+str(p.R/'conker/include'),'-I'+str(p.R/'conker/include/2.0L'),'-I'+str(where)]
    def run(name,extra,body=BODY,positive=True):
        src=where/(name+'-target.c');src.write_text('#include "contract.h"\n#define memcpy N254_copy\n'+body);target=where/(name+'.elf');cmd=['gcc',*flags,*extra,str(src),*[str(where/(n+'.c'))for n in('providers','caller','harness','native_runtime')],'-o',str(target)]
        q=subprocess.run(cmd,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2500:]);exe=root/target.name;shutil.copyfile(target,exe);exe.chmod(0o700);q=subprocess.run([str(exe),str(where/'cases.bin')],capture_output=True,timeout=30);(where/(name+'-actual.bin.gz')).write_bytes(gzip.compress(q.stdout,mtime=0));(where/(name+'-run.log')).write_bytes(q.stderr)
        equal=q.returncode==0 and q.stdout==expected
        if positive:assert equal,(name,q.returncode,q.stderr[:1500],len(q.stdout),len(expected),next((j for j,(a,b)in enumerate(zip(q.stdout,expected))if a!=b),None))
        else:assert not equal,('Ineffective control',name)
        row=dict(profile=name,exit=q.returncode,full_transcript_equal=equal,bytes=len(q.stdout));print(json.dumps(row),flush=True);return row
    profiles=[run(name,extra)for name,extra in(('O0',['-O0']),('O2',['-O2']),('O3',['-O3']),('LTO',['-O2','-flto']))];controls=[]
    for name,old,new in(('active','state->active != NULL) return','state->active == NULL) return'),('exhaustion','state->index >= state->pointCount - 1','state->index > state->pointCount - 1'),('enabled','packet.enabled = 1','packet.enabled = 0'),('width','packet.width = parameters->width','packet.width = parameters->width + 1.0f'),('heading','first & 255','first & 127'),('state','packet.state = 1','packet.state = 2'),('extra-size','func_15105CE0(&packet, 4','func_15105CE0(&packet, 5'),('advance','state->index++','state->index += 2')):
        assert old in BODY;run('wrong-'+name,['-O2'],BODY.replace(old,new),False);controls.append(name)
    row=dict(cases_per_route=512,executions=4096,profiles=profiles,separate_actual_SDK32_target_providers_and_one_pointer_typed_caller=True,direct_and_volatile_routes=True,canonical_typed_owner_state_parameter_points_and_record_objects=True,full_public_state_and_FP_status_at_every_call=True,all_14_provider_calls_and_80_packet_4_extra_bytes=True,strict_aliasing_trapping_UBSan_and_LTO_type_checks=True,all_four_rounding_modes=True,distinct_direction_radius_status_pairs=rounding,packet_initialized_bytes=73,extra_initialized_bytes=4,native_seven_unwritten_packet_values_not_claimed=True,guest_all_packet_bytes_separately_checked=True,outputs_not_read_before_initialization=True,valid_index_count_and_finite_binary32_domain=True,effective_controls=controls,source_sha256=p.sha(p.O/'selected-source.c'),corpus_sha256=hashlib.sha256(inputs).hexdigest(),expected_transcript_sha256=hashlib.sha256(expected).hexdigest(),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
