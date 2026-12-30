"""SDK32 C with real packet aliases, full byte codecs and literal original vectors."""
from tools.tests.game_sequence_apply_15020ec4_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import body
import re
def quiet(cmd,label):
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);p=O/(label+'.log');p.write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,(q.stdout+q.stderr)[-5000:])
def make_vectors():
    truth,_=roots();rows=[c for c in cases()if c.seed%7==0 or c.special or c.null_lookup and c.kind==1];data=bytearray();stream=hashlib.sha256()
    for c in rows:
        initial=fixture(c);m=compare(c,truth);payload=bytearray(struct.pack('>%dI'%(len(c.__dict__)+1),*(v&0xFFFFFFFF for v in c.__dict__.values()),len(m.calls)))
        payload+=wire(initial)+wire(m.memory);stream.update(wire(m.memory))
        for (t,args),(_,snapshot)in zip(m.calls,m.observations):payload+=struct.pack('>8I',t,len(args),*(list(args)+[0]*(6-len(args))))+snapshot.ljust(56,b'\0')
        data+=struct.pack('>I',len(payload)+4)+payload
    p=O/'native-vectors-v25.bin';assert not p.exists();p.write_bytes(data)
    row=dict(passed=True,cases=len(rows),vector_bytes=len(data),vector_SHA256=sha(p),logical_stream_SHA256=stream.hexdigest(),full_initial_and_expected_wire_bytes_per_case=2*sum(n for _,n in REGIONS),literal_original_guest_outputs_and_call_packet_snapshots=True,source_installed=False,new_matching_credit=0)
    (O/'vectors-v25.json').write_text(json.dumps(row,indent=2)+'\n');return len(rows)
