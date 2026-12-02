"""Actual typed SDK32 lifetime C, finite tables and effectful valid providers."""
import hashlib,json,struct,subprocess
from tools.experiments import game_actor_lifetime_dispatch_151321d0_compile as r
from tools.experiments import game_actor_lifetime_dispatch_151321d0_packet as target_packet
from tools.tests import game_actor_lifetime_dispatch_151321d0_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
RUNTIME=r'''
typedef struct {u8 unknown00[8];u32 next;u8 unknown0C[0x2C];f32 position[3];u8 unknown44[0x1C];u32 flags;s16 timer;u8 unknown66[10];u8 cap,first,second,unknown73[3],removal,special,unknown78[10];s16 threshold,multiplier;u8 unknown86[0xC2];u8 gate,tail149[0xB7];} Actor;
typedef char Widths[sizeof(void*)==4&&sizeof(s32)==4&&sizeof(s16)==2&&sizeof(u8)==1&&(s32)0xFFFFFFFFu==-1?1:-1];
typedef char Layout[sizeof(Actor)==512&&__builtin_offsetof(Actor,position)==0x38&&__builtin_offsetof(Actor,flags)==0x60&&__builtin_offsetof(Actor,timer)==0x64&&__builtin_offsetof(Actor,cap)==0x70&&__builtin_offsetof(Actor,threshold)==0x82&&__builtin_offsetof(Actor,multiplier)==0x84&&__builtin_offsetof(Actor,gate)==0x148?1:-1];
typedef char Selectors[__builtin_offsetof(Actor,first)==0x71&&__builtin_offsetof(Actor,second)==0x72&&__builtin_offsetof(Actor,removal)==0x76&&__builtin_offsetof(Actor,special)==0x77?1:-1];
typedef char Signature[__builtin_types_compatible_p(__typeof__(&func_151321D0),void(*)(u8*))?1:-1];
typedef struct {u32 ctl[8];u8 before[512],after[512];u32 ticks[2],beforeTable[55],afterTable[55],beforeMark[4],afterMark[4];} Row;
extern const Row rows[];static const Row *row;static Actor actor __attribute__((section(".test_actor"),aligned(4)));
s32 D_800BE9E4 __attribute__((section(".test_ticks"),aligned(4)));
ActorLifetimeCallback15F680 D_800898B0[25] __attribute__((section(".tab0"),aligned(4)));
ActorLifetimeCallback15F680 D_80089914[26] __attribute__((section(".tab1"),aligned(4)));
ActorRemovalCallback15F680 D_8008997C[3] __attribute__((section(".tab2"),aligned(4)));
ActorLifetimeCallback15F680 D_80089988[1] __attribute__((section(".tab3"),aligned(4)));
static u32 marker[4] __attribute__((section(".test_mark"),aligned(4)));static u32 calls,callHash,error;
static void copy(void *dest,const void *src,u32 n){u8*d=dest;const u8*s=src;while(n--)*d++=*s++;}
static void note(u32 value){callHash=(callHash^value)*16777619u;}
static void tableSet(u32 i,u32 value){if(i<25)D_800898B0[i]=(ActorLifetimeCallback15F680)value;else if(i<51)D_80089914[i-25]=(ActorLifetimeCallback15F680)value;else if(i<54)D_8008997C[i-51]=(ActorRemovalCallback15F680)value;else D_80089988[i-54]=(ActorLifetimeCallback15F680)value;}
static u32 tableWord(u32 i){u32 value;if(i<25)copy(&value,D_800898B0+i,4);else if(i<51)copy(&value,D_80089914+i-25,4);else if(i<54)copy(&value,D_8008997C+i-51,4);else copy(&value,D_80089988+i-54,4);return value;}
static void effect(void){u32 i,n=calls,mode=row->ctl[0];static const u32 services[3]={0x11010000u,0x11020000u,0x11040000u};marker[0]=n;marker[1]=marker[1]*33u+n;
if(mode&1){actor.flags^=0x80u|0x2000u|0x80000u;actor.timer=(s16)((s32)actor.timer+(s32)n-2);actor.cap=(u8)(n*31u+row->beforeMark[2]);}
if(mode&2){actor.first=(u8)((row->before[0x71]+n)%25u);actor.second=(u8)((row->before[0x72]+n)%26u);actor.removal=(u8)((row->before[0x76]+n)%3u);actor.gate=(u8)(n*13u);D_800BE9E4=(s32)(row->ticks[0]+n*0x10001u);actor.threshold=(s16)(n*3u-5u);actor.multiplier=(s16)(n-3u);}
if(mode&4)for(i=0;i<55;i++)tableSet(i,i>=51&&i<54?0x11030000u:services[(i+n)%3]);}
static s32 service(u32 target,u8 *p){u32 result;calls++;note(target);note((u32)p);if((u32)p!=(target==0x1514672Cu?0x30038u:0x30000u))error=1;
if(target==0x1514672Cu)result=row->ctl[5];else if(target==0x1516972Cu)result=0xDEADBEEFu;else result=row->ctl[1+(target-0x11010000u)/0x10000u];effect();return(s32)result;}
static s32 callback0(u8*) __attribute__((section(".callback0"),aligned(4)));
static s32 callback1(u8*) __attribute__((section(".callback1"),aligned(4)));
static void callback2(u8*) __attribute__((section(".callback2"),aligned(4)));
static s32 callback3(u8*) __attribute__((section(".callback3"),aligned(4)));
static s32 callback0(u8*p){return service(0x11010000u,p);}static s32 callback1(u8*p){return service(0x11020000u,p);}static void callback2(u8*p){service(0x11030000u,p);}static s32 callback3(u8*p){return service(0x11040000u,p);}
s32 func_1514672C(u8*) __attribute__((section(".predicate"),aligned(4)));
void func_1516972C(u8*) __attribute__((section(".remove"),aligned(4)));
s32 func_1514672C(u8*p){return service(0x1514672Cu,p);}void func_1516972C(u8*p){service(0x1516972Cu,p);}
static int failure(u32 code,u32 n,u32 off,u32 actual,u32 wanted){u32 info[5]={code,n,off,actual,wanted};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(info),"d"(20):"memory");return code;}
static int run(void){u32 n,i;u8 *p;
if(sizeof(Row)!=1536||(u32)&actor!=0x30000u||(u32)&D_800BE9E4!=0x800BE9E4u||(u32)D_800898B0!=0x800898B0u||(u32)D_80089914!=0x80089914u||(u32)D_8008997C!=0x8008997Cu||(u32)D_80089988!=0x80089988u||(u32)callback0!=0x11010000u||(u32)callback1!=0x11020000u||(u32)callback2!=0x11030000u||(u32)callback3!=0x11040000u)return 10;
for(n=0;n<ROW_COUNT;n++){row=rows+n;copy(&actor,row->before,512);D_800BE9E4=(s32)row->ticks[0];copy(marker,row->beforeMark,16);for(i=0;i<55;i++)tableSet(i,row->beforeTable[i]);calls=error=0;callHash=2166136261u;func_151321D0((u8*)&actor);
if(error)return failure(19,n,0,error,0);if(calls!=row->ctl[6]||callHash!=row->ctl[7])return failure(20,n,calls,callHash,row->ctl[7]);
if((u32)D_800BE9E4!=row->ticks[1])return failure(21,n,0,(u32)D_800BE9E4,row->ticks[1]);
for(i=0;i<55;i++)if(tableWord(i)!=row->afterTable[i])return failure(22,n,i,tableWord(i),row->afterTable[i]);for(i=0;i<4;i++)if(marker[i]!=row->afterMark[i])return failure(23,n,i,marker[i],row->afterMark[i]);
p=(u8*)&actor;for(i=0;i<512;i++)if(p[i]!=row->after[i])return failure(24,n,i,p[i],row->after[i]);}return 0;}
'''
def little_actor(m):
 out=bytearray(g.data(m,g.ACTOR,g.SIZE))
 for off,n in ((8,4),(0x38,4),(0x3c,4),(0x40,4),(0x60,4),(0x64,2),(0x82,2),(0x84,2)):out[off:off+n]=out[off:off+n][::-1]
 return bytes(out)
