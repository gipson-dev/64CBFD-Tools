"""Actual SDK32 root/caller/driver, literal vectors and complete byte codecs."""
from tools.tests.game_actor_focus_query_15021db8_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import body
import re
def quiet(cmd,label):
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);p=O/(label+'.log');p.write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),(label,(q.stdout+q.stderr)[-6000:])
def make_vectors():
    truth,_=roots();rows=[replace(c,phase=0)for c in cases()if 0<=c.selected<30 and c.alias in(0,1,5,6)and(c.seed%3==0 or c.pattern==2)]
    rows += [Case(count=1,selected=0,primary=254,reference=-128,height=-32768,alias=a)for a in(0,1)]
    rows += [Case(count=1,selected=0,fallback=254,reference=0,height=32767,alias=a)for a in(0,1,5,6)]
    rows += [Case(count=1,selected=0,fallback=254,reference=-128,height=-32768,alias=a)for a in(0,1)]
    data=bytearray();stream=hashlib.sha256()
    for c in rows:
        initial=fixture(c);m=compare(c,truth);packet=struct.pack('>9I',c.selected,c.group,*arguments(c),m.r[2])+wire(initial)+wire(m.memory)
        data+=struct.pack('>I',len(packet)+4)+packet;stream.update(wire(m.memory))
    p=O/'native-vectors-v18.bin';assert not p.exists();p.write_bytes(data)
    row=dict(passed=True,cases=len(rows),vector_bytes=len(data),vector_SHA256=sha(p),logical_expected_stream_SHA256=stream.hexdigest(),literal_original_155_words_executed=True,public_bytes_per_case=sum(n for _,n in REGIONS),all_output_bytes_and_return_unmasked=True,source_installed=False,new_matching_credit=0,native_domain='Valid actor array and 30-element table-row indices; focus uses a real float array. Float-field direct-output aliases remain included. Guest cross-field focus and extended row aliases are separate binary evidence.')
    (O/'vectors-v18.json').write_text(json.dumps(row,indent=2)+'\n');return len(rows)
