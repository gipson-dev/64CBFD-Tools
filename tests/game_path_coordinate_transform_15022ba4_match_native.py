"""SDK32 root/caller/actual-setter/driver with complete big-endian byte vectors."""
from tools.tests.game_path_coordinate_transform_15022ba4_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import body
import re
HEADER=r'''
typedef struct{
 u8 before8C[140];s16 origin[3];u8 gap92[2];f32 angle;u8 gap98[12];f32 delta;u8 gapA8[32];
 u16*gates[2];u16*eventCounts[2];u16*preferredCounts[2];u8 gapE0[16];u8*descriptors[2];
 u8 gapF8[66];u8 count[2];u8 gap13C[39];u8 originFlag;u8 gap164[36];
 RecordMaximum49D30*headers[2][30];u8*events[2][30];u8*points[2][30];u8 tail458[2984];
} PathGlobals32;
typedef struct{u8 before[16];PathGlobals32 data;u8 after[16];} PathGlobalBank32;
extern PathGlobalBank32 globalsBank;
#define D_800C358C (globalsBank.data.origin)
#define D_800C3594 (globalsBank.data.angle)
#define D_800C35A4 (globalsBank.data.delta)
#define D_800C35C8 (globalsBank.data.gates)
#define D_800C35D0 (globalsBank.data.eventCounts)
#define D_800C35D8 (globalsBank.data.preferredCounts)
#define D_800C35F0 (globalsBank.data.descriptors)
#define D_800C363A (globalsBank.data.count)
#define D_800C3663 (globalsBank.data.originFlag)
#define D_800C3688 (globalsBank.data.headers)
#define D_800C3778 (globalsBank.data.events)
#define D_800C3868 (globalsBank.data.points)
extern f32 D_80096A18;
void func_15022BA4(s32);void cbfd_path_caller(s32,s32);
void func_15022190(s16,s16,s16,f32);void cbfd_origin_bridge(s16,s16,s16,f32);
u8*func_15083E90(u8);u8*func_151149AC(u8);f32 cbfd_math_cos(f32);f32 cbfd_math_sin(f32);
_Static_assert(sizeof(void*)==4&&sizeof(PathGlobals32)==4096&&sizeof(struct127)==812,"SDK32 and actual global bank");
_Static_assert(offsetof(PathGlobals32,origin)==0x8C&&offsetof(PathGlobals32,angle)==0x94&&offsetof(PathGlobals32,delta)==0xA4,"Origin and angle offsets");
_Static_assert(offsetof(PathGlobals32,gates)==0xC8&&offsetof(PathGlobals32,eventCounts)==0xD0&&offsetof(PathGlobals32,preferredCounts)==0xD8&&offsetof(PathGlobals32,descriptors)==0xF0,"Real table cells");
_Static_assert(offsetof(PathGlobals32,count)==0x13A&&offsetof(PathGlobals32,originFlag)==0x163&&offsetof(PathGlobals32,headers)==0x188&&offsetof(PathGlobals32,events)==0x278&&offsetof(PathGlobals32,points)==0x368,"Real 120-byte row layout");
_Static_assert(sizeof(SequenceFrameKey49D30)==8&&sizeof(SequenceAngleEvent49D30)==8&&offsetof(SequenceAngleEvent49D30,kind)==5,"Actual eight-byte tracks/events");
_Static_assert(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__,"Explicit i386 codec");
'''
DRIVER=r'''
#include "native-sdk-v32.h"
#define WIRE_BYTES 18352u
extern const u8 cbfd_vector_start[],cbfd_vector_end[];
__asm__(".section .rodata\n.globl cbfd_vector_start\ncbfd_vector_start:\n.incbin \"VECTOR_PATH\"\n.globl cbfd_vector_end\ncbfd_vector_end:\n.text\n");
PathGlobalBank32 globalsBank;f32 D_80096A18;
#define GUARDED(NAME,TYPE,COUNT) static struct{u8 before[16];TYPE data[COUNT];u8 after[16];}NAME
GUARDED(gateBank,u16,64);GUARDED(countBank,u16,64);GUARDED(prefBank,u16,64);
GUARDED(descriptorBank,SequenceApplyDescriptor49D30,64);GUARDED(pointBank,SequenceFrameKey49D30,512);GUARDED(eventBank,SequenceAngleEvent49D30,512);
GUARDED(headerBank,u32,1024);GUARDED(actorBank,struct127,1);
static struct{u8 before[16];SequenceLinkedObject49D30 data;u8 tail[256-sizeof(SequenceLinkedObject49D30)];u8 after[16];}linkedBank;
static u8 encoded[WIRE_BYTES];static const u8*current;static u32 error,callCount,callWords[20];
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static u32 same(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 0;return 1;}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void putbe(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static u32 hostword(const void*p){const u8*b=p;return b[0]|((u32)b[1]<<8)|((u32)b[2]<<16)|((u32)b[3]<<24);}
static void setword(void*p,u32 v){u8*b=p;b[0]=v;b[1]=v>>8;b[2]=v>>16;b[3]=v>>24;}
static void scalar(void*d,u8*w,u32 n,u32 encode){u8*p=d;if(encode){if(n==4)putbe(w,hostword(p));else{w[0]=p[1];w[1]=p[0];}}else if(n==4)setword(p,be(w));else{p[0]=w[1];p[1]=w[0];}}
static u32 arg(u32 n){return be(current+4+4*n);}
static u32 guestPointer(const void*p){u32 v=(u32)p;
 if(v>=(u32)gateBank.data&&v<(u32)(gateBank.data+64))return 0x150000u+v-(u32)gateBank.data;
 if(v>=(u32)countBank.data&&v<(u32)(countBank.data+64))return 0x152000u+v-(u32)countBank.data;
 if(v>=(u32)prefBank.data&&v<(u32)(prefBank.data+64))return 0x154000u+v-(u32)prefBank.data;
 if(v>=(u32)descriptorBank.data&&v<(u32)(descriptorBank.data+64))return 0x160000u+v-(u32)descriptorBank.data;
 if(v>=(u32)pointBank.data&&v<(u32)(pointBank.data+512))return 0x180000u+v-(u32)pointBank.data;
 if(v>=(u32)eventBank.data&&v<(u32)(eventBank.data+512))return 0x190000u+v-(u32)eventBank.data;
 if(v>=(u32)headerBank.data&&v<(u32)(headerBank.data+1024))return 0x1A0000u+v-(u32)headerBank.data;
 error=3;return 0xFFFFFFFFu;
}
static void*hostPointer(u32 p){
 if(p>=0x150000u&&p<0x150080u&&!(p&1u))return gateBank.data+(p-0x150000u)/2u;
 if(p>=0x152000u&&p<0x152080u&&!(p&1u))return countBank.data+(p-0x152000u)/2u;
 if(p>=0x154000u&&p<0x154080u&&!(p&1u))return prefBank.data+(p-0x154000u)/2u;
 if(p>=0x160000u&&p<0x160200u&&!((p-0x160000u)%8u))return descriptorBank.data+(p-0x160000u)/8u;
 if(p>=0x180000u&&p<0x181000u&&!((p-0x180000u)%8u))return pointBank.data+(p-0x180000u)/8u;
 if(p>=0x190000u&&p<0x191000u&&!((p-0x190000u)%8u))return eventBank.data+(p-0x190000u)/8u;
 if(p>=0x1A0000u&&p<0x1A1000u)return(u8*)headerBank.data+p-0x1A0000u;
 error=3;return 0;
}
static void codec(u8*w,u32 encode){u8*p=w;u32 i,j;
 if(encode)copy(p,&globalsBank.data,4096);else copy(&globalsBank.data,p,4096);
 for(i=0;i<3;i++)scalar(D_800C358C+i,p+0x8C+2*i,2,encode);scalar(&D_800C3594,p+0x94,4,encode);scalar(&D_800C35A4,p+0xA4,4,encode);
 for(i=0;i<2;i++){
  if(encode){putbe(p+0xC8+4*i,guestPointer(D_800C35C8[i]));putbe(p+0xD0+4*i,guestPointer(D_800C35D0[i]));putbe(p+0xD8+4*i,guestPointer(D_800C35D8[i]));putbe(p+0xF0+4*i,guestPointer(D_800C35F0[i]));}
  else{D_800C35C8[i]=hostPointer(be(p+0xC8+4*i));D_800C35D0[i]=hostPointer(be(p+0xD0+4*i));D_800C35D8[i]=hostPointer(be(p+0xD8+4*i));D_800C35F0[i]=hostPointer(be(p+0xF0+4*i));}
  for(j=0;j<30;j++){
   u32 h=0x188+120*i+4*j,e=0x278+120*i+4*j,k=0x368+120*i+4*j;
   if(encode){putbe(p+h,guestPointer(D_800C3688[i][j]));putbe(p+e,guestPointer(D_800C3778[i][j]));putbe(p+k,guestPointer(D_800C3868[i][j]));}
   else{D_800C3688[i][j]=hostPointer(be(p+h));D_800C3778[i][j]=hostPointer(be(p+e));D_800C3868[i][j]=hostPointer(be(p+k));}
  }
 }p+=4096;scalar(&D_80096A18,p,4,encode);p+=4;
 for(i=0;i<64;i++)scalar(gateBank.data+i,p+2*i,2,encode);p+=128;
 for(i=0;i<64;i++)scalar(countBank.data+i,p+2*i,2,encode);p+=128;
 for(i=0;i<64;i++)scalar(prefBank.data+i,p+2*i,2,encode);p+=128;
 for(i=0;i<64;i++){u8*q=p+8*i;SequenceApplyDescriptor49D30*d=descriptorBank.data+i;if(encode)copy(q,d,8);else copy(d,q,8);scalar(&d->kind,q,2,encode);scalar(&d->verticalOffset,q+4,2,encode);}p+=512;
 for(i=0;i<512;i++){SequenceFrameKey49D30*d=pointBank.data+i;u8*q=p+8*i;scalar(&d->x,q,2,encode);scalar(&d->y,q+2,2,encode);scalar(&d->z,q+4,2,encode);scalar(&d->flag,q+6,2,encode);}p+=4096;
 for(i=0;i<512;i++){SequenceAngleEvent49D30*d=eventBank.data+i;u8*q=p+8*i;if(encode)copy(q,d,8);else copy(d,q,8);scalar(&d->angle,q,4,encode);}p+=4096;
 if(encode)copy(p,headerBank.data,4096);else copy(headerBank.data,p,4096);p+=4096;
 if(encode)copy(p,actorBank.data,812);else copy(actorBank.data,p,812);for(i=20;i<=28;i+=4)scalar((u8*)actorBank.data+i,p+i,4,encode);p+=812;
 if(encode){copy(p,&linkedBank.data,sizeof linkedBank.data);copy(p+sizeof linkedBank.data,linkedBank.tail,sizeof linkedBank.tail);}else{copy(&linkedBank.data,p,sizeof linkedBank.data);copy(linkedBank.tail,p+sizeof linkedBank.data,sizeof linkedBank.tail);}
 for(i=16;i<=20;i+=2)scalar((u8*)&linkedBank.data+i,p+i,2,encode);p+=256;
 if(p!=w+WIRE_BYTES)error=3;
}
static void record(u32 target,u32 a,u32 b,u32 c,u32 d){u32 i=callCount++*5;if(i>=20){error=4;return;}callWords[i]=target;callWords[i+1]=a;callWords[i+2]=b;callWords[i+3]=c;callWords[i+4]=d;}
static void effects(u32 target){u32 group=arg(1),mutation=arg(2),j;
 if(mutation==1&&(target==0x15083E90u||target==0x151149ACu))D_800C363A[group]=0;
 if(mutation==2&&(target==0x15083E90u||target==0x151149ACu||target==0x15047C00u||target==0x15047D60u))for(j=0;j<30;j++)D_800C3868[group][j]=(u8*)(pointBank.data+256*group+8*((j+1)%30));
 if(mutation==3&&target==0x15047C00u){SequenceFrameKey49D30*p=(SequenceFrameKey49D30*)D_800C3868[group][arg(5)];D_800C3594=-73.5f;D_800C35A4=19.25f;p->x=311;p->y=-227;p->z=641;}
 if(mutation==4&&target==0x15047D60u){D_800C358C[0]=-126;D_800C358C[1]=819;D_800C358C[2]=428;}
 if(mutation==5&&target==0x15047D60u)D_800C363A[group]=0;
 if(mutation==6&&(target==0x15083E90u||target==0x151149ACu))for(j=0;j<30;j++)gateBank.data[32*group+j]=j%4;
}
__attribute__((noinline,noclone)) void cbfd_origin_bridge(s16 x,s16 y,s16 z,f32 angle){record(0x15022190u,(u32)(s32)x,(u32)(s32)y,(u32)(s32)z,hostword(&angle));func_15022190(x,y,z,angle);}
__attribute__((noinline,noclone)) u8*func_15083E90(u8 id){record(0x15083E90u,id,0,0,0);effects(0x15083E90u);return arg(4)?(u8*)actorBank.data:0;}
__attribute__((noinline,noclone)) u8*func_151149AC(u8 id){record(0x151149ACu,id,0,0,0);effects(0x151149ACu);return arg(4)?(u8*)&linkedBank.data:0;}
__attribute__((noinline,noclone)) f32 cbfd_math_cos(f32 radians){static const f32 values[]={.75f,-.625f,1.f,-0.f};record(0x15047C00u,hostword(&radians),0,0,0);effects(0x15047C00u);return values[arg(3)%4];}
__attribute__((noinline,noclone)) f32 cbfd_math_sin(f32 radians){static const f32 values[]={-.5f,.875f,0.f,-0.f};record(0x15047D60u,hostword(&radians),0,0,0);effects(0x15047D60u);return values[arg(3)%4];}
static void initGuard(u8*b,u8*a){u32 i;for(i=0;i<16;i++)b[i]=a[i]=(u8)(0xA5+i*7);}
static u32 guard(const u8*b,const u8*a){u32 i;for(i=0;i<16;i++)if(b[i]!=(u8)(0xA5+i*7)||a[i]!=(u8)(0xA5+i*7))return 0;return 1;}
#define INIT(B) initGuard((B).before,(B).after)
#define CHECK(B) guard((B).before,(B).after)
static void initCanaries(void){INIT(globalsBank);INIT(gateBank);INIT(countBank);INIT(prefBank);INIT(descriptorBank);INIT(pointBank);INIT(eventBank);INIT(headerBank);INIT(actorBank);INIT(linkedBank);}
static u32 canaries(void){return CHECK(globalsBank)&&CHECK(gateBank)&&CHECK(countBank)&&CHECK(prefBank)&&CHECK(descriptorBank)&&CHECK(pointBank)&&CHECK(eventBank)&&CHECK(headerBank)&&CHECK(actorBank)&&CHECK(linkedBank);}
_Static_assert(offsetof(PathGlobalBank32,after)==16+4096&&offsetof(__typeof__(linkedBank),after)==16+256,"Contiguous typed canaries");
__attribute__((used,externally_visible)) int cbfd_native_run(void){const u8*p=cbfd_vector_start;u32 count=0,kind,i;
 for(;p<cbfd_vector_end;p+=be(p)){
  if(be(p)!=112+2*WIRE_BYTES||p+be(p)>cbfd_vector_end)return 2;
  for(kind=0;kind<3;kind++){
   current=p;error=0;callCount=0;for(i=0;i<20;i++)callWords[i]=0;initCanaries();codec((u8*)(p+112),0);codec(encoded,1);
   if(error||!same(encoded,p+112,WIRE_BYTES)||!canaries())return 3;
   if(kind)cbfd_path_caller((s32)arg(1),kind==2);else func_15022BA4((s32)arg(1));
   if(error||callCount!=be(p+28))return 4;for(i=0;i<20;i++)if(callWords[i]!=be(p+32+4*i))return 4;
   codec(encoded,1);if(error||!same(encoded,p+112+WIRE_BYTES,WIRE_BYTES)||!canaries())return 5;
  }count++;
 }return count==VECTOR_COUNT&&p==cbfd_vector_end?0:2;
}
__asm__(".text\n.globl _start\n.type _start,@function\n_start:\nandl $-16,%esp\ncall cbfd_native_run\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n.size _start,.-_start\n");
'''
def wire(m):return b''.join(bytes(m[p+i]for i in range(n))for p,n in REGIONS)
def quiet(cmd,label):
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);p=O/(label+'.log');p.write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,(q.stdout+q.stderr)[-6500:])
def vectors():
    allrows=[Case(**c)for c in json.loads((O/'cases-v23.json').read_bytes())];rows=[replace(c,phase=0)for c in allrows if c.seed%3==0]
    rows +=[Case(count=n,selected=0,kind=6,mode=0,lookup=0,reference=255,group=n%2)for n in(0,1,127,128,255)]
    truth=struct.unpack('>432I',(O/'original-target.bin').read_bytes());data=bytearray()
    for c in rows:
        initial=fixture(c);want,calls,writes=reference(initial,c);m=Oracle(truth,c);m.run();assert public(m.memory)==public(want)and m.calls==calls
        packet=struct.pack('>7I',c.seed,c.group,c.mutation,c.pattern,c.lookup,c.selected,len(calls));packed=[]
        for t,args in calls:packed.extend((t,*args,*([0]*(4-len(args)))))
        assert len(packed)<=20;packet+=struct.pack('>20I',*(packed+[0]*(20-len(packed))))+wire(initial)+wire(m.memory);assert len(packet)==108+2*18352;data+=struct.pack('>I',len(packet)+4)+packet
    p=O/'native-vectors-v32.bin';assert not p.exists();p.write_bytes(data);row=dict(passed=True,cases=len(rows),vector_bytes=len(data),vector_SHA256=sha(p),literal_original432_words_and_actual22_word_setter_executed=True,all18352_public_bytes_and_ordered_helper_arguments_unmasked=True,real30_element_rows_and_defined_first_null_lookup_for_high_count_bytes=True,native_shared_point_and_angle_rows=True,source_installed=False,new_matching_credit=0);(O/'vectors-v32.json').write_text(json.dumps(row,indent=2)+'\n');return len(rows)
