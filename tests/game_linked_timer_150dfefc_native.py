"""Separate SDK32 timer target, typed providers and one-word caller.

Native qualification deliberately observes only the five initialized Header
bytes. The unwritten sixth byte is covered by literal guest/proof gates.
"""
from pathlib import Path
import hashlib,json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_linked_timer_150dfefc_match as p;from tools.tests import game_linked_timer_150dfefc_models as g
def body():return p.BODY
def pack(values):return struct.pack('<%dI'%len(values),*[g.U(x) for x in values])
def owner(m):
    b=bytearray(g.data(m,g.OWNER-16,96))
    for off,n in ((30,2),(56,4),(62,2),(64,2),(66,2)):b[off:off+n]=b[off:off+n][::-1]
    return bytes(b)
def actors(m):
    result=b''
    for a in g.ACTORS:
        b=bytearray(g.data(m,a-16,96))
        for off in (16,36,40,44):b[off:off+4]=b[off:off+4][::-1]
        result+=b
    return result
def out(m,header):
    b=bytearray(g.data(m,g.OUTPUT,96))
    if header:b[5]=0
    return bytes(b)
def digest(m,header):
    h=2166136261
    for v in owner(m)+actors(m)+out(m,header)+pack((g.read(m,g.DELTA),g.read(m,g.MARK))):h=g.U((h^v)*16777619)
    return h
def mxcsr(csr):
    flags=sum(1<<a for a,b in ((5,2),(4,3),(3,4),(2,5),(0,6)) if csr&(1<<b))
    return 0x1f80|((0,3,2,1)[csr&3]<<13)|flags
