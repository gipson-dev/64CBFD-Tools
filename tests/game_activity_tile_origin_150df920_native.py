"""Separate SDK32 target/providers/caller, with explicit N64 command storage order."""
from pathlib import Path
from dataclasses import replace
import hashlib,json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_activity_tile_origin_150df920_match as p;from tools.tests import game_activity_tile_origin_150df920_models as g
BODY=p.BODY
def pack(values):return struct.pack('<%dI'%len(values),*[g.U(x) for x in values])
def actor(m,a):
    b=bytearray(g.data(m,a-16,96))
    for off in (36,40,44):b[off:off+4]=b[off:off+4][::-1]
    return bytes(b)
def actors(m):return b''.join(actor(m,a) for a in g.ACTORS)
def commands(m):return g.data(m,g.COMMANDS-16,288)+g.data(m,g.ALT-16,288)
def digest(m):
    b=actors(m)+commands(m)+g.data(m,g.FADE,3)+pack((g.read(m,g.DELTA),g.read(m,g.MARK),int(g.read(m,g.LIST)==g.ALT),g.U(g.read(m,g.LIST+4)-g.read(m,g.LIST))))
    h=2166136261
    for v in b:h=g.U((h^v)*16777619)
    return h
def mxcsr(csr):
    flags=sum((1<<a) if csr&(1<<b) else 0 for a,b in ((5,2),(4,3),(3,4),(2,5),(0,6)))
    return 0x1f80|((0,3,2,1)[csr&3]<<13)|flags