def main():
    dest=O/'native-v32.json';assert not dest.exists();count=vectors();source=(O/'candidate-final-v23.c').read_text();root=body(source,FN);setter=body(source,'func_15022190');defs=[]
    for name in('SequenceFrameKey49D30','SequenceApplyDescriptor49D30','SequenceAngleEvent49D30','SequenceLinkedObject49D30','RecordMaximum49D30'):
        matches=re.findall(r'typedef struct\s*\{[^}]*\}\s*'+name+r';',source);assert len(matches)==1;defs.append(matches[0])
    (O/'native-sdk-v32.h').write_text('#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\n'+''.join(defs)+HEADER)
    root=root.replace('func_15022190(','cbfd_origin_bridge(').replace('cosf(','cbfd_math_cos(').replace('sinf(','cbfd_math_sin(')
    rootfile=O/'native-root-v32.c';rootfile.write_text('#include "native-sdk-v32.h"\n'+root.replace('void '+FN,'__attribute__((noinline,noclone)) void '+FN,1))
    setterfile=O/'native-setter-v32.c';setterfile.write_text('#include "native-sdk-v32.h"\n'+setter.replace('void func_15022190','__attribute__((noinline,noclone)) void func_15022190',1))
    caller=O/'native-caller-v32.c';caller.write_text('#include "native-sdk-v32.h"\n__attribute__((noinline,noclone)) void cbfd_path_caller(s32 group,s32 indirect){void(*volatile selected)(s32)=func_15022BA4;if(indirect)selected(group);else func_15022BA4(group);}\n')
    driver=O/'native-driver-v32.c';driver.write_text('#define VECTOR_COUNT '+str(count)+'\n'+DRIVER.replace('VECTOR_PATH',(O/'native-vectors-v32.bin').relative_to(R).as_posix()))
    profiles={};saved={};controls=[]
    for label,opt,lto in(('O0','-O0',False),('O2','-O2',True),('O3','-O3',True)):
        flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns']+(['-flto','-Werror=lto-type-mismatch']if lto else[]);objects=[]
        for part,path in(('root',rootfile),('caller',caller),('setter',setterfile),('driver',driver)):
            obj=O/('native-v32-'+label+'-'+part+'.o');quiet(flags+['-c',str(path),'-o',str(obj)],'native-v32-'+label+'-'+part);objects.append(obj)
        exe=O/('native-v32-'+label);quiet(flags+list(map(str,objects))+['-o',str(exe)],'native-v32-'+label+'-link');q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==0,(label,q.returncode)
        profiles[label]=dict(passed=True,exit=0,translation_units=4,calls=3*count,exe_SHA256=sha(exe));saved[label]=(flags,objects)
    mutations={
     'wrong-translation-kind':('directive->kind == 6','directive->kind == 5'),
     'wrong-actor-Y':('y = actor->y_position;','y = actor->x_position;'),
     'wrong-linked-X':('x = (f32)linked->x;','x = (f32)linked->y;'),
     'wrong-negated-rotation':('(-dx * sine)','(dx * sine)'),
     'wrong-angle-discriminator':('angleEvent->kind == 7','angleEvent->kind == 6'),
     'radians-not-captured':('sine = cbfd_math_sin(dy);','sine = cbfd_math_sin(D_800C35A4 * D_80096A18);'),
    }
    flags,objects=saved['O2']
    for name,(a,b)in mutations.items():
        assert a in root,name;bad=O/('native-v32-bad-'+name+'.c');bad.write_text('#include "native-sdk-v32.h"\n'+root.replace(a,b).replace('void '+FN,'__attribute__((noinline,noclone)) void '+FN,1));obj=bad.with_suffix('.o');quiet(flags+['-c',str(bad),'-o',str(obj)],'native-v32-bad-'+name+'-compile');exe=O/('native-v32-bad-'+name);quiet(flags+[str(obj),*map(str,objects[1:]),'-o',str(exe)],'native-v32-bad-'+name+'-link');q=subprocess.run([str(exe)],capture_output=True);assert q.returncode in(4,5),(name,'defined control must return mismatch code',q.returncode);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,vectors=count,total_calls=9*count,profiles=profiles,effective_defined_C_controls=controls,actual_SDK32_root_caller_setter_driver_translation_units=4,actual_setter_body_unchanged_separate_TU=True,opaque_provider_bridges_preserve_typed_API_and_log_order=True,explicit_big_endian_scalar_and_pointer_codec=True,all18352_public_bytes_and_helper_arguments_compared=True,real30_element_rows_and_shared_typed_track_arrays=True,high_count_byte_paths_return_before_out_of_row_access=True,actual_contiguous_typed_bank_canaries=True,strict_aliasing_UBSan_traps_fatal_LTO_type_mismatch=True,no_output_masks=True,hardware_gameplay_or_physical_guest_stack_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
