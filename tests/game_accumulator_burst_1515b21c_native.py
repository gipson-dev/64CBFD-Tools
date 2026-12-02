"""Execute the recovered typed C with SDK32, strict aliasing and UBSan."""
import hashlib,json,struct,subprocess
from tools.experiments import game_accumulator_burst_1515b21c_compile as r
from tools.experiments import game_accumulator_burst_1515b21c_packet as target_packet
from tools.tests import game_accumulator_burst_1515b21c_guest as g
from tools.experiments.game_accumulator_burst_1515b21c_compile import DECL,BODY
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
MAXCALL=64
RUNTIME=r'''
typedef struct {u32 target,count,args[3],dm[4],pm[2];u8 d[112],p[40];} Call;
typedef struct {u32 seed,pattern,allocated,mutation,phase,count;u8 initialOwner[128],initialOutput[256],wantedOwner[128],wantedOutput[256];Call calls[64];} Row;
extern const Row rows[ROW_COUNT];
typedef char ABI[(sizeof(void*)==4&&sizeof(Call)==196&&sizeof(Row)==13336&&sizeof(AccumulatorDescriptor1515B21C)==112&&sizeof(AccumulatorPayload1515B21C)==40&&sizeof(AccumulatorWorkspace1515B21C)==152&&__builtin_offsetof(AccumulatorWorkspace1515B21C,descriptor)==40)?1:-1];
static const Row*current;static u32 ordinal,error,randomIndex,realIndex,factoryIndex,copied;
static u8 *descriptor;static const u8*payload;static u32 dg,pg;
static union {struct260 object;u8 bytes[128];} owner;
static union {u32 align;u8 bytes[256];} output;
f32 D_800BE9A4;
static void bytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 word(const void*p){u32 v;bytes(&v,p,4);return v;}
static u16 half(const void*p){u16 v;bytes(&v,p,2);return v;}
static f32 number(u32 v){f32 f;bytes(&f,&v,4);return f;}
static u32 width(u32 kind,u32 i){if(kind==2)return i>=0x28&&i<0x40?4:1;if(kind==1)return(i<4||(i>=8&&i<0x18)||i>=0x1C)?4:1;return(i<8||(i>=0xC&&i<0x14)||(i>=0x24&&i<0x5C))?4:(i>=8&&i<0xC)||(i>=0x1E&&i<0x24)?2:1;}
static u8 canonical(const u8*p,u32 kind,u32 i){u32 n=width(kind,i),v;if(n==1)return p[i];v=n==4?word(p+(i&~3u)):half(p+(i&~1u));return(u8)(v>>(8*(n-1-(i&(n-1)))));}
static void nativeize(u8*p,u32 kind,u32 size){u32 i,n,j;u8 t;for(i=0;i<size;i+=n){n=width(kind,i);for(j=0;j<n/2;j++){t=p[i+j];p[i+j]=p[i+n-1-j];p[i+n-1-j]=t;}}}
static u32 address(const void*p){u32 a=(u32)p;if(a>=(u32)output.bytes&&a<(u32)output.bytes+256)return 0x70000u+a-(u32)output.bytes;if(descriptor&&a>=(u32)descriptor&&a<(u32)descriptor+112)return dg+a-(u32)descriptor;if(payload&&a>=(u32)payload&&a<(u32)payload+40)return pg+a-(u32)payload;return a;}
static void record(u32 target,u32 n,const u32*a){u32 i;const Call*c;if(ordinal>=current->count){error=1;return;}c=current->calls+ordinal;if(c->target!=target||c->count!=n)error=2;for(i=0;i<n;i++)if(c->args[i]!=a[i])error=3;
 for(i=0;i<112;i++)if(c->dm[i/32]>>(i%32)&1){if(!descriptor||canonical(descriptor,0,i)!=c->d[i])error=4;}
 for(i=0;i<40;i++)if(c->pm[i/32]>>(i%32)&1){if(!payload||canonical(payload,1,i)!=c->p[i])error=5;}
 ordinal++;
}
static void effect(u32 target){u32 i,n=ordinal;if((current->mutation&1)&&descriptor){for(i=0;i<112;i++)descriptor[i]=(u8)(current->seed+n*11+i*3);nativeize(descriptor,0,112);}
 if(current->mutation&2){for(i=0;i<3;i++){f32 f=(current->seed+n+i)*.125f;bytes(owner.bytes+0x28+4*i,&f,4);} {f32 rate=-7.f,upper=-99.f;bytes(owner.bytes+0x34,&rate,4);bytes(owner.bytes+0x3C,&upper,4);D_800BE9A4=17.f;}}
 if(target==0x151303BCu&&(current->mutation&4)){f32 f=factoryIndex==0?2.25f:.5f;bytes(owner.bytes+0x38,&f,4);}
}
s32 func_150ADA20(void){static const u32 values[8]={0,1,150,151,152,0x7FFFFFFFu,0x80000000u,0xFFFFFFFFu};u32 v;record(0x150ADA20u,0,0);effect(0x150ADA20u);v=values[(randomIndex+current->pattern)%8];randomIndex++;return(s32)v;}
f32 func_150ADA68(void){static const u32 values[8]={0,0x80000000u,0x3E000000u,0x3F000000u,0x3F7FFFFFu,0x3F800000u,0xBE800000u,1};u32 v;record(0x150ADA68u,0,0);effect(0x150ADA68u);v=values[(realIndex+current->pattern)%8];realIndex++;return number(v);}
void*func_151303BC(void*d,u8 mode,s32 size){u32 a[3],v;descriptor=d;dg=current->calls[ordinal].args[0];a[0]=address(d);a[1]=mode;a[2]=size;record(0x151303BCu,3,a);effect(0x151303BCu);v=current->allocated>>factoryIndex&1;factoryIndex++;return v?output.bytes:0;}
void*memcpy(void*d,const void*s,size_t n){u32 a[3];payload=s;pg=current->calls[ordinal].args[1];a[0]=address(d);a[1]=address(s);a[2]=n;record(0x10022EC0u,3,a);effect(0x10022EC0u);bytes(d,s,n);copied=1;return d;}
static int run(void){u32 n,i;for(n=0;n<ROW_COUNT;n++){current=rows+n;ordinal=error=randomIndex=realIndex=factoryIndex=copied=0;descriptor=0;payload=0;dg=pg=0;bytes(owner.bytes,current->initialOwner,128);nativeize(owner.bytes,2,128);bytes(output.bytes,current->initialOutput,256);D_800BE9A4=number(times[n]);func_1515B21C(&owner.object);if(error)return 20+error;if(ordinal!=current->count)return 30;for(i=0;i<128;i++)if(canonical(owner.bytes,2,i)!=current->wantedOwner[i])return 31;for(i=0;i<256;i++){u8 v=copied&&i>=0xA8&&i<0xD0?canonical(output.bytes+0xA8,1,i-0xA8):output.bytes[i];if(v!=current->wantedOutput[i])return 32;}}return 0;}
'''
def row(c):
 initial=g.fixture(c);wanted,s=g.reference(initial,c);g.compare(c,[g.streams()[0]])
 assert len(s.calls)<=MAXCALL
 b=bytearray(struct.pack('<6I',c.seed,c.pattern,c.allocated,c.mutation,c.phase,len(s.calls)))+g.data(initial,g.OWNER,128)+g.data(initial,g.OUTPUT,256)+g.data(wanted,g.OWNER,128)+g.data(wanted,g.OUTPUT,256)
 for j in range(MAXCALL):
  if j<len(s.calls):target,args=s.calls[j];d,p=s.obs[j];dm,pm=s.masks[j]
  else:target,args,d,p,dm,pm=0,(),b'',b'',set(),set()
  masks=[sum(1<<(i-32*k)for i in dm if 32*k<=i<32*k+32)for k in range(4)]+[sum(1<<(i-32*k)for i in pm if 32*k<=i<32*k+32)for k in range(2)]
  b+=struct.pack('<11I',target,len(args),*args,*([0]*(3-len(args))),*masks)+d.ljust(112,b'\0')+p.ljust(40,b'\0')
 assert len(b)==13336,len(b);return b
