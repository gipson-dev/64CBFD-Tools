"""SDK32 target/providers/typed caller, complete transcripts and explicit unwritten bytes."""
from pathlib import Path
from dataclasses import replace
import hashlib,json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_burst_factory_15107700_match as p;from tools.tests import game_burst_factory_15107700_models as g
def pack(v):return struct.pack('<%dI'%len(v),*[g.U(x) for x in v])
def swap(b,off,n):b[off:off+n]=b[off:off+n][::-1]
def packet(blob):
    b=bytearray(blob)
    for off,n in ((0,2),*[(j,4) for j in range(4,52,4)],(56,4),(60,4),(64,4),(68,2),(70,2)):swap(b,off,n)
    for j in g.PACKET_UNWRITTEN:b[j]=0
    return bytes(b)
def link(blob):
    b=bytearray(blob)
    for off,n in ((0,4),(6,2),(8,2)):swap(b,off,n)
    for j in g.LINK_UNWRITTEN:b[j]=0
    return bytes(b)
def state(m,packet_seen=False,copy_seen=()):
    a=bytearray(g.data(m,g.ACTOR-16,848));swap(a,484,4)
    r=bytearray(g.data(m,g.RECORD-16,192));swap(r,112,4)
    if packet_seen:r[32:112]=packet(r[32:112])
    result=bytes(a)+bytes(r)
    for base in(g.EXTRA,g.ALT_EXTRA):
        b=bytearray(g.data(m,base-16,64))
        if base in copy_seen:b[16:28]=link(b[16:28])
        result+=bytes(b)
    result+=g.data(m,g.COLOR-16,40)+pack((g.read(m,g.MARK),))+g.data(m,g.MARK+4,28)
    assert len(result)==1240;return result
def mxcsr(csr):
    flags=sum(1<<a for a,b in((5,2),(4,3),(3,4),(2,5),(0,6)) if csr&(1<<b))
    return 0x1f80|((0,3,2,1)[csr&3]<<13)|flags
