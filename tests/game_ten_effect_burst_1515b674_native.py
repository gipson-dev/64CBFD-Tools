"""Execute actual typed C with initialized-byte o32 host fixtures and UBSan."""
import hashlib,json,struct,subprocess
from tools.experiments import game_ten_effect_burst_1515b674_compile as r
from tools.experiments import game_ten_effect_burst_1515b674_packet as target_packet
from tools.tests import game_ten_effect_burst_1515b674_guest as g
from tools.experiments.game_ten_effect_burst_1515b674_compile import DECL,BODY
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
MAXCALL=141
RUNTIME=r'''
typedef struct {u32 target,count,args[7],dm[3],pm;u8 d[88],p[24];} Call;
typedef struct {u32 slot,seed,selector,pattern,allocated,mutation,phase,count;u8 initial[256],wanted[256],mask[256];Call calls[141];} Row;
extern const Row rows[ROW_COUNT];
typedef char ABI[(sizeof(void*)==4&&sizeof(Call)==164&&sizeof(Row)==23924&&sizeof(BurstDescriptor1515B674)==88&&sizeof(BurstPayload1515B674)==24&&sizeof(BurstWorkspace1515B674)==116&&__builtin_offsetof(BurstWorkspace1515B674,descriptor)==28)?1:-1];
static const Row*current;static u32 ordinal,error,randomIndex,realIndex,factoryIndex,df,pf;
static u8 *descriptor;static const u8 *payload;static u32 dg,pg;static union {u32 align;u8 bytes[256];} output;
static void bytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 word(const void*p){u32 v;bytes(&v,p,4);return v;}
static u16 half(const void*p){u16 v;bytes(&v,p,2);return v;}
static f32 number(u32 v){f32 f;bytes(&f,&v,4);return f;}
static u32 width(u32 kind,u32 i){if(kind)return i<2?2:i>=4?4:1;return i<16||(i>=0x24&&i<0x40)?4:i>=0x12&&i<0x1A?2:1;}
static u8 canonical(const u8*p,u32 kind,u32 i){u32 n=width(kind,i),v;if(n==1)return p[i];v=n==4?word(p+(i&~3u)):half(p+(i&~1u));return(u8)(v>>(8*(n-1-(i&(n-1)))));}
static void nativeize(u8*p,u32 kind,u32 size){u32 i,n,j;u8 t;for(i=0;i<size;i+=n){n=width(kind,i);for(j=0;j<n/2;j++){t=p[i+j];p[i+j]=p[i+n-1-j];p[i+n-1-j]=t;}}}
static u32 address(const void*p){u32 a=(u32)p;if(a>=(u32)output.bytes&&a<(u32)output.bytes+256)return 0x70000u+a-(u32)output.bytes;if(descriptor&&a>=(u32)descriptor&&a<(u32)descriptor+88)return dg+a-(u32)descriptor;if(payload&&a>=(u32)payload&&a<(u32)payload+24)return pg+a-(u32)payload;return a;}
static void record(u32 target,u32 n,const u32*a){u32 i;const Call*c;if(ordinal>=current->count){error=1;return;}c=current->calls+ordinal;if(c->target!=target||c->count!=n)error=2;for(i=0;i<n;i++)if(c->args[i]!=a[i])error=3;
 for(i=0;i<88;i++)if(c->dm[i/32]>>(i%32)&1){if(!descriptor||canonical(descriptor,0,i)!=c->d[i])error=4;}
 for(i=0;i<24;i++)if(c->pm>>i&1){if(!payload||canonical(payload,1,i)!=c->p[i])error=5;}
 ordinal++;
}
static void effect(void){u32 i,n=ordinal;if((current->mutation&1)&&descriptor){for(i=0;i<88;i++)descriptor[i]=(u8)(current->seed+n*11+i*3);nativeize(descriptor,0,88);for(i=0;i<4;i++){f32 v=(current->seed+n+i)*.125f;bytes(descriptor+4*i,&v,4);}df=1;}
 if((current->mutation&2)&&payload){for(i=0;i<24;i++)((u8*)payload)[i]=(u8)(current->seed+n*7+i*5);nativeize((u8*)payload,1,24);pf=1;}
}
s32 func_150ADA20(void){static const u32 values[9]={0,1,50,51,100,101,0x7FFFFFFFu,0x80000000u,0xFFFFFFFFu};u32 v;record(0x150ADA20u,0,0);effect();v=values[(randomIndex+current->pattern)%9];randomIndex++;return(s32)v;}
f32 func_150ADA68(void){static const u32 values[8]={0,0x80000000u,0x3E000000u,0x3F000000u,0x3F7FFFFFu,0x3F800000u,0xBE800000u,1};u32 v;record(0x150ADA68u,0,0);effect();v=values[(realIndex+current->pattern)%8];realIndex++;return number(v);}
u8 func_151D8E20(void){u32 v;record(0x151D8E20u,0,0);effect();v=(current->selector+factoryIndex)%13;return(u8)v;}
static u8 callback(u32 target){u32 v;record(target,0,0);effect();v=current->seed+ordinal*19;return(u8)v;}
#define CB(name,addr) static u8 name(void){return callback(addr);}
CB(cb0,0x151D97A8u) CB(cb1,0x151D9878u) CB(cb2,0x151D98D0u) CB(cb3,0x151D9820u) CB(cb4,0x151D9918u) CB(cb5,0x151D9960u) CB(cb6,0x151D99C8u) CB(cb7,0x151D9A20u) CB(cb9,0x151D9A68u) CB(cb10,0x151D9AC0u) CB(cb11,0x151D9ADCu) CB(cb12,0x151D9B34u)
u8(*D_8008FD04[])(void)={cb0,cb1,cb2,cb3,cb4,cb5,cb6,cb7,cb7,cb9,cb10,cb11,cb12};
void*func_1515548C(u8*d,s32 callbackId,s32*pair,s32 count,s32 extra,u8 slot,s32 context){u32 a[7],v;descriptor=d;dg=current->calls[ordinal].args[0];a[0]=address(d);a[1]=callbackId;a[2]=address(pair);a[3]=count;a[4]=extra;a[5]=slot;a[6]=context;record(0x1515548Cu,7,a);effect();v=current->allocated>>factoryIndex&1;factoryIndex++;return v?output.bytes:0;}
void*memcpy(void*d,const void*s,size_t n){u32 a[3];payload=s;pg=current->calls[ordinal].args[1];a[0]=address(d);a[1]=address(s);a[2]=n;record(0x10022EC0u,3,a);effect();bytes(d,s,n);return d;}
static int run(void){u32 n,i;for(n=0;n<ROW_COUNT;n++){current=rows+n;ordinal=error=randomIndex=realIndex=factoryIndex=df=pf=0;descriptor=0;payload=0;dg=pg=0;bytes(output.bytes,current->initial,256);func_1515B674((s16)current->slot);if(error)return 20+error;if(ordinal!=current->count||factoryIndex!=10)return 30;for(i=0;i<256;i++)if(current->mask[i]){u8 v=i>=0x70&&i<0x88?canonical(output.bytes+0x70,1,i-0x70):output.bytes[i];if(v!=current->wanted[i])return 31;}}return 0;}
'''
def row(c):
 initial=g.fixture(c);wanted,s=g.reference(initial,c);g.compare(c,[g.streams()[0]])
 mask=bytearray([1]*256)
 if c.allocated:
  for i in range(24):mask[0x70+i]=int(s.fullP or i in g.PI)
 else:
  # No payload was copied, so the output remains the byte-initialized fixture.
  for i in range(0x70,0x88):mask[i]=0
 b=bytearray(struct.pack('<8I',g.u32(c.slot),c.seed,c.selector,c.pattern,c.allocated,c.mutation,c.phase,len(s.calls)))+g.data(initial,g.OUTPUT,256)+g.data(wanted,g.OUTPUT,256)+mask
 for j in range(MAXCALL):
  if j<len(s.calls):
   target,args=s.calls[j];d,p=s.obs[j];dm,pm=s.masks[j]
  else:target,args,d,p,dm,pm=0,(),b'',b'',set(),set()
  masks=[sum(1<<(i-32*k)for i in dm if 32*k<=i<32*k+32)for k in range(3)]
  b+=struct.pack('<13I',target,len(args),*args,*([0]*(7-len(args))),*masks,sum(1<<i for i in pm))+d.ljust(88,b'\0')+p.ljust(24,b'\0')
 assert len(b)==23924,len(b);return b