def cases():
    times=(-32768,-1,0,1,32767);deltas=(0,1,2,255,256,65535,65536,0xffffffff,0x7fffffff,0x80000000)
    samples=(0x3dcccccd,0x3eaaaaab,0x3f7fffff,0xbeaaaaab)
    for i in range(512):
        yield g.Case(timers=tuple(times[(i//(j+1))%5] for j in range(3)),delta=deltas[i%10],active=(0 if i%31==0 else 1),selector_match=i%29!=0,actor_index=(i//5)%2,rng=tuple(g.U(v+i) for v in g.Case().rng),samples=samples,coords=tuple(g.fp.bits(((i*(j+3))%120001-60000)/4) for j in range(3)),seed=i%256,mutation=(i//3)%16,rm=(i//7)%4)
def wire():
    result=bytearray();types={g.RNG:1,g.FRNG:2,g.HEADER:3,g.BURST:4,g.LAST:5}
    for c in cases():
        initial=g.fixture(c);final,calls,obs,events,csr=g.reference(initial,c);has=False
        result+=pack((c.seed,c.mutation,c.rm,c.delta,c.actor_index,*c.rng,*c.samples,len(calls),mxcsr(g.initial_csr(c))))
        result+=owner(initial)+actors(initial)+out(initial,False)
        result+=owner(final)+actors(final)+out(final,any(t==g.HEADER for t,_ in calls))
        result+=pack((g.read(final,g.DELTA),g.read(final,g.MARK),mxcsr(csr)))
        for i in range(40):
            if i>=len(calls):result+=bytes(84);continue
            t,args=calls[i];m,packets,callcsr=obs[i];args=list(args);packet=bytes(24)
            if t==g.HEADER:
                args[0]=args[1]=0;packet=packets[0][:5]+bytes(3)+packets[1]+bytes(4)
            elif t==g.BURST:args[9]=0;packet=packets[0]+bytes(20)
            result+=pack((types[t],*args,*([0]*(12-len(args))),mxcsr(callcsr),digest(m,has)))+packet
            has|=t==g.HEADER
    assert len(result)==512*4232,len(result);return bytes(result)
HEADER=r'''
#ifndef N251_CONTRACT_H
#define N251_CONTRACT_H
#include <ultra64.h>
#include "structs.h"
#include "native_runtime.h"
typedef struct {struct127 *actor;u8 selector,reserved05;s16 firstDelay,burstDelay,lastDelay;} LinkedEffectState150DFEFC;
typedef struct {struct260 header;u8 reserved24[4];LinkedEffectState150DFEFC state;} LinkedEffect150DFEFC;
typedef struct {u8 low[16];LinkedEffect150DFEFC value;u8 high[28];} OwnerArena;
typedef struct {u8 low[16];struct127 value;u8 high[16];} ActorArena;
typedef struct {u32 values[15];u8 packet[24];} Call;
typedef struct {u32 seed,mutation,rm,delta,actorIndex,rng[12],samples[4],callCount,entryCSR;u8 ownerIn[96],actorIn[192],outputIn[96],ownerOut[96],actorOut[192],outputOut[96];u32 deltaOut,markOut,csrOut;Call calls[40];} Wire;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4,"SDK32");
_Static_assert(sizeof(LinkedEffect150DFEFC)==52&&sizeof(OwnerArena)==96&&sizeof(Header)==6&&sizeof(Header2)==12,"retail records");
_Static_assert(__builtin_offsetof(LinkedEffect150DFEFC,state)==40&&__builtin_offsetof(LinkedEffectState150DFEFC,firstDelay)==6,"retail tail");
_Static_assert(__builtin_offsetof(struct127,interaction_state)==0&&__builtin_offsetof(struct127,x_position)==20&&__builtin_offsetof(struct127,unique_id)==59,"actual actor fields");
_Static_assert(sizeof(Wire)==4232&&sizeof(Call)==84,"wire4232");
extern Wire N251_wire;extern OwnerArena N251_owner;extern ActorArena N251_actors[2];extern u8 N251_output[96];extern u32 N251_call,N251_mark,N251_ri,N251_fi,N251_header;extern s32 D_800BE9E4;
void func_150DFEFC(struct260 *);void N251_caller(struct260 *);void N251_fail(void);u32 N251_csr(void);void N251_setcsr(u32);u32 N251_digest(void);void N251_ownerbytes(u8 *);void N251_outputbytes(u8 *);
#endif
'''
PROVIDERS=r'''
Wire N251_wire;OwnerArena N251_owner;ActorArena N251_actors[2];u8 N251_output[96];u32 N251_call,N251_mark,N251_ri,N251_fi,N251_header;s32 D_800BE9E4;
u32 N251_csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
void N251_setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
static u32 mxcsr(u32 csr){static const u32 modes[4]={0,3,2,1};return 0x1f80|(modes[csr&3]<<13)|((csr&4)?32:0)|((csr&8)?16:0)|((csr&16)?8:0)|((csr&32)?4:0)|((csr&64)?1:0);}
static void be(u8 *b,u32 v){b[0]=v>>24;b[1]=v>>16;b[2]=v>>8;b[3]=v;}
static u32 hash(u32 h,const void *p,u32 n){const u8*b=p;while(n--)h=(h^*b++)*16777619U;return h;}
void N251_ownerbytes(u8*b){u32 a=N251_owner.value.state.actor==&N251_actors[0].value?0x50000:0x51000;memcpy(b,&N251_owner,96);memcpy(b+56,&a,4);}
void N251_outputbytes(u8*b){memcpy(b,N251_output,96);if(N251_header)b[5]=0;}
u32 N251_digest(void){u8 b[96];u32 h=2166136261U,tail[2];unsigned i;N251_ownerbytes(b);h=hash(h,b,96);for(i=0;i<2;i++)h=hash(h,((u8*)&N251_actors[i].value)-16,96);N251_outputbytes(b);h=hash(h,b,96);tail[0]=(u32)D_800BE9E4;tail[1]=N251_mark;return hash(h,tail,8);}
static void observe(u32 t,const u32 *args,unsigned n,const u8 *packet){Call*r;unsigned j;u32 csr=N251_csr();if(N251_call>=N251_wire.callCount)N251_fail();r=&N251_wire.calls[N251_call];if(r->values[0]!=t||r->values[13]!=csr||r->values[14]!=N251_digest())N251_fail();for(j=0;j<n;j++)if(r->values[j+1]!=args[j])N251_fail();for(;j<12;j++)if(r->values[j+1])N251_fail();if(packet&&memcmp(packet,r->packet,24))N251_fail();N251_call++;N251_mark++;}
static void effect(void){unsigned i,j;u32 n=N251_call;if(N251_wire.mutation&1){N251_owner.value.header.pad0[1]=(u8)(n*17+N251_wire.seed);N251_owner.value.header.pad0[12]=(u8)(n*23+N251_wire.seed);for(i=0;i<2;i++){f32 v[3];for(j=0;j<3;j++)v[j]=((s32)n+(s32)j-7)/4.0f;N251_actors[i].value.x_position=v[0];N251_actors[i].value.y_position=v[1];N251_actors[i].value.z_position=v[2];}}if(N251_wire.mutation&2){N251_owner.value.state.actor=&N251_actors[1-N251_wire.actorIndex].value;N251_owner.value.state.selector=(u8)(n*29);}if(N251_wire.mutation&4)D_800BE9E4=(s32)(N251_wire.delta+n*7U);}
static void finish(void){N251_setcsr(mxcsr(((N251_wire.rm+N251_call)&3)|((N251_call&31)<<2)));}
s32 func_150ADA20(void){u32 v=N251_wire.rng[N251_ri++%12];observe(1,0,0,0);effect();finish();return (s32)v;}
f32 func_150ADA68(void){f32 v;memcpy(&v,&N251_wire.samples[N251_fi++%4],4);observe(2,0,0,0);effect();finish();return v;}
struct225 *func_151602C0(Header*h,Header2*p,s32 a,s32 b,s32 c,s32 d,u8 e,u8 f,s32 k,u8 priority,s32 context){u32 args[11]={0,0,(u32)a,(u32)b,(u32)c,(u32)d,e,f,(u32)k,priority,(u32)context};u8 packet[24]={0};unsigned j;packet[0]=(u8)h->unk0;packet[1]=(u8)h->unk1;packet[2]=(u16)h->unk2>>8;packet[3]=(u8)h->unk2;packet[4]=h->unk4;be(packet+8,(u32)p->unk0);be(packet+12,(u32)p->unk4);be(packet+16,(u32)p->unk8);observe(3,args,11,packet);effect();memcpy(N251_output,packet,5);memcpy(N251_output+8,packet+8,12);for(j=0;j<9;j++)be(N251_output+20+4*j,args[j+2]);N251_header=1;if(N251_wire.mutation&8){for(j=0;j<6;j++)((u8*)h)[j]=(u8)(N251_call*13+j*7);for(j=0;j<12;j++)((u8*)p)[j]=(u8)(N251_call*13+j*7);}finish();return (struct225*)((N251_wire.seed&1)?0:N251_output);}
void *func_15107700(struct127*actor,s16 a,s16 b,s16 c,s32 d,f32 e,f32 f,s16 j,s16 k,u8*color,u8 priority,s32 context){u32 eb,fb,args[12];u8 packet[24]={0};unsigned i;memcpy(&eb,&e,4);memcpy(&fb,&f,4);args[0]=actor==&N251_actors[0].value?0x50000:0x51000;args[1]=(s32)a;args[2]=(s32)b;args[3]=(s32)c;args[4]=(u32)d;args[5]=eb;args[6]=fb;args[7]=(s32)j;args[8]=(s32)k;args[9]=0;args[10]=priority;args[11]=(u32)context;memcpy(packet,color,4);observe(4,args,12,packet);effect();memcpy(N251_output+60,color,4);be(N251_output+64,eb);be(N251_output+68,fb);be(N251_output+72,priority);be(N251_output+76,(u32)context);if(N251_wire.mutation&8)for(i=0;i<4;i++)color[i]=(u8)(N251_call*11+i*3);finish();return (N251_wire.seed&1)?0:N251_output;}
void func_15107B78(struct127*actor,s16 a,s16 b,u8 priority,s32 context){u32 args[5]={actor==&N251_actors[0].value?0x50000:0x51000,(s32)a,(s32)b,priority,(u32)context};unsigned j;observe(5,args,5,0);effect();for(j=0;j<4;j++)be(N251_output+80+4*j,args[j+1]);finish();}
'''
CALLER='void N251_caller(struct260 *owner){void(*volatile route)(struct260*)=func_150DFEFC;route(owner);}\n'
HARNESS=r'''
void N251_fail(void){fprintf(stderr,"seed=%u mutation=%u call=%u csr=%x expectedCSR=%x\n",N251_wire.seed,N251_wire.mutation,N251_call,N251_csr(),N251_wire.calls[N251_call<40?N251_call:39].values[13]);exit(42);}
static void prepare(void){unsigned i;memcpy(&N251_owner,N251_wire.ownerIn,96);memset(N251_actors,0xa5,sizeof(N251_actors));for(i=0;i<2;i++)memcpy(((u8*)&N251_actors[i].value)-16,N251_wire.actorIn+96*i,96);N251_owner.value.state.actor=&N251_actors[N251_wire.actorIndex].value;memcpy(N251_output,N251_wire.outputIn,96);D_800BE9E4=(s32)N251_wire.delta;N251_call=N251_mark=N251_ri=N251_fi=N251_header=0;N251_setcsr(N251_wire.entryCSR);}
static void verify(void){u8 b[96];unsigned i,j;N251_ownerbytes(b);if(memcmp(b,N251_wire.ownerOut,96))N251_fail();for(i=0;i<2;i++){if(memcmp(((u8*)&N251_actors[i].value)-16,N251_wire.actorOut+96*i,96))N251_fail();for(j=80;j<sizeof(struct127)+16;j++)if((((u8*)&N251_actors[i].value)[j])!=0xa5)N251_fail();}N251_outputbytes(b);if(memcmp(b,N251_wire.outputOut,96)||(u32)D_800BE9E4!=N251_wire.deltaOut||N251_mark!=N251_wire.markOut||N251_call!=N251_wire.callCount||N251_csr()!=N251_wire.csrOut)N251_fail();}
__attribute__((used,externally_visible)) int main(int argc,char**argv){unsigned i,route;FILE*fd;if(argc!=2)return 44;fd=fopen(argv[1],"rb");if(!fd)return 45;for(i=0;i<512;i++){if(fread(&N251_wire,sizeof(N251_wire),1,fd)!=1)return 46;for(route=0;route<2;route++){prepare();if(route)N251_caller(&N251_owner.value.header);else func_150DFEFC(&N251_owner.value.header);verify();}}fclose(fd);return 0;}
'''
def main():
    where=p.O/'native-sdk32';assert not where.exists();where.mkdir();root=Path(tempfile.mkdtemp(prefix='cbfd-n251-native-'));binary=wire();(where/'cases.bin').write_bytes(binary);BODY=body()
    for suffix in ('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    for name,text in (('contract.h',HEADER),('providers.c','#include "contract.h"\n'+PROVIDERS),('caller.c','#include "contract.h"\n'+CALLER),('harness.c','#include "contract.h"\n'+HARNESS)):(where/name).write_text(text)
    flags=['-m32','-msse2','-mfpmath=sse','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-fstrict-aliasing','-fno-builtin','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-I'+str(p.R/'conker/include'),'-I'+str(p.R/'conker/include/2.0L'),'-I'+str(where)]
    # Keep the exact selected declaration and body in its own translation unit.
    prefix='#include <ultra64.h>\n#include "structs.h"\nextern s32 D_800BE9E4;\n'
    def run(name,extra,body=BODY,expected=0):
        src=where/(name+'-target.c');src.write_text(prefix+body);target=where/(name+'.elf');cmd=['gcc',*flags,*extra,str(src),*[str(where/(n+'.c')) for n in ('providers','caller','harness','native_runtime')],'-o',str(target)]
        q=subprocess.run(cmd,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2500:]);exe=root/target.name;shutil.copyfile(target,exe);exe.chmod(0o700)
        q=subprocess.run([str(exe),str(where/'cases.bin')],capture_output=True,text=True,timeout=30);(where/(name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(name,q.returncode,q.stderr);print(json.dumps(dict(profile=name,exit=q.returncode)),flush=True);return dict(profile=name,exit=q.returncode)
    profiles=[run(name,extra) for name,extra in (('O0',['-O0']),('O2',['-O2']),('O3',['-O3']),('LTO',['-O2','-flto']))];controls=[]
    for name,old,new in (('first-timer','state->firstDelay < 0','state->firstDelay > 0'),('header-duration','% 11U + 5','% 11U + 6'),('burst-count','% 3U + 2','% 3U + 1'),('burst-size','20.0f + 25.0f','20.0f + 26.0f'),('last-timer','state->lastDelay < 0','state->lastDelay > 0')):
        assert BODY.count(old)==1;run('wrong-'+name,['-O2'],BODY.replace(old,new),42);controls.append(name)
    row=dict(cases_per_route=512,executions=4096,profiles=profiles,separate_actual_SDK32_target_typed_providers_and_single_word_caller=True,direct_and_volatile_routes=True,actual_record_actor_fields_and_full_canaries_checked=True,all_11_12_and_5_word_packets=True,all_four_rounding_modes_and_inexact_burst_arithmetic=True,per_call_public_snapshots_and_native_FP_status=True,full_final_owner_actor_output_delta_and_mark_state=True,Header_native_initialized_bytes=5,unwritten_Header_byte5_native_value_not_claimed=True,literal_guest_all_six_Header_bytes_separately_qualified=True,strict_aliasing_trapping_UBSan_and_LTO_type_checks=True,finite_S32_coordinate_conversion_domain=True,effective_controls=controls,source_sha256=p.sha(p.O/'selected-source.c'),corpus_sha256=hashlib.sha256(binary).hexdigest(),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