def cases():
    base=list(g.corpus())
    for i in range(512):
        c=base[i%len(base)]
        yield replace(c,seed=i%256,rm=(i//7)%4,mutation=(i//3)%16,point=(0x3f800000,g.fp.bits((i%71-35)/4),g.fp.bits((i%43-21)/4)),origin=(0x33000000,g.fp.bits((i%17-8)/4),g.fp.bits((i%11-5)/4)))
def wire():
    inputs=bytearray();expected=bytearray();types={g.DIRECTION:1,g.TRACE:2,g.FRACTION:3,g.ALLOC:4,g.COPY:5};rounding=set()
    for c in cases():
        initial=g.fixture(c);final,calls,obs,events,csr,value=g.reference(initial,c);inputs+=pack((c.seed,c.mutation,c.rm,c.model,c.hit,int(c.allocated),c.alignment,*g.args(c),*c.point,*c.origin,*c.endpoint,*c.fractions,mxcsr(g.initial_csr(c))))+state(initial)
        transcript=bytearray();packet_seen=False;copy_seen=set()
        for (t,a),(m,payload,callcsr) in zip(calls,obs):
            a=list(a);private=bytes(80)
            if t==g.DIRECTION:a[3]=a[4]=0
            elif t==g.TRACE:a[7]=0;rounding.add((a[4],mxcsr(callcsr)))
            elif t==g.FRACTION:
                a=[0]*4;private=b''.join(struct.pack('<3I',*struct.unpack('>3I',v)) for v in payload[:2])+bytes(56)
            elif t==g.ALLOC:a[0]=0;private=packet(payload[0])
            else:a[1]=0;private=link(payload[0])+bytes(68)
            transcript+=pack((types[t],*a,*([0]*(15-len(a))),mxcsr(callcsr)))+private+state(m,packet_seen,copy_seen)
            if t==g.ALLOC:packet_seen=True
            if t==g.COPY:copy_seen.add(a[0])
        transcript+=pack((value,mxcsr(csr),len(calls)))+state(final,packet_seen,copy_seen)
        expected+=transcript*2
    assert len(inputs)==512*1380;assert len(rounding)>=4 and len({v for v,_ in rounding})>1
    return bytes(inputs),bytes(expected),len(rounding)
HEADER=r'''
#ifndef N252_CONTRACT_H
#define N252_CONTRACT_H
#include <ultra64.h>
#include "structs.h"
#include "game/map_trail.h"
#include "native_runtime.h"
typedef struct {u8 bytes[4];} TrailColor15107700;
typedef struct {struct127 *actor;u8 selector,reserved05;s16 heading,pitch,reserved0A;} TrailActorLink15107700;
typedef struct {u8 reserved00[8];MapTrailPoint hitPoint;u8 reserved14[0x45];u8 hit;u8 reserved5A[10];} TrailTrace15107700;
typedef struct {u8 header[16];MapTrailPacket packet;void*extra;f32 reciprocal;s16 timer;u16 reserved6A;void*children[2];u8 scratch[16];s32 segmentBytes;} MapTrailRecord133190;
typedef struct {u8 low[16];struct127 value;u8 high[20];} ActorArena;
typedef struct {u8 low[16];MapTrailRecord133190 value;u8 high[40];} RecordArena;
typedef struct {u8 low[16],value[32],high[16];} ExtraArena;
typedef struct {u8 low[16],value[8],high[16];} ColorArena;
typedef struct {u32 seed,mutation,rm,model,hit,allocated,alignment,args[12],point[3],origin[3],endpoint[3],fractions[6],entryCSR;u8 state[1240];} Wire;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(struct127)==812,"SDK32");
_Static_assert(sizeof(ActorArena)==848&&sizeof(RecordArena)==192&&sizeof(MapTrailRecord133190)==136&&__builtin_offsetof(MapTrailRecord133190,extra)==96,"actual record/actor fences");
_Static_assert(sizeof(MapTrailPacket)==80&&sizeof(TrailActorLink15107700)==12&&sizeof(TrailTrace15107700)==100&&sizeof(Wire)==1380,"retail packets and wire");
_Static_assert(_Alignof(TrailColor15107700)==1&&sizeof(TrailColor15107700)==4,"unaligned byte aggregate");
extern Wire N252_wire;extern ActorArena N252_actor;extern RecordArena N252_record;extern ExtraArena N252_extra[2];extern ColorArena N252_color;extern u8 N252_markTail[28];extern u32 N252_mark,N252_call,N252_packet,N252_copied[2];
void *func_15107700(struct127*,s16,s16,s16,s32,f32,f32,s16,s16,u8*,u8,s32);
void func_15107A20(struct127*,s16,s16,vertex*,struct17*);
void func_15081690(struct127*,f32,f32,f32,f32,f32,f32,TrailTrace15107700*,f32,s32,s32,s32,s32,s32,s32);
void func_15107AE0(const f32*,const f32*,f32*,f32*);
void *N252_copy(void*,const void*,u32);void *N252_caller(void);void N252_fail(void);u32 N252_csr(void);void N252_setcsr(u32);void N252_emit(const void*,u32);void N252_snapshot(u8*);void N252_public(void);u32 N252_bits(f32);void N252_finish(void);
#endif
'''
PROVIDERS=r'''
Wire N252_wire;ActorArena N252_actor;RecordArena N252_record;ExtraArena N252_extra[2];ColorArena N252_color;u8 N252_markTail[28];u32 N252_mark,N252_call,N252_packet,N252_copied[2];
u32 N252_csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
void N252_setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
u32 N252_bits(f32 v){u32 b;memcpy(&b,&v,4);return b;}
static u32 mxcsr(u32 c){static const u32 mode[4]={0,3,2,1};return 0x1f80|(mode[c&3]<<13)|((c&4)?32:0)|((c&8)?16:0)|((c&16)?8:0)|((c&32)?4:0)|((c&64)?1:0);}
static int unknownPacket(u32 j){return j==3||j==53||j==54||j==55||j==77||j==78||j==79;}
static int unknownLink(u32 j){return j==5||j==10||j==11;}
static void packetBytes(u8*out,const MapTrailPacket*in){u32 j;memset(out,0,80);for(j=0;j<80;j++)if(!unknownPacket(j))out[j]=((const u8*)in)[j];}
static void linkBytes(u8*out,const void*in){u32 j,a;memset(out,0,12);for(j=0;j<12;j++)if(!unknownLink(j))out[j]=((const u8*)in)[j];memcpy(&a,out,4);if(a!=(u32)&N252_actor.value)N252_fail();a=0x200000;memcpy(out,&a,4);}
void N252_snapshot(u8*out){u32 a,j;memcpy(out,&N252_actor,848);if(N252_actor.value.unk1D4&&N252_actor.value.unk1D4!=(void*)N252_color.value)N252_fail();a=N252_actor.value.unk1D4?1:0;memcpy(out+484,&a,4);memcpy(out+848,&N252_record,192);if(N252_record.value.extra==N252_extra[0].value)a=0x220000;else if(N252_record.value.extra==N252_extra[1].value)a=0x230000;else N252_fail();memcpy(out+848+112,&a,4);if(N252_packet)for(j=0;j<80;j++)if(unknownPacket(j))out[848+32+j]=0;for(j=0;j<2;j++){memcpy(out+1040+64*j,&N252_extra[j],64);if(N252_copied[j])linkBytes(out+1040+64*j+16,N252_extra[j].value);}memcpy(out+1168,&N252_color,40);memcpy(out+1208,&N252_mark,4);memcpy(out+1212,N252_markTail,28);}
void N252_public(void){u8 b[1240];N252_snapshot(b);N252_emit(b,1240);}
static void observe(u32 type,const u32*a,u32 n,const u8*packet){u32 row[17]={0},j;row[0]=type;for(j=0;j<n;j++)row[j+1]=a[j];row[16]=N252_csr();N252_emit(row,68);if(packet)N252_emit(packet,80);else{u8 zero[80]={0};N252_emit(zero,80);}N252_public();N252_call++;N252_mark++;}
static void effect(void){u32 n=N252_call,j;if(N252_wire.mutation&1){N252_actor.value.unique_id=(u8)(n*23+N252_wire.seed);for(j=0;j<8;j++)N252_color.value[j]=(u8)(n*17+j*7+N252_wire.seed);N252_actor.value.unk1D4=((n^N252_wire.model)&1)?(void*)N252_color.value:NULL;}if(N252_wire.mutation&2)N252_record.value.extra=N252_extra[1].value;}
void N252_finish(void){N252_setcsr(mxcsr(((N252_wire.rm+N252_call)&3)|((N252_call&31)<<2)));}
void func_15107A20(struct127*actor,s16 heading,s16 pitch,vertex*point,struct17*origin){u32 a[5]={0x200000,(s32)heading,(s32)pitch,0,0};if(actor!=&N252_actor.value)N252_fail();observe(1,a,5,0);effect();memcpy(point,N252_wire.point,12);memcpy(origin,N252_wire.origin,12);N252_finish();}
void func_15081690(struct127*actor,f32 x,f32 y,f32 z,f32 dx,f32 dy,f32 dz,TrailTrace15107700*trace,f32 radius,s32 p0,s32 p1,s32 p2,s32 p3,s32 p4,s32 p5){u32 a[15]={0x200000,N252_bits(x),N252_bits(y),N252_bits(z),N252_bits(dx),N252_bits(dy),N252_bits(dz),0,N252_bits(radius),(u32)p0,(u32)p1,(u32)p2,(u32)p3,(u32)p4,(u32)p5},j;if(actor!=&N252_actor.value)N252_fail();observe(2,a,15,0);effect();for(j=0;j<100;j++)((u8*)trace)[j]=(u8)(N252_call*11+j*3+N252_wire.seed);memcpy(&trace->hitPoint,N252_wire.endpoint,12);trace->hit=(u8)N252_wire.hit;N252_finish();}
void func_15107AE0(const f32*start,const f32*end,f32*first,f32*second){u32 a[4]={0};u8 b[80]={0};unsigned j,k;memcpy(b,start,12);memcpy(b+12,end,12);observe(3,a,4,b);effect();memcpy(first,N252_wire.fractions,12);memcpy(second,N252_wire.fractions+3,12);if(N252_wire.mutation&4){for(k=0;k<2;k++){f32 v[3];for(j=0;j<3;j++)v[j]=((s32)N252_call+(s32)k+(s32)j-7)/4.0f;memcpy((void*)(k?end:start),v,12);}}N252_finish();}
void *func_15105CE0(MapTrailPacket*packet,s32 bytes,u8 priority,s32 context){u32 a[4]={0,(u32)bytes,priority,(u32)context},j;u8 b[80];packetBytes(b,packet);observe(4,a,4,b);effect();for(j=0;j<80;j++)if(!unknownPacket(j))((u8*)&N252_record.value.packet)[j]=((u8*)packet)[j];N252_packet=1;if(N252_wire.mutation&8)for(j=0;j<80;j++)((u8*)packet)[j]=(u8)(N252_call*13+j*7);N252_finish();return N252_wire.allocated?&N252_record.value:NULL;}
void *N252_copy(void*dst,const void*src,u32 n){u32 a[3]={dst==N252_extra[0].value?0x220000:0x230000,0,n},j,index;u8 b[80]={0};if(n!=12||(dst!=N252_extra[0].value&&dst!=N252_extra[1].value))N252_fail();linkBytes(b,src);observe(5,a,3,b);effect();for(j=0;j<12;j++)if(!unknownLink(j))((u8*)dst)[j]=((const u8*)src)[j];index=dst==N252_extra[1].value;N252_copied[index]=1;N252_finish();return dst;}
'''
CALLER=r'''
void *N252_caller(void){f32 width,spread;void*(*volatile fn)(struct127*,s16,s16,s16,s32,f32,f32,s16,s16,u8*,u8,s32)=func_15107700;memcpy(&width,&N252_wire.args[5],4);memcpy(&spread,&N252_wire.args[6],4);return fn(&N252_actor.value,(s16)N252_wire.args[1],(s16)N252_wire.args[2],(s16)N252_wire.args[3],(s32)N252_wire.args[4],width,spread,(s16)N252_wire.args[7],(s16)N252_wire.args[8],N252_color.value+N252_wire.alignment,(u8)N252_wire.args[10],(s32)N252_wire.args[11]);}
'''
HARNESS=r'''
void N252_fail(void){fprintf(stderr,"seed=%u mutation=%u call=%u csr=%x\n",N252_wire.seed,N252_wire.mutation,N252_call,N252_csr());exit(42);}
void N252_emit(const void*p,u32 n){const u8*b=p;while(n){int r;__asm__ volatile("int $0x80":"=a"(r):"a"(4),"b"(1),"c"(b),"d"(n):"memory");if(r<=0)exit(47);b+=r;n-=r;}}
static void prepare(void){const u8*b=N252_wire.state;memcpy(&N252_actor,b,848);memcpy(&N252_record,b+848,192);memcpy(N252_extra,b+1040,128);memcpy(&N252_color,b+1168,40);memcpy(&N252_mark,b+1208,4);memcpy(N252_markTail,b+1212,28);N252_actor.value.unk1D4=N252_wire.model?(void*)N252_color.value:NULL;N252_record.value.extra=N252_extra[0].value;N252_call=N252_packet=N252_copied[0]=N252_copied[1]=0;N252_setcsr(N252_wire.entryCSR);}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*fd;u32 i,route,tail[3];void*value;f32 width,spread;if(argc!=2)return 44;fd=fopen(argv[1],"rb");if(!fd)return 45;for(i=0;i<512;i++){if(fread(&N252_wire,sizeof(N252_wire),1,fd)!=1)return 46;for(route=0;route<2;route++){prepare();memcpy(&width,&N252_wire.args[5],4);memcpy(&spread,&N252_wire.args[6],4);if(route)value=N252_caller();else value=func_15107700(&N252_actor.value,(s16)N252_wire.args[1],(s16)N252_wire.args[2],(s16)N252_wire.args[3],(s32)N252_wire.args[4],width,spread,(s16)N252_wire.args[7],(s16)N252_wire.args[8],N252_color.value+N252_wire.alignment,(u8)N252_wire.args[10],(s32)N252_wire.args[11]);if(value&&value!=&N252_record.value)N252_fail();tail[0]=value?0x210000:0;tail[1]=N252_csr();tail[2]=N252_call;N252_emit(tail,12);N252_public();}}fclose(fd);return 0;}
'''
def body():
    text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]
def main():
    where=p.O/'native-sdk32-v2';assert not where.exists();where.mkdir();root=Path(tempfile.mkdtemp(prefix='cbfd-n252-native-'));inputs,expected,rounding=wire();(where/'cases.bin').write_bytes(inputs);(where/'expected.bin').write_bytes(expected);BODY=body()
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    for name,text in(('contract.h',HEADER),('providers.c','#include "contract.h"\n'+PROVIDERS),('caller.c','#include "contract.h"\n'+CALLER),('harness.c','#include "contract.h"\n'+HARNESS)):(where/name).write_text(text)
    flags=['-m32','-msse2','-mfpmath=sse','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-fstrict-aliasing','-fno-builtin','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-I'+str(p.R/'conker/include'),'-I'+str(p.R/'conker/include/2.0L'),'-I'+str(where)]
    def run(name,extra,body=BODY,positive=True):
        src=where/(name+'-target.c');src.write_text('#include "contract.h"\n#define memcpy N252_copy\n'+body);target=where/(name+'.elf');cmd=['gcc',*flags,*extra,str(src),*[str(where/(n+'.c')) for n in('providers','caller','harness','native_runtime')],'-o',str(target)]
        q=subprocess.run(cmd,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2500:]);exe=root/target.name;shutil.copyfile(target,exe);exe.chmod(0o700);q=subprocess.run([str(exe),str(where/'cases.bin')],capture_output=True,timeout=30);(where/(name+'-actual.bin')).write_bytes(q.stdout);(where/(name+'-run.log')).write_bytes(q.stderr)
        equal=q.returncode==0 and q.stdout==expected
        if positive:assert equal,(name,q.returncode,q.stderr[:1500],len(q.stdout),len(expected),next((j for j,(a,b)in enumerate(zip(q.stdout,expected))if a!=b),None))
        else:assert not equal,('Ineffective control',name)
        row=dict(profile=name,exit=q.returncode,full_transcript_equal=equal,bytes=len(q.stdout));print(json.dumps(row),flush=True);return row
    profiles=[run(name,extra) for name,extra in(('O0',['-O0']),('O2',['-O2']),('O3',['-O3']),('LTO',['-O2','-flto']))];controls=[]
    for name,old,new in(('actor-model','actor->unk1D4 == NULL','actor->unk1D4 != NULL'),('duration','packet.duration = 300','packet.duration = 301'),('enabled','enabled = duration == -1 ? 0 : 1','enabled = duration == -1 ? 1 : 0'),('pieces','packet.pieces = kind','packet.pieces = kind ^ 1'),('state','packet.state = 2','packet.state = 3'),('extra-size','func_15105CE0(&packet, 12','func_15105CE0(&packet, 13')):
        assert BODY.count(old)==1;run('wrong-'+name,['-O2'],BODY.replace(old,new),False);controls.append(name)
    row=dict(cases_per_route=512,executions=4096,profiles=profiles,separate_actual_SDK32_target_providers_and_twelve_word_typed_caller=True,direct_and_volatile_routes=True,actual_u8_array_color_inputs_all_four_alignments=True,canonical_record_fields_and_shared_packet=True,all_15_word_trace_arguments_and_other_packets=True,full_public_state_and_native_FP_status_at_every_call=True,full_final_state_and_pointer_return=True,strict_aliasing_trapping_UBSan_and_LTO_type_checks=True,all_four_rounding_modes_and_inexact_subtractions=True,distinct_trace_rounding_payload_status_pairs=rounding,packet_initialized_bytes=73,link_initialized_bytes=9,native_unwritten_packet_and_link_values_not_claimed=True,guest_all_80_packet_and_12_link_bytes_separately_checked=True,outputs_not_read_before_initialization=True,finite_binary32_domain=True,effective_controls=controls,source_sha256=p.sha(p.O/'selected-source.c'),corpus_sha256=hashlib.sha256(inputs).hexdigest(),expected_transcript_sha256=hashlib.sha256(expected).hexdigest(),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