def cases():
    deltas=(0,1,2,15,16,97,255,256,0xffffffff,0x7fffffff,0x80000000)
    for i in range(1024):
        coords=tuple(g.fp.bits(((i*(j+3))%120001-60000)/4) for j in range(6))
        yield g.Case(view=(0,0,0,0,1,-1)[i%6],actors=i%4,active=((0,1,-1,0x80000000)[(i//3)%4],(i//7)%2,(i//11)%2),fade=tuple((0,1,15,16,95,96,97,127,128,255)[(i//(j+1))%10] for j in range(3)),delta=deltas[i%11],coords=coords,layout=(i//5)%4,seed=i%256,mutation=(i//13)%16,rm=(i//17)%4)
def wire():
    result=bytearray();types={g.TIMER:1,g.LOOKUP:2,g.GATE:3,g.POSITION:4,g.ACTIVITY:5}
    for c in cases():
        initial=g.fixture(c);final,calls,obs,_,csr=g.reference(initial,c)
        result+=pack((c.view,c.actors,*c.active,*c.fade,c.delta,*c.coords,c.layout,c.seed,c.mutation,c.rm))
        result+=actors(initial)+commands(initial)+actors(final)+commands(final)
        result+=pack((*[final[g.FADE+j] for j in range(3)],g.read(final,g.DELTA),g.read(final,g.MARK),int(g.read(final,g.LIST)==g.ALT),len(calls)))
        for i in range(10):
            if i<len(calls):t,args=calls[i];public,callcsr=obs[i];result+=pack((types[t],*args,*([0]*(4-len(args))),mxcsr(callcsr),digest(public)))
            else:result+=bytes(28)
    assert len(result)==1024*1920;return bytes(result)
HEADER=r'''
#ifndef N250_CONTRACT_H
#define N250_CONTRACT_H
#define Gfx SDKOriginalGfx
#include <ultra64.h>
#undef Gfx
/* Host fixture adapter: N64 command bytes and words both remain big-endian. */
typedef struct __attribute__((scalar_storage_order("big-endian"))) {u32 w0,w1;} NativeGwords;
typedef struct __attribute__((scalar_storage_order("big-endian"))) {s32 cmd:8;u32 par:8,len:16;u32 addr;} NativeGdma;
typedef union __attribute__((scalar_storage_order("big-endian"))) {NativeGwords words;NativeGdma dma;long long force_structure_alignment;} Gfx;
#include "structs.h"
#include "native_runtime.h"
_Static_assert(sizeof(void*)==4&&sizeof(long)==4,"SDK32");
_Static_assert(sizeof(Gfx)==8&&sizeof(Gfx)==sizeof(SDKOriginalGfx)&&_Alignof(Gfx)==_Alignof(SDKOriginalGfx),"command stride and SDK32 alignment");
_Static_assert(__builtin_offsetof(struct127,x_position)==20&&__builtin_offsetof(struct127,y_position)==24&&__builtin_offsetof(struct127,z_position)==28,"actual actor coordinates");
typedef struct {u8 low[16];struct127 value;u8 high[16];} ActorArena;
typedef struct {u8 low[16];Gfx value[32];u8 high[16];} CommandArena;
typedef struct {u32 view,actorMask,active[3],fade[3],delta,coords[6],layout,seed,mutation,rm;u8 actorIn[192],commandIn[576],actorOut[192],commandOut[576];u32 fadeOut[3],deltaOut,markOut,listOut,callCount,call[10][7];} Wire;
_Static_assert(sizeof(Wire)==1920&&sizeof(CommandArena)==288,"wire1920 and command arena288");
extern Wire N250_wire;extern ActorArena N250_actors[2];extern CommandArena N250_commands[2];
extern s32 D_800B0E00[2],D_800BE9E4;extern u8 D_800D9950[3];extern u32 N250_mark,N250_call;
void func_150DF920(s32);s32 func_150DF8C0(s32);void N250_caller(s32);
void N250_fail(void);u32 N250_digest(void);u32 N250_csr(void);void N250_setcsr(u32);
#endif
'''
PROVIDERS=r'''
Wire N250_wire;ActorArena N250_actors[2];CommandArena N250_commands[2];
s32 D_800B0E00[2],D_800BE9E4;u8 D_800D9950[3];u32 N250_mark,N250_call;
u32 N250_csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
void N250_setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
static u32 mxcsr(u32 csr){static const u32 modes[4]={0,3,2,1};return 0x1f80|(modes[csr&3]<<13)|((csr&4)?32:0)|((csr&8)?16:0)|((csr&16)?8:0)|((csr&32)?4:0)|((csr&64)?1:0);}
static u32 hash(u32 h,const void *p,u32 n){const u8*b=p;while(n--)h=(h^*b++)*16777619U;return h;}
u32 N250_digest(void){u32 h=2166136261U;unsigned i;u32 tail[4];for(i=0;i<2;i++)h=hash(h,((u8*)&N250_actors[i].value)-16,96);h=hash(h,N250_commands,576);h=hash(h,D_800D9950,3);tail[0]=(u32)D_800BE9E4;tail[1]=N250_mark;tail[2]=(u32)D_800B0E00[0]==(u32)N250_commands[1].value;tail[3]=(u32)D_800B0E00[1]-(u32)D_800B0E00[0];return hash(h,tail,16);}
static void observe(u32 type,u32 a,u32 b,u32 c,u32 d){u32 *r;if(N250_call>=N250_wire.callCount)N250_fail();r=N250_wire.call[N250_call];if(r[0]!=type||r[1]!=a||r[2]!=b||r[3]!=c||r[4]!=d||r[5]!=N250_csr()||r[6]!=N250_digest())N250_fail();N250_call++;N250_mark++;}
static void finish(void){N250_setcsr(mxcsr(((N250_wire.rm+N250_call)&3)|((N250_call&31)<<2)));}
void func_151749A0(s32 timerLimit,s32 counterLimit){observe(1,timerLimit,counterLimit,0,0);finish();}
u8 *func_15083E90(u8 selector){u32 index;observe(2,selector,0,0,0);index=selector-6;finish();if(index>1)N250_fail();return N250_wire.actorMask&(1U<<index)?(u8*)&N250_actors[index].value:0;}
void func_150A2864(u32 slot,s32 disabled){unsigned j;u32 v;observe(3,slot,disabled,0,0);if(N250_wire.mutation&1){struct127*a=&N250_actors[slot-3].value;f32 values[3];for(j=0;j<3;j++)values[j]=((s32)(N250_call*3+j)-9)/4.0f;memcpy(&a->x_position,&values[0],4);memcpy(&a->y_position,&values[1],4);memcpy(&a->z_position,&values[2],4);}v=0;(void)v;finish();}
void func_150A3444(s32 slot,s16 x,s16 y,s16 z){observe(4,slot,(s32)x,(s32)y,(s32)z);finish();}
s32 func_150DF8C0(s32 index){u32 answer;observe(5,index,0,0,0);if((unsigned)index>2)N250_fail();if(N250_wire.mutation&2){u32 bytes=(N250_wire.layout%4==2)?8:(N250_wire.layout%4==3)?24:(N250_wire.layout%4==1)?128:56;D_800B0E00[0]=(s32)N250_commands[1].value;D_800B0E00[1]=(s32)((u8*)N250_commands[1].value+bytes);}if(N250_wire.mutation&4){D_800BE9E4=(s32)(N250_wire.delta+index*17U-1);D_800D9950[index]=(u8)(N250_wire.fade[index]+index*13);}answer=N250_wire.active[index];finish();return (s32)answer;}
'''
CALLER=r'''
void N250_caller(s32 view){void(*volatile route)(s32)=func_150DF920;route(view);}
'''
HARNESS=r'''
void N250_fail(void){fprintf(stderr,"seed=%u view=%x layout=%u mutation=%u call=%u csr=%x\n",N250_wire.seed,N250_wire.view,N250_wire.layout,N250_wire.mutation,N250_call,N250_csr());exit(42);}
static u32 initialcsr(void){static const u32 modes[4]={0,3,2,1};u32 f=N250_wire.seed&3;return 0x1f80|(modes[N250_wire.rm&3]<<13)|((f&1)?32:0)|((f&2)?16:0);}
static unsigned bytes(void){switch(N250_wire.layout%4){case 2:return 8;case 3:return 24;case 1:return 128;default:return 56;}}
static void prepare(void){unsigned i;memset(N250_actors,0xa5,sizeof(N250_actors));for(i=0;i<2;i++)memcpy(((u8*)&N250_actors[i].value)-16,N250_wire.actorIn+96*i,96);memcpy(N250_commands,N250_wire.commandIn,576);for(i=0;i<3;i++)D_800D9950[i]=(u8)N250_wire.fade[i];D_800BE9E4=(s32)N250_wire.delta;D_800B0E00[0]=(s32)N250_commands[0].value;D_800B0E00[1]=(s32)((u8*)N250_commands[0].value+bytes());N250_mark=N250_call=0;N250_setcsr(initialcsr());}
static void verify(void){unsigned i;for(i=0;i<2;i++)if(memcmp(((u8*)&N250_actors[i].value)-16,N250_wire.actorOut+96*i,96))N250_fail();if(memcmp(N250_commands,N250_wire.commandOut,576))N250_fail();for(i=0;i<3;i++)if(D_800D9950[i]!=N250_wire.fadeOut[i])N250_fail();if((u32)D_800BE9E4!=N250_wire.deltaOut||N250_mark!=N250_wire.markOut||N250_call!=N250_wire.callCount||(u32)D_800B0E00[0]!=(u32)N250_commands[N250_wire.listOut].value||(u32)D_800B0E00[1]!=(u32)((u8*)N250_commands[N250_wire.listOut].value+bytes()))N250_fail();}
__attribute__((used,externally_visible)) int main(int argc,char**argv){unsigned i,route;FILE *fd;Gfx probe;probe.words.w0=0xfd123456;probe.words.w1=0x89abcdef;if(probe.dma.cmd!=-3||((u8*)&probe)[0]!=0xfd||((u8*)&probe)[7]!=0xef)return 43;if(argc!=2)return 44;fd=fopen(argv[1],"rb");if(!fd)return 45;for(i=0;i<1024;i++){if(fread(&N250_wire,sizeof(N250_wire),1,fd)!=1)return 46;for(route=0;route<2;route++){prepare();if(route)N250_caller((s32)N250_wire.view);else func_150DF920((s32)N250_wire.view);verify();}}fclose(fd);return 0;}
'''
def main():
    where=p.O/'native-sdk32';assert not where.exists();where.mkdir();root=Path(tempfile.mkdtemp(prefix='cbfd-n250-native-'));binary=wire();(where/'cases.bin').write_bytes(binary)
    for suffix in ('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    for name,text in (('contract.h',HEADER),('target.c','#include "contract.h"\n'+BODY),('providers.c','#include "contract.h"\n'+PROVIDERS),('caller.c','#include "contract.h"\n'+CALLER),('harness.c','#include "contract.h"\n'+HARNESS)):(where/name).write_text(text)
    flags=['-m32','-msse2','-mfpmath=sse','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-fstrict-aliasing','-fno-builtin','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-I'+str(p.R/'conker/include'),'-I'+str(p.R/'conker/include/2.0L'),'-I'+str(where)]
    def run(name,extra,body=BODY,expected=0):
        src=where/(name+'-target.c');src.write_text('#include "contract.h"\n'+body);target=where/(name+'.elf');cmd=['gcc',*flags,*extra,str(src),*[str(where/(n+'.c')) for n in ('providers','caller','harness','native_runtime')],'-o',str(target)]
        q=subprocess.run(cmd,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-3000:])
        exe=root/target.name;shutil.copyfile(target,exe);exe.chmod(0o700);q=subprocess.run([str(exe),str(where/'cases.bin')],capture_output=True,text=True,timeout=30);(where/(name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(name,q.returncode,q.stderr);print(json.dumps(dict(profile=name,exit=q.returncode)),flush=True);return dict(profile=name,exit=q.returncode)
    profiles=[run(name,extra) for name,extra in (('O0',['-O0']),('O2',['-O2']),('O3',['-O3']),('LTO',['-O2','-flto']))]
    controls=[]
    for name,old,new in (('view','view != 0','view == 0'),('actor-bias','200.0f','201.0f'),('next-selector','selector = 7','selector = 8'),('fade-limit','if (*fade > 96) *fade = 96;','if (*fade > 96) *fade = 95;'),('image-key','0x02000000U','0x03000000U'),('fade-divisor','*fade / 16','*fade / 15'),('slot-count','i < 3','i < 2')):
        assert BODY.count(old)==1;run('wrong-'+name,['-O2'],BODY.replace(old,new),42);controls.append(name)
    row=dict(cases_per_route=1024,executions=8192,profiles=profiles,separate_SDK32_target_provider_and_single_word_caller=True,direct_and_volatile_routes=True,explicit_big_endian_Gfx_words_and_signed_command_bitfields_fixture=True,ordinary_little_endian_Gfx_storage_not_claimed=True,actual_actor_fields_and_entire_command_arenas_canaries_checked=True,all_outgoing_arguments_and_native_FP_status_at_every_call=True,per_call_arena_snapshots_checked_by_FNV32=True,full_final_actor_command_fade_delta_and_cached_list_states=True,all_four_rounding_modes=True,strict_aliasing_trapping_UBSan_and_LTO_type_checks=True,finite_S32_and_S16_coordinate_conversion_domain=True,effective_controls=controls,corpus_sha256=hashlib.sha256(binary).hexdigest(),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
