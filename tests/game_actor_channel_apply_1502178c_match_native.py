"""Four real SDK32 TUs, literal vectors, complete byte codecs and actual wrapper C."""
from tools.tests.game_actor_channel_apply_1502178c_match_model import *
from tools.tests import game_actor_channel_apply_1502178c_match_bridge as bridge
from functools import lru_cache
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import body
import re
bridge.helper_words=lru_cache(maxsize=1)(bridge.helper_words)
def quiet(cmd,label):
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);p=O/(label+'.log');p.write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,(q.stdout+q.stderr)[-5000:])
def make_vectors():
    truth,_=roots();rows=[c for c in cases()if c.phase==0 and c.fcsr==0 and c.special not in(1,2)and(c.seed%3==0 or c.special or c.count==255 or c.index==0x7FFFFFFF)]
    data=bytearray();stream=hashlib.sha256()
    for c in rows:
        initial=fixture(c);m=bridge.runone(c,truth);packet=bytearray(struct.pack('>%dI'%(len(c.__dict__)+1),*(U(v)for v in c.__dict__.values()),len(m.calls)));packet+=wire(initial)+wire(m.memory);stream.update(wire(m.memory))
        for (t,args),(_,slot,snapshot)in zip(m.calls,m.observations):packet+=struct.pack('>16I',t,len(args),*(list(args)+[0]*(14-len(args))))+bytes([slot])+snapshot
        data+=struct.pack('>I',len(packet)+4)+packet
    p=O/'native-vectors-v41.bin';assert not p.exists();p.write_bytes(data)
    row=dict(passed=True,cases=len(rows),vector_bytes=len(data),vector_SHA256=sha(p),logical_stream_SHA256=stream.hexdigest(),full_initial_and_expected_wire_bytes_per_case=196080,literal_original_root_and_real34_word_wrapper_executed=True,all14_argument_words_probe_byte_and812_actor_bytes_per_call=True,NaN_float_to_integer_and_guest_FP_control_cases_excluded=True,source_installed=False,new_matching_credit=0)
    (O/'vectors-v41.json').write_text(json.dumps(row,indent=2)+'\n');return len(rows)