def hash_words(values):
 h=2166136261
 for x in values:h=((h^g.u32(x))*16777619)&0xffffffff
 return h
def packed(c):
 initial=g.fixture(c);want,calls=g.reference(initial,c);ctl=[c.mutation,*map(g.u32,c.answers),g.u32(c.valid),len(calls),hash_words(x for t,args in calls for x in(t,*args))]
 before=little_actor(initial);after=little_actor(want)
 values=[g.read(initial,g.TICKS),g.read(want,g.TICKS)]+[g.read(m,g.TABLES[0]+4*i)for m in(initial,want)for i in range(55)]+[g.read(m,g.MARK+4*i)for m in(initial,want)for i in range(4)]
 blob=struct.pack('<8I',*ctl)+bytes(before)+bytes(after)+struct.pack('<%dI'%len(values),*values);assert len(blob)==1536;return blob
def main():
 target_packet.prepare()
 text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();assert text==r.BODY;body=text[text.index('typedef s32 (*ActorLifetimeCallback15F680)'):text.index('\ns32 func_151323AC')];cases=[c for c in g.corpus()if not c.extended and not c.real];blob=b''.join(packed(c)for c in cases);fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob);asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 variants=[('selected',body)]
 for label,old,new in (('wrong-clear-mask','~0x200000','~0x100000'),('wrong-primary-gate','& 0x18','& 0x08'),('wrong-second-selector','actor[0x72]','actor[0x71]'),('wrong-timer-step',' - (u32)D_800BE9E4',' + (u32)D_800BE9E4'),('wrong-value-bound','*(s16 *)(actor + 0x64) < *(s16 *)(actor + 0x82)','*(s16 *)(actor + 0x64) > *(s16 *)(actor + 0x82)'),('wrong-removal-selector','actor[0x76]','actor[0x77]'),('wrong-position-argument','func_1514672C(actor + 0x38)','func_1514672C(actor + 0x3C)')):
  assert old in body,label;variants.append((label,body.replace(old,new)))
 results=[];runtime=RUNTIME
 sections={'.test_actor':g.ACTOR,'.test_ticks':g.TICKS,'.test_mark':g.MARK,'.tab0':g.TABLES[0],'.tab1':g.TABLES[1],'.tab2':g.TABLES[2],'.tab3':g.TABLES[3],'.predicate':g.PRED,'.remove':g.REMOVE,**{'.callback'+str(i):x for i,x in enumerate(g.SERVICES)}}
 for label,source in variants:
  for opt in (('-O0','-O2','-O3')if label=='selected'else('-O2',)):
   src=r.O/('replay-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text('#include <ultra64.h>\nvoid func_1516972C(u8 *);\n'+source+'\n#define ROW_COUNT '+str(len(cases))+'\n'+runtime+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'));command=native_command(opt,True)+['-fstrict-aliasing','-fno-inline']+['-Wl,--section-start='+n+'='+hex(v)for n,v in sections.items()]+[str(src),str(asm),'-o',str(exe)]
   q=subprocess.run(command,cwd=r.R,capture_output=True,text=True);(r.O/('replay-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr;q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not q.stderr,(label,opt,q.stderr)
   if label=='selected':assert q.returncode==0 and not q.stdout,(label,opt,q.returncode,struct.unpack('<5I',q.stdout)if len(q.stdout)==20 else q.stdout)
   else:assert q.returncode>0 and len(q.stdout)==20,(label,q.returncode,q.stdout)
   results.append(dict(variant=label,optimization=opt,exit=q.returncode))
 q=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,typed_actual_SDK32_C=True,UBSan_strict_aliasing_no_inline=True,actor_offsets_widths_table_extents_and_signature_statically_checked=True,all512_actor_bytes_and55_function_pointers_checked=True,ticks_markers_call_arguments_and_call_counts_checked=True,provider_mutation_modes=8,effective_C_controls=7,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0,scope='Actual typed actor and finite25/26/3/1 callback arrays, known mapped C function addresses and opaque one-argument providers. All tick bit patterns and signed-halfword boundaries; no native claim for out-of-range selectors. Original position predicate is exercised separately in guest execution.')
 (r.O/'replay-native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