def main():
 target_packet.prepare()
 cases=list(g.corpus());blob=b''.join(row(c)for c in cases);fixture=r.O/'replay-burst-native-rows.bin';fixture.write_bytes(blob);asm=r.O/'replay-burst-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 selected=DECL+BODY;current=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();assert selected.rstrip()in current
 variants=[('selected',selected)]
 for name,old,new in(('wrong-radius','* 105.0f','* 106.0f'),('wrong-lifetime-modulus','% 51U','% 50U'),('wrong-opacity-modulus','% 101U','% 100U'),('wrong-count','remaining = 10','remaining = 9'),('reset-sticky-flags','    while (remaining--) {','    while (remaining--) {\n        work.descriptor.flags = 25;'),('wrong-copy-length','&work.payload, 24','&work.payload, 20')):
  assert old in selected;variants.append((name,selected.replace(old,new)))
 results=[]
 for label,body in variants:
  for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
   src=r.O/('replay-burst-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text('#include <ultra64.h>\n#include <string.h>\ns32 func_150ADA20(void);f32 func_150ADA68(void);\n'+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
   q=subprocess.run(native_command(opt,True)+['-Wno-unused-variable','-fstrict-aliasing','-fno-inline',str(src),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True);(r.O/('replay-burst-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not(q.stdout or q.stderr),(label,opt,q.stdout,q.stderr)
   assert(q.returncode==0)==(label=='selected'),(label,opt,q.returncode);results.append(dict(variant=label,optimization=opt,exit=q.returncode))
 report=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,effective_C_controls=6,actual_typed_C=True,SDK32_UBSan_strict_aliasing_no_inline=True,only_initialized_bytes_observed_until_provider_initializes_opaque_spans=True,ten_calls_indirect_callbacks_sticky_flags_and_payloads_checked=True,all_native_rows_original_ISA_checked=True,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-burst-semantic-native.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