HEADER=r'''
typedef union {SequenceCameraSetup49D30 packet;struct{u8 before[56],busy,pad39,count[2],tail[36];}control;} CameraAliasBlock;
typedef struct {
 u8 preB0[176];s32 context[2];u8 preC8[16];u16 *gateA[2],*gateB[2];u8 preEA[18],enabled[2],preF0[4];u8 *descriptors[2];u8 cached,pre100[7];
 CameraAliasBlock camera;u8 pre171[17],disabled,pre458[742];u8 *values[2];u8 tail[928];
} ChannelGlobals;
typedef struct{u8 before[16];ChannelGlobals data;u8 after[16];}ChannelGlobalsBank;
extern ChannelGlobalsBank cbfd_global_bank;
#define cbfd_globals (cbfd_global_bank.data)
extern struct108 *D_800DBFF0;
#define D_800C35B0 (cbfd_globals.context)
#define D_800C35C8 (cbfd_globals.gateA)
#define D_800C35D0 (cbfd_globals.gateB)
#define D_800C35EA (cbfd_globals.enabled)
#define D_800C35F0 (cbfd_globals.descriptors)
#define D_800C35F8 (cbfd_globals.cached)
#define D_800C3600 (cbfd_globals.camera.packet)
#define D_800C3620 (cbfd_globals.camera.packet.zero20)
#define D_800C3624 (cbfd_globals.camera.packet.angle24)
#define D_800C3628 (cbfd_globals.camera.packet.heading28)
#define D_800C3638 (cbfd_globals.camera.control.busy)
#define D_800C363A (cbfd_globals.camera.control.count)
#define D_800C3671 (cbfd_globals.disabled)
#define D_800C3958 (cbfd_globals.values)
void func_15020EC4(s32);s32 func_15023264(s32,s32);void func_1512D560(u8*,s32,void*);s32 func_15128CB0(u8*);
u8 *func_15083E90(u8);u8 *func_151149AC(u8);s32 func_1502178C(struct127*,s32,s32);void func_1517D5FC(s16,s16,s16,s32,s32,s32);
void cbfd_channel_caller(s32,s32);void cbfd_channel_continue(s32);
_Static_assert(sizeof(void*)==4&&sizeof(struct127)==0x32C&&sizeof(struct108)==0x9A0,"SDK32 actual actors/camera");
_Static_assert(sizeof(CameraAliasBlock)==96&&sizeof(ChannelGlobals)==2048,"Actual alias block extents");
_Static_assert(offsetof(ChannelGlobals,context)==0xB0&&offsetof(ChannelGlobals,gateA)==0xC8&&offsetof(ChannelGlobals,gateB)==0xD0,"Global gate offsets");
_Static_assert(offsetof(ChannelGlobals,enabled)==0xEA&&offsetof(ChannelGlobals,descriptors)==0xF0&&offsetof(ChannelGlobals,cached)==0xF8,"Global descriptor offsets");
_Static_assert(offsetof(ChannelGlobals,camera)==0x100&&offsetof(ChannelGlobals,disabled)==0x171&&offsetof(ChannelGlobals,values)==0x458,"Global packet and value offsets");
_Static_assert(offsetof(CameraAliasBlock,control.busy)==56&&offsetof(CameraAliasBlock,control.count)==58,"Gate/count overlap packet's retained tail");
_Static_assert(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__,"Explicit i386 codec");
'''
DRIVER=r'''
#include "native-sdk-v25.h"
#define WIRE_BYTES 87612u
extern const u8 cbfd_vector_start[],cbfd_vector_end[];
__asm__(".section .rodata\n.globl cbfd_vector_start\ncbfd_vector_start:\n.incbin \"VECTOR_PATH\"\n.globl cbfd_vector_end\ncbfd_vector_end:\n.text\n");
ChannelGlobalsBank cbfd_global_bank;
struct108 *D_800DBFF0;
#define GUARDED(NAME,TYPE,COUNT) static struct{u8 before[16];TYPE data[COUNT];u8 after[16];}NAME
GUARDED(valueBank,SequenceAppliedValues49D30,1024);
GUARDED(descriptorBank,SequenceApplyDescriptor49D30,512);
GUARDED(gateABank,u16,2048);GUARDED(gateBBank,u16,2048);
GUARDED(cameraBank,struct108,1);GUARDED(actorBank,struct127,1);
static struct{u8 before[16];SequenceLinkedObject49D30 object;u8 tail[116],after[16];}linkedBank;
static u8 cameraPointerTail[12],literals[32],marks[64],encoded[WIRE_BYTES];
static const u8 *current,*expectedCalls;static u32 error,ordinal,callCount,continuations;
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static u32 same(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 0;return 1;}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void putbe(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static u32 hostword(const void*p){const u8*b=p;return b[0]|((u32)b[1]<<8)|((u32)b[2]<<16)|((u32)b[3]<<24);}
static void setword(void*p,u32 v){u8*b=p;b[0]=v;b[1]=v>>8;b[2]=v>>16;b[3]=v>>24;}
static u32 arg(u32 n){return be(current+4+4*n);}
static void scalar(void*d,u8*w,u32 n,u32 encode){u8*p=d;if(encode){if(n==4)putbe(w,hostword(p));else{w[0]=p[1];w[1]=p[0];}}else if(n==4)setword(p,be(w));else{p[0]=w[1];p[1]=w[0];}}
static u8 *valuePointer(u32 guest){if(guest<0x130000u||guest>=0x141000u||(guest-0x130000u)%68){error=3;return(u8*)valueBank.data;}return(u8*)&valueBank.data[(guest-0x130000u)/68];}
static u8 *descriptorPointer(u32 guest){if(guest<0x124000u||guest>=0x125000u||(guest-0x124000u)%8){error=3;return(u8*)descriptorBank.data;}return(u8*)&descriptorBank.data[(guest-0x124000u)/8];}
static u32 guestPointer(const void*p){
 u32 v=(u32)p;if(v<=1)return v;
 if(v>=(u32)valueBank.data&&v<(u32)(valueBank.data+1024))return 0x130000u+v-(u32)valueBank.data;
 if(v>=(u32)descriptorBank.data&&v<(u32)(descriptorBank.data+512))return 0x124000u+v-(u32)descriptorBank.data;
 if(v>=(u32)gateABank.data&&v<(u32)(gateABank.data+2048))return 0x120000u+v-(u32)gateABank.data;
 if(v>=(u32)gateBBank.data&&v<(u32)(gateBBank.data+2048))return 0x121000u+v-(u32)gateBBank.data;
 if(p==(void*)cameraBank.data)return 0x148000u;if(p==(void*)actorBank.data)return 0x14A000u;if(p==(void*)&linkedBank.object)return 0x14B000u;if(p==(void*)&D_800C3600)return 0x800C3600u;
 error=3;return 0xFFFFFFFFu;
}
static void packet(u8*w,u32 encode){
 static const u8 offsets[]={0,4,8,20,24,28,32,36,40,44,48,52};u32 j;
 if(encode)copy(w,&D_800C3600,96);else copy(&D_800C3600,w,96);
 for(j=0;j<sizeof offsets;j++)scalar((u8*)&D_800C3600+offsets[j],w+offsets[j],4,encode);
}
static void codec(u8*w,u32 encode){
 static const u8 voff[]={0,4,8,12,16,20,24,28,32,52,56,60,64};static const u8 loff[]={0,4,8,44,48,52};u32 i,j;u8*p=w;
 if(encode)copy(p,&cbfd_globals,2048);else copy(&cbfd_globals,p,2048);
 for(i=0;i<2;i++){
  scalar(&cbfd_globals.context[i],p+176+4*i,4,encode);
  if(encode){putbe(p+200+4*i,guestPointer(D_800C35C8[i]));putbe(p+208+4*i,guestPointer(D_800C35D0[i]));putbe(p+240+4*i,guestPointer(D_800C35F0[i]));putbe(p+1112+4*i,guestPointer(D_800C3958[i]));}
  else{u32 a=be(p+200+4*i),b=be(p+208+4*i);if(a<0x120000u||a>=0x121000u||b<0x121000u||b>=0x122000u||(a&1)||(b&1))error=3;D_800C35C8[i]=gateABank.data+(a-0x120000u)/2;D_800C35D0[i]=gateBBank.data+(b-0x121000u)/2;D_800C35F0[i]=descriptorPointer(be(p+240+4*i));D_800C3958[i]=valuePointer(be(p+1112+4*i));}
 }
 packet(p+256,encode);p+=2048;
 if(encode){putbe(p,guestPointer(D_800DBFF0));copy(p+4,cameraPointerTail,12);}else{if(be(p)!=0x148000u)error=3;D_800DBFF0=cameraBank.data;copy(cameraPointerTail,p+4,12);}p+=16;
 if(encode)copy(p,literals,32);else copy(literals,p,32);p+=32;
 for(j=0;j<2;j++){u16*a=j?gateBBank.data:gateABank.data;for(i=0;i<2048;i++)scalar(a+i,p+2*i,2,encode);p+=4096;}
 for(i=0;i<512;i++){SequenceApplyDescriptor49D30*d=descriptorBank.data+i;u8*q=p+8*i;if(encode)copy(q,d,8);else copy(d,q,8);scalar(&d->kind,q,2,encode);scalar(&d->verticalOffset,q+4,2,encode);}p+=4096;
 for(i=0;i<1024;i++){u8*d=(u8*)(valueBank.data+i);u8*q=p+68*i;if(encode)copy(q,d,68);else copy(d,q,68);for(j=0;j<sizeof voff;j++)scalar(d+voff[j],q+voff[j],4,encode);}p+=69632;
 if(encode)copy(p,cameraBank.data,2464);else copy(cameraBank.data,p,2464);scalar(&cameraBank.data[0].unk2C,p+44,4,encode);p+=2464;
 if(encode)copy(p,actorBank.data,812);else copy(actorBank.data,p,812);for(j=20;j<=28;j+=4)scalar((u8*)actorBank.data+j,p+j,4,encode);p+=812;
 if(encode)copy(p,(u8*)&linkedBank+16,256);else copy((u8*)&linkedBank+16,p,256);for(j=0;j<sizeof loff;j++)scalar((u8*)&linkedBank.object+loff[j],p+loff[j],4,encode);for(j=16;j<=20;j+=2)scalar((u8*)&linkedBank.object+j,p+j,2,encode);p+=256;
 if(encode)copy(p,marks,64);else copy(marks,p,64);p+=64;if(p!=w+WIRE_BYTES)error=3;
}
static void initCanaries(void){u32 i;for(i=0;i<16;i++){u8 v=(u8)(0xA5+i*7);cbfd_global_bank.before[i]=cbfd_global_bank.after[i]=valueBank.before[i]=valueBank.after[i]=descriptorBank.before[i]=descriptorBank.after[i]=gateABank.before[i]=gateABank.after[i]=gateBBank.before[i]=gateBBank.after[i]=cameraBank.before[i]=cameraBank.after[i]=actorBank.before[i]=actorBank.after[i]=linkedBank.before[i]=linkedBank.after[i]=v;}}
static u32 canaries(void){u32 i;for(i=0;i<16;i++){u8 v=(u8)(0xA5+i*7);if(cbfd_global_bank.before[i]!=v||cbfd_global_bank.after[i]!=v||valueBank.before[i]!=v||valueBank.after[i]!=v||descriptorBank.before[i]!=v||descriptorBank.after[i]!=v||gateABank.before[i]!=v||gateABank.after[i]!=v||gateBBank.before[i]!=v||gateBBank.after[i]!=v||cameraBank.before[i]!=v||cameraBank.after[i]!=v||actorBank.before[i]!=v||actorBank.after[i]!=v||linkedBank.before[i]!=v||linkedBank.after[i]!=v)return 0;}return 1;}
static u32 provider(u32 t,u32 n,u32 a0,u32 a1,u32 a2,u32 a3,u32 a4,u32 a5){
 u32 a[6]={a0,a1,a2,a3,a4,a5},i,g=arg(ARG_GROUP),mode=arg(ARG_MUTATION),sum=0;const u8*e=expectedCalls+88*ordinal;u8 image[96];
 if(ordinal>=callCount){error=4;return 0;}if(be(e)!=t||be(e+4)!=n)error=4;for(i=0;i<n;i++){if(be(e+8+4*i)!=a[i])error=4;sum+=a[i];}
 if(t==0x1512D560u&&a1==7){packet(image,1);if(!same(image,e+32,56))error=4;}
 ordinal++;
 if(mode==1&&ordinal==1)D_800C363A[g]=0;
 if(mode==2&&ordinal==1){D_800C3958[g]=(u8*)&valueBank.data[(1-g)*512+128];D_800C35F0[g]=(u8*)&descriptorBank.data[(1-g)*256];}
 if(mode==3&&t==0x15128CB0u){D_800C3671=1;valueBank.data[g*512+128].verticalOffset=17.25f;}
 if(mode==4&&(t==0x15083E90u||t==0x151149ACu)){valueBank.data[g*512+128].verticalOffset=-99.25f;descriptorBank.data[g*256].verticalOffset=32767;}
 putbe(marks+4*(ordinal%16),t^sum^ordinal);
 if(t==0x15023264u)return arg(ARG_SELECTED);
 if(t==0x15083E90u)return arg(ARG_NULL_LOOKUP)||!a0?0:0x14A000u;
 if(t==0x151149ACu)return arg(ARG_NULL_LOOKUP)||!a0?0:0x14B000u;
 return 0x9ABCDEF0u;
}
__attribute__((noinline,noclone)) s32 func_15023264(s32 a,s32 b){return(s32)provider(0x15023264,2,(u32)a,(u32)b,0,0,0,0);}
__attribute__((noinline,noclone)) void func_1512D560(u8*a,s32 b,void*c){(void)provider(0x1512D560,3,guestPointer(a),(u32)b,guestPointer(c),0,0,0);}
__attribute__((noinline,noclone)) s32 func_15128CB0(u8*a){return(s32)provider(0x15128CB0,1,guestPointer(a),0,0,0,0,0);}
__attribute__((noinline,noclone)) u8*func_15083E90(u8 a){return provider(0x15083E90,1,a,0,0,0,0,0)?(u8*)actorBank.data:0;}
__attribute__((noinline,noclone)) u8*func_151149AC(u8 a){return provider(0x151149AC,1,a,0,0,0,0,0)?(u8*)&linkedBank.object:0;}
__attribute__((noinline,noclone)) s32 func_1502178C(struct127*a,s32 b,s32 c){return(s32)provider(0x1502178C,3,guestPointer(a),(u32)b,(u32)c,0,0,0);}
__attribute__((noinline,noclone)) void func_1517D5FC(s16 a,s16 b,s16 c,s32 d,s32 e,s32 f){(void)provider(0x1517D5FC,6,(u32)(s32)a,(u32)(s32)b,(u32)(s32)c,(u32)d,(u32)e,(u32)f);}
void cbfd_channel_continue(s32 group){if((u32)group!=arg(ARG_GROUP))error=4;continuations++;}
__attribute__((used,externally_visible)) int cbfd_native_run(void){
 const u8*p=cbfd_vector_start;u32 count=0,kind,head=8+CASE_FIELDS*4;for(;p<cbfd_vector_end;p+=be(p)){
  u32 size=be(p);if(size<head+2*WIRE_BYTES||(p+size)>cbfd_vector_end)return 2;
  for(kind=0;kind<3;kind++){
   current=p;error=ordinal=continuations=0;callCount=be(p+4+CASE_FIELDS*4);expectedCalls=p+head+2*WIRE_BYTES;if(size!=head+2*WIRE_BYTES+88*callCount)return 2;
   initCanaries();codec((u8*)(p+head),0);codec(encoded,1);if(error||!same(encoded,p+head,WIRE_BYTES)||!canaries())return 3;
   if(kind)cbfd_channel_caller((s32)arg(ARG_GROUP),(s32)(kind==2));else func_15020EC4((s32)arg(ARG_GROUP));
   codec(encoded,1);if(error||ordinal!=callCount||continuations!=(kind?1u:0u))return 4;
   if(!same(encoded,p+head+WIRE_BYTES,WIRE_BYTES)||!canaries())return 5;
  }count++;
 }return count==VECTOR_COUNT&&p==cbfd_vector_end?0:2;
}
__asm__(".text\n.globl _start\n.type _start,@function\n_start:\nandl $-16,%esp\ncall cbfd_native_run\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n.size _start,.-_start\n");
'''
def main():
    dest=O/'native-v25.json';assert not dest.exists();count=make_vectors();source=(O/(ROOT_LABEL+'.c')).read_text();root=body(source,FN);defs=[]
    for name in('SequenceCameraSetup49D30','SequenceAppliedValues49D30','SequenceApplyDescriptor49D30','SequenceLinkedObject49D30'):
        ms=re.findall(r'typedef struct\s*\{[^}]*\}\s*'+name+r';',source);assert len(ms)==1;defs.append(ms[0])
    header='#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\n'+''.join(defs)+HEADER
    # The earlier recovery fixture used the pre-camera-recovery prototype.
    driver_body = DRIVER
    if 'void func_15128CB0(struct108 *camera);' in source:
        header = header.replace('s32 func_15128CB0(u8*);', 'void func_15128CB0(struct108*);')
        driver_body = DRIVER.replace('s32 func_15128CB0(u8*a){return(s32)provider(',
                                     'void func_15128CB0(struct108*a){(void)provider(')
        assert driver_body != DRIVER
    (O/'native-sdk-v25.h').write_text(header);rootfile=O/'native-root-v25.c';rootfile.write_text('#include "native-sdk-v25.h"\n'+root.replace('void '+FN,'__attribute__((noinline,noclone)) void '+FN,1))
    caller=O/'native-caller-v25.c';caller.write_text('#include "native-sdk-v25.h"\n__attribute__((noinline,noclone)) void cbfd_channel_caller(s32 group,s32 indirect){void(*selected)(s32)=func_15020EC4;if(indirect)selected(group);else func_15020EC4(group);cbfd_channel_continue(group);}\n')
    indices='\n'.join('#define ARG_'+k.upper()+' '+str(i)for i,k in enumerate(Case().__dict__))+'\n#define CASE_FIELDS '+str(len(Case().__dict__))+'\n#define VECTOR_COUNT '+str(count)+'\n'
    driver=O/'native-driver-v25.c';driver.write_text(indices+driver_body.replace('VECTOR_PATH',os.path.relpath(O/'native-vectors-v25.bin', R)))
    profiles={};controls=[];saved={}
    for label,opt,lto in(('O0','-O0',False),('O2','-O2',True),('O3','-O3',True)):
        flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns']+(['-flto','-Werror=lto-type-mismatch']if lto else[]);objects=[]
        for part,path in(('root',rootfile),('caller',caller),('driver',driver)):
            obj=O/('native-v25-'+label+'-'+part+'.o');quiet(flags+['-c',str(path),'-o',str(obj)],'native-v25-'+label+'-'+part);objects.append(obj)
        exe=O/('native-v25-'+label);quiet(flags+list(map(str,objects))+['-o',str(exe)],'native-v25-'+label+'-link');q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==0,(label,q.returncode)
        profiles[label]=dict(passed=True,exit=q.returncode,translation_units=3,calls=3*count,exe_SHA256=sha(exe));saved[label]=(flags,objects)
    mutations={'enabled-gate':('D_800C35EA[group] != 1','D_800C35EA[group] == 1'),'sentinel':('-9999.0f','-9998.0f'),'signed-reference':('[descriptor->reference]','[(u8)descriptor->reference]'),'actor-focus-coordinate':('D_800C3624 = value->verticalOffset + (actor->y_position','D_800C3620 = value->verticalOffset + (actor->y_position'),'scale':('* 0.01f','* 0.02f'),'linked-X':('linked->x = (s16)(s32)((SequenceAppliedValues49D30 *)D_800C3958[group])[index].x','linked->x = (s16)(s32)((SequenceAppliedValues49D30 *)D_800C3958[group])[index].z'),'position-threshold':('value->parameter34 >= 1.0f','value->parameter34 >= 2.0f'),'completion':('D_800C3638 = 1;','D_800C3638 = 2;')}
    flags,objects=saved['O2']
    for name,(old,new)in mutations.items():
        assert old in root,name;bad=O/('native-v25-bad-'+name+'.c');bad.write_text('#include "native-sdk-v25.h"\n'+root.replace(old,new).replace('void '+FN,'__attribute__((noinline,noclone)) void '+FN,1));obj=bad.with_suffix('.o');quiet(flags+['-c',str(bad),'-o',str(obj)],'native-v25-bad-'+name+'-compile');exe=O/('native-v25-bad-'+name);quiet(flags+[str(obj),*map(str,objects[1:]),'-o',str(exe)],'native-v25-bad-'+name+'-link');q=subprocess.run([str(exe)],capture_output=True);assert q.returncode in(4,5),(name,'control must fail with defined mismatch code',q.returncode);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,vectors=count,total_calls=9*count,profiles=profiles,effective_defined_C_controls=controls,actual_SDK32_root_caller_driver_translation_units=3,explicit_big_endian_scalar_and_pointer_codec=True,all87612_public_bytes_and_all_call_packet_snapshots_compared=True,true_packet_gate_count_and_focus_aliases_share_storage=True,actual_contiguous_global_and_all_typed_bank_canaries=True,linked_region_copy_uses_containing_struct_representation=True,strict_aliasing_UBSan_traps_and_fatal_LTO_type_mismatch=True,no_output_or_NaN_masks=True,full_providers_hardware_or_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
