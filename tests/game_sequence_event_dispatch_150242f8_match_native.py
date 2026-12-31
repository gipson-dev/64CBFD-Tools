"""SDK32 root, typed caller, actual queue helpers and full callback-state vectors."""
from tools.tests.game_sequence_event_dispatch_150242f8_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import body
import re
HEADER=r'''
typedef struct {
 u8 beforeB0[0xB0];s32 current[2],previous[2];u8 done[2],beforeD8[0x16];u16*counts[2];
 u8 beforeEA[0xA],enabled[2],before138[0x4C],busy,pad139,channels[2],before188[0x4C];
 SequenceSearchRecord50D80*streams[2][30];u8 before78C[0x514],inhibit,before79A[0xD];
 u16 capacity;u8 before850[0xB4];Struct15024130*queue;u8 tail[0x3AC];
} EventGlobals20;
typedef struct{u8 before[16];EventGlobals20 data;u8 after[16];} GlobalBank20;
typedef struct{u8 before[16];SequenceSearchRecord50D80 data[60][32];u8 after[16];} EventBank20;
typedef struct{u8 before[16];Struct15024130 data[2][512];u8 after[16];} QueueBank20;
typedef struct{u8 before[16];u16 data[2][30];u8 after[16];} CountBank20;
extern GlobalBank20 globalBank;extern EventBank20 eventBank;extern QueueBank20 queueBank;extern CountBank20 countBank;
#define D_800C35B0 (globalBank.data.current)
#define D_800C35B8 (globalBank.data.previous)
#define D_800C35C0 (globalBank.data.done)
#define D_800C35D8 (globalBank.data.counts)
#define D_800C35EA (globalBank.data.enabled)
#define D_800C3638 (globalBank.data.busy)
#define D_800C363A (globalBank.data.channels)
#define D_800C3688 (globalBank.data.streams)
#define D_800C3C8C (globalBank.data.inhibit)
#define D_800C3C9A (globalBank.data.capacity)
#define D_800C3D50 (globalBank.data.queue)
void func_150242F8(s32,s32);
void func_15024130(s32,s32);
void func_150241B4(Struct15024130*,s32*,s32,s32,s32,s32,s32);
s32 func_1502A8A0(s32,s32,s32,s32,s32);
void cbfd_event_caller(s32,s32,s32);
void cbfd_insert_bridge(Struct15024130*,s32*,s32,s32,s32,s32,s32);
void cbfd_flush_bridge(s32,s32);
_Static_assert(sizeof(void*)==4&&sizeof(SequenceSearchRecord50D80)==8&&sizeof(Struct15024130)==12,"Actual SDK32 event/queue views");
_Static_assert(sizeof(EventGlobals20)==3072&&offsetof(EventGlobals20,current)==0xB0&&offsetof(EventGlobals20,previous)==0xB8&&offsetof(EventGlobals20,done)==0xC0,"Clock bank offsets");
_Static_assert(offsetof(EventGlobals20,counts)==0xD8&&offsetof(EventGlobals20,enabled)==0xEA&&offsetof(EventGlobals20,busy)==0x138&&offsetof(EventGlobals20,channels)==0x13A,"Gate/count bank offsets");
_Static_assert(offsetof(EventGlobals20,streams)==0x188&&offsetof(EventGlobals20,inhibit)==0x78C&&offsetof(EventGlobals20,capacity)==0x79A&&offsetof(EventGlobals20,queue)==0x850,"Table and queue bank offsets");
_Static_assert(sizeof(EventBank20)==15392&&sizeof(QueueBank20)==12320&&sizeof(CountBank20)==152,"Contiguous typed bank canaries");
_Static_assert(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__,"Explicit i386 codec");
'''
DRIVER=r'''
#include "native-sdk-v20.h"
#define WIRE_BYTES 30952u
extern const u8 cbfd_vector_start[],cbfd_vector_end[];
__asm__(".section .rodata\n.globl cbfd_vector_start\ncbfd_vector_start:\n.incbin \"VECTOR_PATH\"\n.globl cbfd_vector_end\ncbfd_vector_end:\n.text\n");
GlobalBank20 globalBank;EventBank20 eventBank;QueueBank20 queueBank;CountBank20 countBank;
static u8 marker[16],encoded[WIRE_BYTES];static const u8*current,*expectedCalls,*expectedSnapshots;
static u32 error,callIndex,dispatchIndex;static s32*activeCount;
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static u32 same(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 0;return 1;}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void putbe(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static u32 hostword(const void*p){const u8*b=p;return b[0]|((u32)b[1]<<8)|((u32)b[2]<<16)|((u32)b[3]<<24);}
static void setword(void*p,u32 v){u8*b=p;b[0]=v;b[1]=v>>8;b[2]=v>>16;b[3]=v>>24;}
static void scalar(void*d,u8*w,u32 n,u32 encode){u8*p=d;if(encode){if(n==4)putbe(w,hostword(p));else{w[0]=p[1];w[1]=p[0];}}else if(n==4)setword(p,be(w));else{p[0]=w[1];p[1]=w[0];}}
static void raw(void*d,u8*w,u32 n,u32 encode){if(encode)copy(w,d,n);else copy(d,w,n);}
static u32 guestEvent(const void*p){u32 v=(u32)p,b=(u32)eventBank.data;if(v>=b&&v<b+15360u&&!((v-b)&7u))return 0x200000u+v-b;error=3;return 0;}
static SequenceSearchRecord50D80*eventPointer(u32 v){u32 off;if(v<0x200000u||v>=0x203C00u||(v&7u)){error=3;return eventBank.data[0];}off=v-0x200000u;return&eventBank.data[off/256u][(off%256u)/8u];}
static u32 guestQueue(const Struct15024130*p){if(p==queueBank.data[0])return 0x300000u;if(p==queueBank.data[1])return 0x301800u;error=3;return 0;}
static Struct15024130*queuePointer(u32 v){if(v==0x300000u)return queueBank.data[0];if(v==0x301800u)return queueBank.data[1];error=3;return queueBank.data[0];}
static void codec(u8*w,u32 encode){
 u8*p=w;u32 g,j,k;raw(&globalBank.data,p,3072,encode);
 for(g=0;g<2;g++){
  scalar(D_800C35B0+g,p+0xB0+4*g,4,encode);scalar(D_800C35B8+g,p+0xB8+4*g,4,encode);
  if(encode){if(D_800C35D8[g]!=countBank.data[g])error=3;putbe(p+0xD8+4*g,0x400000u+60*g);}
  else{if(be(p+0xD8+4*g)!=0x400000u+60*g)error=3;D_800C35D8[g]=countBank.data[g];}
  for(j=0;j<30;j++){
   u8*q=p+0x188+120*g+4*j;
   if(encode)putbe(q,D_800C3688[g][j]?guestEvent(D_800C3688[g][j]):0);
   else{u32 v=be(q);D_800C3688[g][j]=v?eventPointer(v):0;}
  }
 }
 scalar(&D_800C3C9A,p+0x79A,2,encode);
 if(encode)putbe(p+0x850,guestQueue(D_800C3D50));else D_800C3D50=queuePointer(be(p+0x850));p+=3072;
 raw(&eventBank,p,15392,encode);
 for(j=0;j<60;j++)for(k=0;k<32;k++){
  SequenceSearchRecord50D80*e=&eventBank.data[j][k];u8*q=p+16+256*j+8*k;scalar(&e->value,q+2,2,encode);scalar(&e->mode,q+6,2,encode);
 }p+=15392;
 raw(&queueBank,p,12320,encode);
 for(g=0;g<2;g++)for(j=0;j<512;j++){
  Struct15024130*e=&queueBank.data[g][j];u8*q=p+16+6144*g+12*j;
  if(encode)putbe(q,guestEvent((const void*)(u32)e->unk0));else e->unk0=(s32)(u32)eventPointer(be(q));
  scalar(&e->unk4,q+4,4,encode);scalar(&e->unkA,q+10,2,encode);
 }p+=12320;
 raw(&countBank,p,152,encode);for(g=0;g<2;g++)for(j=0;j<30;j++)scalar(&countBank.data[g][j],p+16+60*g+2*j,2,encode);p+=152;
 raw(marker,p,16,encode);p+=16;if(p!=w+WIRE_BYTES)error=3;
}
static void initCanaries(void){u32 i;for(i=0;i<16;i++)globalBank.before[i]=globalBank.after[i]=(u8)(0xA5+i*7);}
static u32 canaries(void){u32 i;for(i=0;i<16;i++)if(globalBank.before[i]!=(u8)(0xA5+i*7)||globalBank.after[i]!=(u8)(0xA5+i*7))return 0;return 1;}
static void record(u32 target,u32 n,const u32*a){
 u32 i;const u8*p;
 if(callIndex>=be(current+24)){error=4;return;}
 p=expectedCalls+36*callIndex++;if(be(p)!=target||be(p+4)!=n){error=4;return;}
 for(i=0;i<7;i++)if(be(p+8+4*i)!=(i<n?a[i]:0))error=4;
}
__attribute__((noinline,noclone)) void cbfd_insert_bridge(Struct15024130*entries,s32*count,s32 value,s32 channel,s32 index,s32 priority,s32 group){
 u32 a[7];if(activeCount&&activeCount!=count)error=4;if(!activeCount){activeCount=count;if(*count!=0)error=4;}
 a[0]=guestQueue(entries);a[1]=COUNT_BASE+be(current+20)-16u;a[2]=guestEvent((const void*)(u32)value);a[3]=channel;a[4]=index;a[5]=priority;a[6]=group;record(0x150241B4u,7,a);
 func_150241B4(entries,count,value,channel,index,priority,group);
}
__attribute__((noinline,noclone)) void cbfd_flush_bridge(s32 count,s32 group){u32 a[2];a[0]=count;a[1]=group;record(0x15024130u,2,a);func_15024130(count,group);}
__attribute__((noinline,noclone)) s32 func_1502A8A0(s32 value,s32 channel,s32 parameter,s32 priority,s32 group){
 u32 a[5],g=be(current+8),mutation=be(current+16);a[0]=guestEvent((const void*)(u32)value);a[1]=channel;a[2]=parameter;a[3]=priority;a[4]=group;record(0x1502A8A0u,5,a);
 if(dispatchIndex>=be(current+28)){error=4;return(s32)0xDEADBEEFu;}
 codec(encoded,1);if(error||!canaries()||!same(encoded,expectedSnapshots+WIRE_BYTES*dispatchIndex,WIRE_BYTES))error=5;dispatchIndex++;
 putbe(marker,0x13570000u+dispatchIndex);
 if(mutation==1)D_800C35B0[g]=(s32)0x80000000u;
 else if(mutation==2)D_800C363A[g]=0;
 else if(mutation==3){D_800C3688[g][0]=&eventBank.data[g*30][1];countBank.data[g][0]=7;}
 else if(mutation==4){D_800C3D50=queueBank.data[1];D_800C3C9A=1;}
 else if(mutation==5){SequenceSearchRecord50D80*e=&eventBank.data[g*30][5];e->tag=0;e->delta=0;e->value=-32768;}
 else if(mutation==6)D_800C35B8[g]=0x7FFFFFFF;
 else if(mutation==7)D_800C3C9A=0;
 return(s32)0xDEADBEEFu;
}
__attribute__((used,externally_visible)) int cbfd_native_run(void){
 const u8*p=cbfd_vector_start;u32 count=0,kind;
 for(;p<cbfd_vector_end;p+=be(p)){
  u32 bytes,calls=be(p+24),dispatches=be(p+28);const u8*initial=p+32+36*calls;const u8*expected=initial+WIRE_BYTES;
  bytes=32+36*calls+(2+dispatches)*WIRE_BYTES;if(be(p)!=bytes||p+bytes>cbfd_vector_end)return 2;
  for(kind=0;kind<3;kind++){
   current=p;error=callIndex=dispatchIndex=0;activeCount=0;expectedCalls=p+32;expectedSnapshots=expected+WIRE_BYTES;initCanaries();codec((u8*)initial,0);codec(encoded,1);
   if(error||!canaries()||!same(encoded,initial,WIRE_BYTES))return 3;
   if(kind)cbfd_event_caller((s32)be(p+12),(s32)be(p+8),kind==2);else func_150242F8((s32)be(p+12),(s32)be(p+8));
   if(error)return(int)error;if(callIndex!=calls||dispatchIndex!=dispatches)return 4;
   codec(encoded,1);if(error||!canaries()||!same(encoded,expected,WIRE_BYTES))return 5;
  }count++;
 }return count==VECTOR_COUNT&&p==cbfd_vector_end?0:2;
}
__asm__(".text\n.globl _start\n.type _start,@function\n_start:\nandl $-16,%esp\ncall cbfd_native_run\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n.size _start,.-_start\n");
'''
def quiet(cmd,label):
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);p=O/(label+'.log');p.write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,(q.stdout+q.stderr)[-6000:])
def vectors():
    # Safe first witnesses make every mutant fail before high channel bytes.
    rows=[Case(channels=1),Case(channels=1,pass_=1,capacity=20),Case(channels=1,pattern=1,start=32700,current=33300,previous=32600,capacity=20),Case(channels=1,pattern=1,start=32700,current=33300,previous=32600,capacity=20,pass_=1),Case(channels=1,current=10,previous=0),Case(channels=1,pass_=65536),Case(channels=1,capacity=1,mutation=1),Case(channels=1,start=-32768,current=-1,previous=-2147483648,pattern=2)]
    rows +=[replace(c,phase=0)for c in cases()if c.seed%3==0 and c.channels<=3]
    rows +=[Case(channels=n,pass_=p,capacity=1,mutation=2,group=g)for n,p,g in itertools.product((128,255),(0,1),(0,1))]
    truth=struct.unpack('>197I',(O/'original-target.bin').read_bytes());data=bytearray();dispatches=0
    for c in rows:
        initial=fixture(c);m=compare(truth,c);n=len(m.calls);d=len(m.dispatch_observations);payload=struct.pack('>7I',c.seed,c.group,U(c.pass_),c.mutation,c.phase,n,d)
        for target,args in m.calls:payload+=struct.pack('>9I',target,len(args),*args,*([0]*(7-len(args))))
        payload+=wire(initial)+wire(m.memory)+b''.join(w for _,w in m.dispatch_observations);data+=struct.pack('>I',len(payload)+4)+payload;dispatches+=d
    p=O/'native-vectors-v20.bin';assert not p.exists();p.write_bytes(data);row=dict(passed=True,cases=len(rows),vector_bytes=len(data),vector_SHA256=sha(p),command_boundary_snapshots=dispatches,all30952_public_bytes_and_every_7_2_5_word_helper_argument_checked=True,actual197_word_original_root_and114_helper_words_executed=True,source_installed=False,new_matching_credit=0);(O/'vectors-v20.json').write_text(json.dumps(row,indent=2)+'\n');return len(rows)