def main():
 target_packet.prepare()
 cases=list(g.corpus());blob=b''.join(row(c)for c in cases);fixture=r.O/'replay-burst-native-rows.bin';fixture.write_bytes(blob);asm=r.O/'replay-burst-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 prefix='#include <ultra64.h>\n#include <string.h>\n#include "structs.h"\ntypedef struct {f32 x,y,z;} GroundPoint1515AF90;typedef struct {GroundPoint1515AF90 position;f32 scale,zero,upperHeight;} GroundPayload1515AF90;extern f32 D_800BE9A4;\ns32 func_150ADA20(void);f32 func_150ADA68(void);\n'
 selected=DECL+BODY;current=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();assert selected.rstrip()in current
 variants=[('selected',selected)]
 for name,old,new in(('wrong-threshold','1.0f < state->zero','1.0f <= state->zero'),('wrong-lifetime','% 152U','% 151U'),('wrong-opacity','% 151U','% 150U'),('wrong-upper-height','state->upperHeight','state->position.y'),('wrong-decrement','state->zero -= 1.0f','state->zero -= 2.0f'),('wrong-copy-length','&work.payload, 40','&work.payload, 36')):
  assert old in selected;variants.append((name,selected.replace(old,new)))
 results=[];times='static const u32 times[ROW_COUNT]={'+','.join(hex(c.time)+'u'for c in cases)+'};\n'
 for label,body in variants:
  for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
   src=r.O/('replay-burst-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text(prefix+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+times+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
   q=subprocess.run(native_command(opt,True)+['-Wno-unused-variable','-fstrict-aliasing','-fno-inline',str(src),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True);(r.O/('replay-burst-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   q=subprocess.run([str(exe)],cwd=r.R,capture_output=True,timeout=20);assert not(q.stdout or q.stderr),(label,opt,q.stdout,q.stderr)
   assert(q.returncode==0)==(label=='selected'),(label,opt,q.returncode);results.append(dict(variant=label,optimization=opt,exit=q.returncode))
 q=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,effective_C_controls=6,actual_typed_C=True,SDK32_UBSan_strict_aliasing_no_inline=True,descriptor96_initialized_and16_opaque_bytes_respected=True,payload40_initialized=True,all_native_rows_original_ISA_checked=True,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-burst-semantic-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