HEADER=r'''
typedef struct {
 u8 beforeC8[200];u16*gates[2];u8 beforeEA[26],enabled[2],beforeF0[4];u8*descriptors[2];
 u8 before13A[66],count[2],before188[76];RecordMaximum49D30*keys[2][30];
 u8 before458[480];u8*values[2];u8*headers[2][30];u8 tail[2736];
} FocusGlobals18;
typedef struct{u8 before[16];FocusGlobals18 data;u8 after[16];} FocusGlobalsBank18;
typedef struct{u8 prefix[4];struct108*camera;u8 tail[8];} FocusPointer18;
typedef struct{u8 before[16];FocusPointer18 data;u8 after[16];} FocusPointerBank18;
typedef struct{u8 before[16];struct127 data[26];u8 after[16];} FocusActorsBank18;
extern FocusGlobalsBank18 globalsBank;extern FocusPointerBank18 pointerBank;extern FocusActorsBank18 actorsBank;
#define D_800C35C8 (globalsBank.data.gates)
#define D_800C35EA (globalsBank.data.enabled)
#define D_800C35F0 (globalsBank.data.descriptors)
#define D_800C363A (globalsBank.data.count)
#define D_800C3688 (globalsBank.data.keys)
#define D_800C3958 (globalsBank.data.values)
#define D_800C3960 (globalsBank.data.headers)
#define D_800CC2D0 (actorsBank.data)
#define D_800DBFF0 (pointerBank.data.camera)
s32 func_15021DB8(f32*,f32*,f32*,f32*,s32,s32);
s32 cbfd_focus_caller(f32*,f32*,f32*,f32*,s32,s32,s32);
_Static_assert(sizeof(void*)==4&&sizeof(FocusGlobals18)==4096&&sizeof(struct127)==812,"SDK32 and actual global bank");
_Static_assert(offsetof(FocusGlobals18,gates)==0xC8&&offsetof(FocusGlobals18,enabled)==0xEA&&offsetof(FocusGlobals18,descriptors)==0xF0,"Gate/descriptor offsets");
_Static_assert(offsetof(FocusGlobals18,count)==0x13A&&offsetof(FocusGlobals18,keys)==0x188&&offsetof(FocusGlobals18,values)==0x458&&offsetof(FocusGlobals18,headers)==0x460,"Actual table offsets");
_Static_assert(sizeof(FocusPointer18)==16&&offsetof(FocusPointer18,camera)==4&&sizeof(struct108)>=1024,"Actual camera object and pointer view");
_Static_assert(offsetof(FocusGlobalsBank18,after)==16+4096&&offsetof(FocusActorsBank18,after)==16+26*812,"Contiguous bank canaries");
_Static_assert(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__,"Explicit i386 codec");
'''
DRIVER=r'''
#include "native-sdk-v18.h"
#define WIRE_BYTES 105228u
extern const u8 cbfd_vector_start[],cbfd_vector_end[];
__asm__(".section .rodata\n.globl cbfd_vector_start\ncbfd_vector_start:\n.incbin \"VECTOR_PATH\"\n.globl cbfd_vector_end\ncbfd_vector_end:\n.text\n");
FocusGlobalsBank18 globalsBank;FocusPointerBank18 pointerBank;FocusActorsBank18 actorsBank;
#define GUARDED(NAME,TYPE,COUNT) static struct{u8 before[16];TYPE data[COUNT];u8 after[16];}NAME
GUARDED(cameraBank,struct108,1);GUARDED(gateBank,u16,512);GUARDED(descriptorBank,SequenceApplyDescriptor49D30,512);
GUARDED(headerBank,u8,2048);GUARDED(keyBank,SequenceFocusKey49D30,256);GUARDED(outputBank,f32,16);
typedef struct{u8 prefix[32];SequenceAppliedValues49D30 records[1024];u8 suffix[32];} FocusValues18;
GUARDED(valueBank,FocusValues18,1);
static u8 literal[4],encoded[WIRE_BYTES];static const u8*current;static u32 error;
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static u32 same(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 0;return 1;}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void putbe(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static u32 hostword(const void*p){const u8*b=p;return b[0]|((u32)b[1]<<8)|((u32)b[2]<<16)|((u32)b[3]<<24);}
static void setword(void*p,u32 v){u8*b=p;b[0]=v;b[1]=v>>8;b[2]=v>>16;b[3]=v>>24;}
static void scalar(void*d,u8*w,u32 n,u32 encode){u8*p=d;if(encode){if(n==4)putbe(w,hostword(p));else{w[0]=p[1];w[1]=p[0];}}else if(n==4)setword(p,be(w));else{p[0]=w[1];p[1]=w[0];}}
static u32 arg(u32 n){return be(current+12+4*n);}
static u32 guestPointer(const void*p){
 u32 v=(u32)p;
 if(v>=(u32)valueBank.data[0].records&&v<(u32)(valueBank.data[0].records+1024))return 0x200000u+v-(u32)valueBank.data[0].records;
 if(v>=(u32)descriptorBank.data&&v<(u32)(descriptorBank.data+512))return 0x160000u+v-(u32)descriptorBank.data;
 if(v>=(u32)gateBank.data&&v<(u32)(gateBank.data+512))return 0x152000u+v-(u32)gateBank.data;
 if(v>=(u32)headerBank.data&&v<(u32)(headerBank.data+2048))return 0x170000u+v-(u32)headerBank.data;
 if(v==(u32)keyBank.data)return 0x180000u;
 if(v==(u32)cameraBank.data)return 0x150000u;
 error=3;return 0xFFFFFFFFu;
}
static f32*floatPointer(u32 v){
 if(v>=0x190000u&&v<0x190040u&&!(v&3u))return outputBank.data+(v-0x190000u)/4u;
 if(v>=0x200000u&&v<0x211000u){u32 n=(v-0x200000u)/68u,off=(v-0x200000u)%68u;SequenceAppliedValues49D30*p=valueBank.data[0].records+n;
  if(off==36)return&p->directSecond;if(off==40)return&p->directFirst;if(off==44)return&p->directThird;
 }error=3;return outputBank.data;
}
static void codec(u8*w,u32 encode){
 static const u8 fields[]={0,4,8,12,16,20,24,28,32,36,40,44,52,56,60,64};u32 i,j,selected=be(current+4);u8*p=w;
 if(selected>=30){error=3;return;}
 if(encode)copy(p,&globalsBank.data,4096);else copy(&globalsBank.data,p,4096);
 for(i=0;i<2;i++){
  u32 k=0x188+120*i+4*selected,h=0x460+120*i+4*selected;
  if(encode){putbe(p+0xC8+4*i,guestPointer(D_800C35C8[i]));putbe(p+0xF0+4*i,guestPointer(D_800C35F0[i]));putbe(p+0x458+4*i,guestPointer(D_800C3958[i]));putbe(p+k,guestPointer(D_800C3688[i][selected]));putbe(p+h,guestPointer(D_800C3960[i][selected]));}
  else{
   if(be(p+0xC8+4*i)!=0x152000u+512*i||be(p+0xF0+4*i)!=0x160000u+2048*i||be(p+0x458+4*i)!=0x200000u+34816*i+128*68||be(p+k)!=0x180000u||be(p+h)!=0x170000u+1024*i+4*selected)error=3;
   D_800C35C8[i]=gateBank.data+256*i;D_800C35F0[i]=(u8*)(descriptorBank.data+256*i);D_800C3958[i]=(u8*)(valueBank.data[0].records+512*i+128);
   D_800C3688[i][selected]=(RecordMaximum49D30*)keyBank.data;D_800C3960[i][selected]=headerBank.data+1024*i+4*selected;
  }
 }p+=4096;
 if(encode){copy(p,&pointerBank.data,16);putbe(p+4,guestPointer(D_800DBFF0));}else{copy(&pointerBank.data,p,16);if(be(p+4)!=0x150000u)error=3;D_800DBFF0=cameraBank.data;}p+=16;
 if(encode)copy(p,literal,4);else copy(literal,p,4);p+=4;
 /* Actor execution observes only its real unsigned identity byte. All other
    actor bytes remain opaque object representations and must stay unchanged. */
 if(encode)copy(p,actorsBank.data,26*812);else copy(actorsBank.data,p,26*812);p+=26*812;
 if(encode)copy(p,cameraBank.data,1024);else copy(cameraBank.data,p,1024);
 for(i=0x2F8;i<=0x300;i+=4)scalar((u8*)cameraBank.data+i,p+i,4,encode);p+=1024;
 for(i=0;i<512;i++)scalar(gateBank.data+i,p+2*i,2,encode);p+=1024;
 for(i=0;i<512;i++){SequenceApplyDescriptor49D30*d=descriptorBank.data+i;u8*q=p+8*i;if(encode)copy(q,d,8);else copy(d,q,8);scalar(&d->kind,q,2,encode);scalar(&d->verticalOffset,q+4,2,encode);}p+=4096;
 if(encode)copy(p,headerBank.data,2048);else copy(headerBank.data,p,2048);p+=2048;
 for(i=0;i<256;i++){SequenceFocusKey49D30*d=keyBank.data+i;u8*q=p+8*i;if(encode)copy(q,d,8);else copy(d,q,8);scalar(&d->verticalOffset,q+6,2,encode);}p+=2048;
 for(i=0;i<16;i++)scalar(outputBank.data+i,p+4*i,4,encode);p+=64;
 if(encode){copy(p,valueBank.data[0].prefix,32);copy(p+32+69632,valueBank.data[0].suffix,32);}else{copy(valueBank.data[0].prefix,p,32);copy(valueBank.data[0].suffix,p+32+69632,32);}p+=32;
 for(i=0;i<1024;i++){u8*d=(u8*)(valueBank.data[0].records+i),*q=p+68*i;if(encode)copy(q,d,68);else copy(d,q,68);for(j=0;j<sizeof fields;j++)scalar(d+fields[j],q+fields[j],4,encode);}p+=69632+32;
 if(p!=w+WIRE_BYTES)error=3;
}
static void initGuard(u8*b,u8*a){u32 i;for(i=0;i<16;i++)b[i]=a[i]=(u8)(0xA5+i*7);}
static u32 guard(const u8*b,const u8*a){u32 i;for(i=0;i<16;i++)if(b[i]!=(u8)(0xA5+i*7)||a[i]!=(u8)(0xA5+i*7))return 0;return 1;}
#define INIT_GUARD(B) initGuard((B).before,(B).after)
#define CHECK_GUARD(B) guard((B).before,(B).after)
static void initCanaries(void){u32 i;INIT_GUARD(globalsBank);INIT_GUARD(pointerBank);INIT_GUARD(actorsBank);INIT_GUARD(cameraBank);INIT_GUARD(gateBank);INIT_GUARD(descriptorBank);INIT_GUARD(headerBank);INIT_GUARD(keyBank);INIT_GUARD(outputBank);INIT_GUARD(valueBank);for(i=1024;i<sizeof(struct108);i++)((u8*)cameraBank.data)[i]=0xA5;}
static u32 canaries(void){u32 i;for(i=1024;i<sizeof(struct108);i++)if(((u8*)cameraBank.data)[i]!=0xA5)return 0;return CHECK_GUARD(globalsBank)&&CHECK_GUARD(pointerBank)&&CHECK_GUARD(actorsBank)&&CHECK_GUARD(cameraBank)&&CHECK_GUARD(gateBank)&&CHECK_GUARD(descriptorBank)&&CHECK_GUARD(headerBank)&&CHECK_GUARD(keyBank)&&CHECK_GUARD(outputBank)&&CHECK_GUARD(valueBank);}
_Static_assert(sizeof(FocusValues18)==64+1024*68&&offsetof(FocusValues18,records)==32,"Contiguous typed value-bank canaries");
__attribute__((used,externally_visible)) int cbfd_native_run(void){
 const u8*p=cbfd_vector_start;u32 count=0,kind;
 for(;p<cbfd_vector_end;p+=be(p)){
  if(be(p)!=40+2*WIRE_BYTES||p+be(p)>cbfd_vector_end)return 2;
  for(kind=0;kind<3;kind++){
   s32 result;f32*a,*b,*c,*d;current=p;error=0;initCanaries();codec((u8*)(p+40),0);codec(encoded,1);
   if(error||!same(encoded,p+40,WIRE_BYTES)||!canaries())return 3;
   a=floatPointer(arg(0));b=floatPointer(arg(1));c=floatPointer(arg(2));d=floatPointer(arg(3));if(error)return 3;
   result=kind?cbfd_focus_caller(a,b,c,d,(s32)arg(4),(s32)arg(5),kind==2):func_15021DB8(a,b,c,d,(s32)arg(4),(s32)arg(5));
   if((u32)result!=be(p+36))return 4;codec(encoded,1);if(error||!same(encoded,p+40+WIRE_BYTES,WIRE_BYTES)||!canaries())return 5;
  }count++;
 }return count==VECTOR_COUNT&&p==cbfd_vector_end?0:2;
}
__asm__(".text\n.globl _start\n.type _start,@function\n_start:\nandl $-16,%esp\ncall cbfd_native_run\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n.size _start,.-_start\n");
'''
def main():
    dest=O/'native-v18.json';assert not dest.exists();count=make_vectors();source=(O/(ROOT_LABEL+'.c')).read_text();root=body(source,FN);defs=[]
    for name in('SequenceAppliedValues49D30','SequenceApplyDescriptor49D30','SequenceFocusKey49D30','RecordMaximum49D30'):
        matches=re.findall(r'typedef struct\s*\{[^}]*\}\s*'+name+r';',source);assert len(matches)==1;defs.append(matches[0])
    header='#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\n'+''.join(defs)+HEADER;(O/'native-sdk-v18.h').write_text(header)
    rootfile=O/'native-root-v18.c';rootfile.write_text('#include "native-sdk-v18.h"\n'+root.replace('s32 '+FN,'__attribute__((noinline,noclone)) s32 '+FN,1))
    caller=O/'native-caller-v18.c';caller.write_text('#include "native-sdk-v18.h"\n__attribute__((noinline,noclone)) s32 cbfd_focus_caller(f32*a,f32*b,f32*c,f32*d,s32 actor,s32 group,s32 indirect){s32(*volatile selected)(f32*,f32*,f32*,f32*,s32,s32)=func_15021DB8;return indirect?selected(a,b,c,d,actor,group):func_15021DB8(a,b,c,d,actor,group);}\n')
    driver=O/'native-driver-v18.c';driver.write_text('#define VECTOR_COUNT '+str(count)+'\n'+DRIVER.replace('VECTOR_PATH',(O/'native-vectors-v18.bin').relative_to(R).as_posix()))
    profiles={};saved={};controls=[]
    for label,opt,lto in(('O0','-O0',False),('O2','-O2',True),('O3','-O3',True)):
        flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns']+(['-flto','-Werror=lto-type-mismatch']if lto else[]);objects=[]
        for part,path in(('root',rootfile),('caller',caller),('driver',driver)):
            obj=O/('native-v18-'+label+'-'+part+'.o');quiet(flags+['-c',str(path),'-o',str(obj)],'native-v18-'+label+'-'+part);objects.append(obj)
        exe=O/('native-v18-'+label);quiet(flags+list(map(str,objects))+['-o',str(exe)],'native-v18-'+label+'-link');q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==0,(label,q.returncode)
        profiles[label]=dict(passed=True,exit=0,translation_units=3,calls=3*count,exe_SHA256=sha(exe));saved[label]=(flags,objects)
    mutations={
      'unsigned-key-reference':('reference = key->reference;','reference = (u8)key->reference;'),
      'unsigned-key-height':('(f32)key->verticalOffset','(f32)(u16)key->verticalOffset'),
      'direct-return':('return 1;','return 0;'),
      'first-direct-field':('.directFirst;','.directSecond;'),
      'missing-sentinel':('-99999.0f','-99998.0f'),
      'unsigned-actor-identity':('D_800CC2D0[actorIndex].unique_id','(s8)D_800CC2D0[actorIndex].unique_id'),
    }
    flags,objects=saved['O2']
    for name,(old,new)in mutations.items():
        assert old in root,name;bad=O/('native-v18-bad-'+name+'.c');bad.write_text('#include "native-sdk-v18.h"\n'+root.replace(old,new).replace('s32 '+FN,'__attribute__((noinline,noclone)) s32 '+FN,1));obj=bad.with_suffix('.o');quiet(flags+['-c',str(bad),'-o',str(obj)],'native-v18-bad-'+name+'-compile');exe=O/('native-v18-bad-'+name);quiet(flags+[str(obj),*map(str,objects[1:]),'-o',str(exe)],'native-v18-bad-'+name+'-link');q=subprocess.run([str(exe)],capture_output=True);assert q.returncode in(4,5),(name,'defined control must return a mismatch code',q.returncode);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,vectors=count,total_calls=9*count,profiles=profiles,effective_defined_C_controls=controls,actual_SDK32_root_caller_driver_translation_units=3,explicit_big_endian_scalar_and_pointer_codec=True,all105228_public_bytes_and_return_compared=True,real26_actor_array_and30_element_table_rows=True,focus_is_real_float_array_direct_float_field_aliases_included=True,guest_extended_rows_and_cross_field_focus_aliases_not_claimed_native=True,actual_contiguous_typed_bank_canaries=True,full_actual_SDK_camera_tail_beyond_guest1024_unchanged=True,strict_aliasing_UBSan_traps_fatal_LTO_type_mismatch=True,no_output_or_NaN_masks=True,hardware_gameplay_or_physical_guest_stack_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