def main():
    dest=O/'native-v20.json';assert not dest.exists();count=vectors();source=(O/'candidate-final-v24.c').read_text();defs=[]
    for name in('Struct15024130','SequenceSearchRecord50D80'):
        matches=re.findall(r'typedef struct\s*\{[^}]*\}\s*'+name+r';',source);assert len(matches)==1;defs.append(matches[0])
    # The current flush helper indexes the queue through this array typedef.
    # Earlier source snapshots indexed the pointer directly.
    if 'DispatchTable15024130' in source:
        table = re.findall(r'typedef\s+Struct15024130\s+DispatchTable15024130\[\];', source)
        assert len(table) == 1
        defs.append(table[0])
    (O/'native-sdk-v20.h').write_text('#include <ultra64.h>\n#include <stddef.h>\n'+''.join(defs)+HEADER)
    root=body(source,FN).replace('func_150241B4(','cbfd_insert_bridge(').replace('func_15024130(','cbfd_flush_bridge(')
    rootfile=O/'native-root-v20.c';rootfile.write_text('#include "native-sdk-v20.h"\n'+root.replace('void '+FN,'__attribute__((noinline,noclone)) void '+FN,1))
    helperfile=O/'native-helpers-v20.c';helperfile.write_text('#include "native-sdk-v20.h"\n'+body(source,'func_15024130').replace('void func_15024130','__attribute__((noinline,noclone)) void func_15024130',1)+'\n'+body(source,'func_150241B4').replace('func_15024130(','cbfd_flush_bridge(').replace('void func_150241B4','__attribute__((noinline,noclone)) void func_150241B4',1))
    caller=O/'native-caller-v20.c';caller.write_text('#include "native-sdk-v20.h"\n__attribute__((noinline,noclone)) void cbfd_event_caller(s32 pass,s32 group,s32 indirect){void(*volatile selected)(s32,s32)=func_150242F8;if(indirect)selected(pass,group);else func_150242F8(pass,group);}\n')
    driver=O/'native-driver-v20.c';driver.write_text('#define VECTOR_COUNT '+str(count)+'\n'+DRIVER.replace('VECTOR_PATH',(O/'native-vectors-v20.bin').relative_to(R).as_posix()).replace('COUNT_BASE',hex(STACK)+'u'));profiles={};saved={}
    for label,opt,lto in(('O0','-O0',False),('O2','-O2',True),('O3','-O3',True)):
        flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns']+(['-flto','-Werror=lto-type-mismatch']if lto else[]);objects=[]
        for part,path in(('root',rootfile),('helpers',helperfile),('caller',caller),('driver',driver)):
            obj=O/('native-v20-'+label+'-'+part+'.o');quiet(flags+['-c',str(path),'-o',str(obj)],'native-v20-'+label+'-'+part);objects.append(obj)
        exe=O/('native-v20-'+label);quiet(flags+list(map(str,objects))+['-o',str(exe)],'native-v20-'+label+'-link');q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==0,(label,q.returncode);profiles[label]=dict(passed=True,exit=0,translation_units=4,root_calls=3*count,exe_SHA256=sha(exe));saved[label]=(flags,objects)
    mutations={'opcode-filter':root.replace('0x11','0x10'),'word-time-narrowed':root.replace('time = (s32)((u32)time + indexOrDelta);','time = (s16)((u32)time + indexOrDelta);'),'unsigned-start-time':root.replace('time = base->value;','time = (u16)base->value;'),'current-boundary':root.replace('now >= time','now > time'),'previous-boundary':root.replace('D_800C35B8[group] < time','D_800C35B8[group] <= time'),'wrong-event-index':root.replace('channel, indexOrDelta, time, group','channel, indexOrDelta + 1, time, group'),'narrowed-pass':root.replace('pass == 0','(s16)pass == 0').replace('pass == 1','(s16)pass == 1'),'signed-delta':root.replace('event->delta','(s8)event->delta'),'signed-channel-count':root.replace('D_800C363A[group]','(s8)D_800C363A[group]')}
    needle='now = D_800C35B0[group];';at=root.rfind(needle);assert at>=0;mutations['clock-not-reloaded']=root[:at]+'/* Keep the earlier clock snapshot. */'+root[at+len(needle):]
    controls=[];flags,objects=saved['O2']
    for name,badroot in mutations.items():
        assert badroot!=root,name;p=O/('native-v20-bad-'+name+'.c');p.write_text('#include "native-sdk-v20.h"\n'+badroot.replace('void '+FN,'__attribute__((noinline,noclone)) void '+FN,1));obj=p.with_suffix('.o');quiet(flags+['-c',str(p),'-o',str(obj)],'native-v20-bad-'+name+'-compile');exe=O/('native-v20-bad-'+name);quiet(flags+[str(obj),*map(str,objects[1:]),'-o',str(exe)],'native-v20-bad-'+name+'-link');q=subprocess.run([str(exe)],capture_output=True);assert q.returncode in(4,5),(name,'defined control must return a mismatch',q.returncode);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,vectors=count,total_root_calls=9*count,profiles=profiles,actual_SDK32_root_helpers_caller_driver_translation_units=4,both_actual_helper_C_bodies_separate_TU=True,typed_bridges_preserve_all_helper_APIs_and_record_order=True,private_count_pointer_identity_lifetime_checked_logical_address_codec=True,all30952_bytes_every_helper_argument_and_command_boundary_snapshot_checked=True,real32_element_event_rows_and512_record_queues=True,high_channel_paths_shrink_before_out_of_row_access=True,strict_aliasing_UBSan_traps_fatal_LTO_type_mismatch=True,effective_defined_C_controls=controls,no_output_masks=True,physical_guest_private_stack_or_hardware_not_claimed=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