HEADER=r'''
typedef struct {
 u8 beforeC8[200];u16 *gates[2];u8 beforeEA[26],enabled[2],beforeF0[4];u8 *descriptors[2];u8 before138[64],busy,pad139,count[2],before458[796];
 u8 *values[2];u8 before788[808],stationary,tail[119];
} ActorChannelGlobals40;
typedef struct {u8 before[16];ActorChannelGlobals40 data;u8 after[16];} GlobalsBank40;
typedef struct {u8 before[16];struct127 data[26];u8 after[16];} ActorsBank40;
typedef struct {u8 prefix[4];s32 word;u8 tail[8];} ProbeBytes40;
typedef struct {u8 before[16];ProbeBytes40 data;u8 after[16];} ProbeBank40;
extern GlobalsBank40 cbfd_globals_bank;extern ActorsBank40 cbfd_actors_bank;extern ProbeBank40 cbfd_probe_bank;
#define D_800C35C8 (cbfd_globals_bank.data.gates)
#define D_800C35EA (cbfd_globals_bank.data.enabled)
#define D_800C35F0 (cbfd_globals_bank.data.descriptors)
#define D_800C3638 (cbfd_globals_bank.data.busy)
#define D_800C363A (cbfd_globals_bank.data.count)
#define D_800C3958 (cbfd_globals_bank.data.values)
#define D_800C3C88 (cbfd_globals_bank.data.stationary)
#define D_800CC2D0 (cbfd_actors_bank.data)
#define D_800D35DC (cbfd_probe_bank.data.word)
#define ACTOR_PROBE_SLOT_49D30 (*(u8 *)&D_800D35DC)
void func_1502178C(void*,s32,s32);u8 *func_15083E90(u8);f32 sqrtf(f32);
void func_1510E7A4(s32,s32,s32,s32,s32,s32,f32,f32,f32,f32,u16,s32,f32,f32);
void func_1510E950(s32,s32,s32,s32,s32,s32,s32,f32,f32,f32,f32,u16,s32,f32,f32,s32);
void func_15062BDC(struct127*,f32,f32);void func_1506160C(struct127*,u8,u8,u8,u8);
void cbfd_channel_caller(void*,s32,s32,s32);void cbfd_channel_continue(void*,s32,s32);
_Static_assert(sizeof(void*)==4&&sizeof(struct127)==812&&sizeof(ActorChannelGlobals40)==2048,"Real SDK32 actor and global extents");
_Static_assert(offsetof(ActorChannelGlobals40,gates)==0xC8&&offsetof(ActorChannelGlobals40,enabled)==0xEA&&offsetof(ActorChannelGlobals40,descriptors)==0xF0,"Gate/descriptor layout");
_Static_assert(offsetof(ActorChannelGlobals40,busy)==0x138&&offsetof(ActorChannelGlobals40,count)==0x13A&&offsetof(ActorChannelGlobals40,values)==0x458&&offsetof(ActorChannelGlobals40,stationary)==0x788,"Shared control layout");
_Static_assert(sizeof(ProbeBytes40)==16&&offsetof(ProbeBytes40,word)==4,"First byte of the actual word object");
_Static_assert(offsetof(ActorsBank40,after)==16+26*812&&offsetof(GlobalsBank40,after)==16+2048&&offsetof(ProbeBank40,after)==16+16,"Contiguous typed canaries");
_Static_assert(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__,"Explicit i386 codec");
'''
DRIVER=r'''
#include "native-sdk-v41.h"
#define WIRE_BYTES 98040u
#define CALL_BYTES 877u
extern const u8 cbfd_vector_start[],cbfd_vector_end[];
__asm__(".section .rodata\n.globl cbfd_vector_start\ncbfd_vector_start:\n.incbin \"VECTOR_PATH\"\n.globl cbfd_vector_end\ncbfd_vector_end:\n.text\n");
GlobalsBank40 cbfd_globals_bank;ActorsBank40 cbfd_actors_bank;ProbeBank40 cbfd_probe_bank;
#define GUARDED(NAME,TYPE,COUNT) static struct{u8 before[16];TYPE data[COUNT];u8 after[16];}NAME
GUARDED(valueBank,SequenceAppliedValues49D30,1024);GUARDED(descriptorBank,SequenceApplyDescriptor49D30,512);GUARDED(gateBank,u16,512);
typedef struct {SequenceMotionFeedback49D30 feedback;u8 tail[28];} Feedback40;
GUARDED(feedbackBank,Feedback40,1);
static u8 literals[16],marks[64],encoded[WIRE_BYTES];
static const u8 *current,*expectedCalls;static u32 error,ordinal,callCount,continuations;static void *heightObject;
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static u32 same(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 0;return 1;}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void putbe(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static u32 hostword(const void*p){const u8*b=p;return b[0]|((u32)b[1]<<8)|((u32)b[2]<<16)|((u32)b[3]<<24);}
static void setword(void*p,u32 v){u8*b=p;b[0]=v;b[1]=v>>8;b[2]=v>>16;b[3]=v>>24;}
static void sethalf(void*p,u32 v){u8*b=p;b[0]=v;b[1]=v>>8;}
static u32 fword(f32 v){return hostword(&v);}
static u32 arg(u32 n){return be(current+4+4*n);}
static struct127 *activeActor(void){return D_800CC2D0+(arg(ARG_SEED)%26u);}
static u32 actorGuest(void){return 0x800CC2D0u+(arg(ARG_SEED)%26u)*812u;}
static void scalar(void*d,u8*w,u32 n,u32 encode){u8*p=d;if(encode){if(n==4)putbe(w,hostword(p));else{w[0]=p[1];w[1]=p[0];}}else if(n==4)setword(p,be(w));else{p[0]=w[1];p[1]=w[0];}}
static u8*valuePointer(u32 v){if(v<0x130000u||v>=0x141000u||(v-0x130000u)%68u){error=3;return(u8*)valueBank.data;}return(u8*)&valueBank.data[(v-0x130000u)/68u];}
static u8*descriptorPointer(u32 v){if(v<0x124000u||v>=0x125000u||(v-0x124000u)%8u){error=3;return(u8*)descriptorBank.data;}return(u8*)&descriptorBank.data[(v-0x124000u)/8u];}
static u32 guestPointer(const void*p){
 u32 v=(u32)p;if(!v)return 0;
 if(v>=(u32)D_800CC2D0&&v<(u32)(D_800CC2D0+26))return 0x800CC2D0u+v-(u32)D_800CC2D0;
 if(v>=(u32)valueBank.data&&v<(u32)(valueBank.data+1024))return 0x130000u+v-(u32)valueBank.data;
 if(v>=(u32)descriptorBank.data&&v<(u32)(descriptorBank.data+512))return 0x124000u+v-(u32)descriptorBank.data;
 if(v>=(u32)gateBank.data&&v<(u32)(gateBank.data+512))return 0x120000u+v-(u32)gateBank.data;
 if(v>=(u32)feedbackBank.data&&v<(u32)(feedbackBank.data+1))return 0x148000u+v-(u32)feedbackBank.data;
 error=3;return 0xFFFFFFFFu;
}
static u32 publicPointer(const void*p){u32 v=(u32)p;return (v>=(u32)&cbfd_globals_bank&&v<(u32)(&cbfd_globals_bank+1))||(v>=(u32)&cbfd_probe_bank&&v<(u32)(&cbfd_probe_bank+1))||(v>=(u32)D_800CC2D0&&v<(u32)(D_800CC2D0+26))||(v>=(u32)valueBank.data&&v<(u32)(valueBank.data+1024))||(v>=(u32)descriptorBank.data&&v<(u32)(descriptorBank.data+512))||(v>=(u32)gateBank.data&&v<(u32)(gateBank.data+512))||(v>=(u32)feedbackBank.data&&v<(u32)(feedbackBank.data+1));}
static u32 privateHeight(void*p){
 /* This is one live C float object, not the physical i386 stack address.
    Its literal MIPS entry-SP-minus-eight home is checked separately. */
 if(!p||((u32)p&3u)||publicPointer(p)){error=4;return 0xFFFFFFFFu;}
 if(!heightObject)heightObject=p;else if(heightObject!=p)error=4;
 return GUEST_STACK+arg(ARG_PHASE)-8u;
}
static void actorCodec(u32 i,u8*w,u32 encode){
 static const u16 words[]={0,20,24,28,40,44,48,52,60,64,84,184,196,280,332,336,340,344,384,388,392,396,460};
 static const u16 halves[]={118,120,122,178,204,418};u32 j;struct127*a=D_800CC2D0+i;
 if(encode)copy(w,a,812);else copy(a,w,812);
 for(j=0;j<sizeof(words)/sizeof(words[0]);j++)scalar((u8*)a+words[j],w+words[j],4,encode);
 for(j=0;j<sizeof(halves)/sizeof(halves[0]);j++)scalar((u8*)a+halves[j],w+halves[j],2,encode);
 if(i==arg(ARG_SEED)%26u){
  if(encode)putbe(w+0x31C,guestPointer(a->unk31C));
  else{u32 v=be(w+0x31C);if(v!=0&&v!=0x148000u)error=3;a->unk31C=v?(struct126*)&feedbackBank.data[0].feedback:0;}
 }
}
static void codec(u8*w,u32 encode){
 static const u8 voff[]={0,4,8,12,16,20,24,28,32,52,56,60,64};u32 i,j;u8*p=w;
 if(encode)copy(p,&cbfd_globals_bank.data,2048);else copy(&cbfd_globals_bank.data,p,2048);
 for(i=0;i<2;i++){
  if(encode){putbe(p+200+4*i,guestPointer(D_800C35C8[i]));putbe(p+240+4*i,guestPointer(D_800C35F0[i]));putbe(p+1112+4*i,guestPointer(D_800C3958[i]));}
  else{u32 a=be(p+200+4*i);if(a<0x120000u||a>=0x120400u||(a&1u))error=3;D_800C35C8[i]=gateBank.data+(a-0x120000u)/2u;D_800C35F0[i]=descriptorPointer(be(p+240+4*i));D_800C3958[i]=valuePointer(be(p+1112+4*i));}
 }p+=2048;
 /* The first-byte word view is a byte representation; swapping this word
    numerically would move the accessed byte on a little-endian host. */
 if(encode)copy(p,&cbfd_probe_bank.data,16);else copy(&cbfd_probe_bank.data,p,16);p+=16;
 if(encode)copy(p,literals,16);else copy(literals,p,16);p+=16;
 for(i=0;i<512;i++)scalar(gateBank.data+i,p+2*i,2,encode);p+=1024;
 for(i=0;i<512;i++){SequenceApplyDescriptor49D30*d=descriptorBank.data+i;u8*q=p+8*i;if(encode)copy(q,d,8);else copy(d,q,8);scalar(&d->kind,q,2,encode);scalar(&d->verticalOffset,q+4,2,encode);}p+=4096;
 for(i=0;i<1024;i++){u8*d=(u8*)(valueBank.data+i),*q=p+68*i;if(encode)copy(q,d,68);else copy(d,q,68);for(j=0;j<sizeof voff;j++)scalar(d+voff[j],q+voff[j],4,encode);}p+=69632;
 for(i=0;i<26;i++)actorCodec(i,p+812*i,encode);p+=21112;
 if(encode)copy(p,feedbackBank.data,32);else copy(feedbackBank.data,p,32);scalar(&feedbackBank.data[0].feedback.doubledSpeed,p,4,encode);p+=32;
 if(encode)copy(p,marks,64);else copy(marks,p,64);p+=64;if(p!=w+WIRE_BYTES)error=3;
}
static void initGuard(u8*b,u8*a){u32 i;for(i=0;i<16;i++)b[i]=a[i]=(u8)(0xA5+i*7);}
static u32 guard(const u8*b,const u8*a){u32 i;for(i=0;i<16;i++)if(b[i]!=(u8)(0xA5+i*7)||a[i]!=(u8)(0xA5+i*7))return 0;return 1;}
#define INIT_GUARD(B) initGuard((B).before,(B).after)
#define CHECK_GUARD(B) guard((B).before,(B).after)
static void initCanaries(void){INIT_GUARD(cbfd_globals_bank);INIT_GUARD(cbfd_actors_bank);INIT_GUARD(cbfd_probe_bank);INIT_GUARD(valueBank);INIT_GUARD(descriptorBank);INIT_GUARD(gateBank);INIT_GUARD(feedbackBank);}
static u32 canaries(void){return CHECK_GUARD(cbfd_globals_bank)&&CHECK_GUARD(cbfd_actors_bank)&&CHECK_GUARD(cbfd_probe_bank)&&CHECK_GUARD(valueBank)&&CHECK_GUARD(descriptorBank)&&CHECK_GUARD(gateBank)&&CHECK_GUARD(feedbackBank);}
static u32 provider(u32 t,u32 n,const u32*a){
 u32 i,sum=0,g=arg(ARG_GROUP),mode=arg(ARG_MUTATION);const u8*e=expectedCalls+CALL_BYTES*ordinal;u8 image[812];struct127*actor=activeActor();
 if(ordinal>=callCount){error=4;return 0;}if(be(e)!=t||be(e+4)!=n)error=4;for(i=0;i<n;i++){if(be(e+8+4*i)!=a[i])error=4;sum+=a[i];}
 actorCodec(arg(ARG_SEED)%26u,image,1);if(e[64]!=ACTOR_PROBE_SLOT_49D30||!same(image,e+65,812))error=4;ordinal++;
 if(t==0x15062BDCu&&mode==4){actor->x_position=-42.25f;actor->y_position=-12.5f;actor->z_position=64.75f;}
 if(t==0x1506160Cu&&mode==5){actor->x_position=3.25f;actor->y_position=7.5f;actor->z_position=-11.75f;}
 if(mode==6&&ordinal==1){D_800C3958[g]=(u8*)&valueBank.data[(1-g)*512+128];D_800C35F0[g]=(u8*)&descriptorBank.data[(1-g)*256];}
 if(mode==7&&t==0x15083E90u){SequenceAppliedValues49D30*v=(SequenceAppliedValues49D30*)D_800C3958[g];v->verticalOffset=101.25f;v->parameter34=83.75f;}
 putbe(marks+4*(ordinal%16),t^sum^ordinal);
 if(t==0x15083E90u)return arg(ARG_LOOKUP)==0?0:arg(ARG_LOOKUP)==1?actorGuest():0x800CC2D0u+((arg(ARG_SEED)+1)%26u)*812u;
 return 0x9ABCDEF0u;
}
__attribute__((noinline,noclone)) f32 sqrtf(f32 v){f32 out;__asm__("sqrtss %1,%0":"=x"(out):"x"(v));return out;}
__attribute__((noinline,noclone)) u8*func_15083E90(u8 id){u32 a[1]={id},v=provider(0x15083E90u,1,a);return v?(u8*)&D_800CC2D0[(v-0x800CC2D0u)/812u]:0;}
__attribute__((noinline,noclone)) void func_15062BDC(struct127*p,f32 x,f32 y){u32 a[3]={guestPointer(p),fword(x),fword(y)};(void)provider(0x15062BDCu,3,a);}
__attribute__((noinline,noclone)) void func_1506160C(struct127*p,u8 command,u8 first,u8 second,u8 slot){u32 a[5]={guestPointer(p),command,first,second,slot};(void)provider(0x1506160Cu,5,a);}
__attribute__((noinline,noclone)) void func_1510E950(s32 p0,s32 p1,s32 zero2,s32 ph,s32 pw,s32 p4,s32 p5,f32 x,f32 y,f32 z,f32 y2,u16 flags,s32 owner,f32 sentinel,f32 lastY,s32 zero15){
 u32 a[14]={guestPointer((void*)(u32)p0),guestPointer((void*)(u32)p1),privateHeight((void*)(u32)ph),guestPointer((void*)(u32)pw),guestPointer((void*)(u32)p4),guestPointer((void*)(u32)p5),fword(x),fword(y),fword(z),fword(y2),flags,guestPointer((void*)(u32)owner),fword(sentinel),fword(lastY)};
 static const f32 heights[]={-10000.0f,-40.0f,0.0f,42.75f},water[]={-10000.0f,-100.0f,-20.0f,100000.0f};u32 mode=arg(ARG_MUTATION),pattern=arg(ARG_PATTERN)%4;
 if(zero2||zero15)error=4;(void)provider(0x1510E7A4u,14,a);
 setword((void*)(u32)p0,0x12345678u);setword((void*)(u32)p1,fword(1.25f));setword((void*)(u32)ph,fword(heights[pattern]));setword((void*)(u32)pw,fword(water[pattern]));setword((void*)(u32)p4,0x89ABCDEFu);sethalf((void*)(u32)p5,0xCAFEu);
 if(mode==1||mode==2)activeActor()->y_position=mode==1?-19.25f:-200.0f;if(mode==3)D_800C363A[arg(ARG_GROUP)]=0;
}
void cbfd_channel_continue(void*p,s32 group,s32 index){if(guestPointer(p)!=(arg(ARG_EXPECTED)?actorGuest():0)||U32(group)!=arg(ARG_GROUP)||U32(index)!=arg(ARG_INDEX))error=4;continuations++;}
__attribute__((used,externally_visible)) int cbfd_native_run(void){
 const u8*p=cbfd_vector_start;u32 count=0,kind,head=8+CASE_FIELDS*4;for(;p<cbfd_vector_end;p+=be(p)){
  u32 size=be(p);if(size<head+2*WIRE_BYTES||p+size>cbfd_vector_end)return 2;
  for(kind=0;kind<3;kind++){
   void*actor;current=p;error=ordinal=continuations=0;heightObject=0;callCount=be(p+4+CASE_FIELDS*4);expectedCalls=p+head+2*WIRE_BYTES;if(size!=head+2*WIRE_BYTES+CALL_BYTES*callCount)return 2;
   initCanaries();codec((u8*)(p+head),0);codec(encoded,1);if(error||!same(encoded,p+head,WIRE_BYTES)||!canaries())return 3;
   actor=arg(ARG_EXPECTED)?activeActor():0;if(kind)cbfd_channel_caller(actor,(s32)arg(ARG_GROUP),(s32)arg(ARG_INDEX),(s32)(kind==2));else func_1502178C(actor,(s32)arg(ARG_GROUP),(s32)arg(ARG_INDEX));
   codec(encoded,1);if(error||ordinal!=callCount||continuations!=(kind?1u:0u))return 4;if(!same(encoded,p+head+WIRE_BYTES,WIRE_BYTES)||!canaries())return 5;
  }count++;
 }return count==VECTOR_COUNT&&p==cbfd_vector_end?0:2;
}
__asm__(".text\n.globl _start\n.type _start,@function\n_start:\nandl $-16,%esp\ncall cbfd_native_run\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n.size _start,.-_start\n");
'''.replace('U32(group)','((u32)group)').replace('U32(index)','((u32)index)')
def main():
    dest=O/'native-v41.json';assert not dest.exists();count=make_vectors();source=(O/(ROOT_LABEL+'.c')).read_text();root=body(source,FN);defs=[]
    for name in('SequenceAppliedValues49D30','SequenceApplyDescriptor49D30','SequenceMotionFeedback49D30'):
        ms=re.findall(r'typedef struct\s*\{[^}]*\}\s*'+name+r';',source);assert len(ms)==1;defs.append(ms[0])
    header='#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\n'+''.join(defs)+HEADER
    (O/'native-sdk-v41.h').write_text(header);rootfile=O/'native-root-v41.c';rootfile.write_text('#include "native-sdk-v41.h"\n'+root.replace('void '+FN,'__attribute__((noinline,noclone)) void '+FN,1))
    caller=O/'native-caller-v41.c';caller.write_text('#include "native-sdk-v41.h"\n__attribute__((noinline,noclone)) void cbfd_channel_caller(void*actor,s32 group,s32 index,s32 indirect){void(*selected)(void*,s32,s32)=func_1502178C;if(indirect)selected(actor,group,index);else func_1502178C(actor,group,index);cbfd_channel_continue(actor,group,index);}\n')
    wrapper=O/'native-wrapper-v41.c';wrapper.write_text('#include "native-sdk-v41.h"\n'+body((B/'conker/src/game/generated_13BB20.c').read_text(),'func_1510E7A4'))
    indices='\n'.join('#define ARG_'+k.upper()+' '+str(i)for i,k in enumerate(Case().__dict__))+'\n#define CASE_FIELDS '+str(len(Case().__dict__))+'\n#define VECTOR_COUNT '+str(count)+'\n#define GUEST_STACK '+hex(STACK)+'u\n'
    driver=O/'native-driver-v41.c';driver.write_text(indices+DRIVER.replace('VECTOR_PATH',(O/'native-vectors-v41.bin').relative_to(R).as_posix()))
    profiles={};controls=[];saved={}
    for label,opt,lto in(('O0','-O0',False),('O2','-O2',True),('O3','-O3',True)):
        flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns']+(['-flto','-Werror=lto-type-mismatch']if lto else[]);objects=[]
        for part,path in(('root',rootfile),('caller',caller),('wrapper',wrapper),('driver',driver)):
            obj=O/('native-v41-'+label+'-'+part+'.o');quiet(flags+['-c',str(path),'-o',str(obj)],'native-v41-'+label+'-'+part);objects.append(obj)
        exe=O/('native-v41-'+label);quiet(flags+list(map(str,objects))+['-o',str(exe)],'native-v41-'+label+'-link');q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==0,(label,q.returncode)
        profiles[label]=dict(passed=True,exit=0,translation_units=4,calls=3*count,exe_SHA256=sha(exe));saved[label]=(flags,objects)
    mutations={
      'enabled-gate':('D_800C35EA[group] != 1','D_800C35EA[group] == 1'),
      'descriptor-kind':('.kind != 2','.kind != 3'),
      'speed-double':('distance + distance','distance'),
      'water-clear':('actor->unkB2 = 0;','actor->unkB2 = 1;'),
      'scale':('* 0.01f','* 0.02f'),
      'heading-bias':('- 0x4000U','- 0x3FFFU'),
      'intensity-clamp':('255.0f','254.0f'),
      'completion':('D_800C3638 = 1;','D_800C3638 = 2;'),
      'captured-limit':('cursor < limit','cursor < limit && cursor < D_800C363A[group]'),
    }
    flags,objects=saved['O2']
    for name,(old,new)in mutations.items():
        assert old in root,name;bad=O/('native-v41-bad-'+name+'.c');bad.write_text('#include "native-sdk-v41.h"\n'+root.replace(old,new).replace('void '+FN,'__attribute__((noinline,noclone)) void '+FN,1));obj=bad.with_suffix('.o');quiet(flags+['-c',str(bad),'-o',str(obj)],'native-v41-bad-'+name+'-compile');exe=O/('native-v41-bad-'+name);quiet(flags+[str(obj),*map(str,objects[1:]),'-o',str(exe)],'native-v41-bad-'+name+'-link');q=subprocess.run([str(exe)],capture_output=True);assert q.returncode in(4,5),(name,'Control must fail with defined mismatch code',q.returncode);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,vectors=count,total_calls=9*count,profiles=profiles,effective_defined_C_controls=controls,actual_SDK32_root_caller_original_collision_wrapper_driver_translation_units=4,explicit_big_endian_scalar_and_pointer_codec=True,all98040_public_bytes_and_all_actor_call_snapshots_compared=True,true26_element_actor_array_and_typed_feedback_object=True,first_byte_word_view_preserves_other_bytes_without_numeric_swap=True,actual_contiguous_global_and_typed_bank_canaries=True,private_height_object_distinct_aligned_and_stable_per_invocation=True,literal_MIPS_private_home_qualified_separately=True,strict_aliasing_UBSan_traps_and_fatal_LTO_type_mismatch=True,no_output_or_NaN_masks=True,full_providers_hardware_gameplay_or_native_physical_guest_stack_addresses_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
