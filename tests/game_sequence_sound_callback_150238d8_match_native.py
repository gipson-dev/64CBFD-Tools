"""SDK32 C, actual seven-argument callback ABI and complete big-endian vectors."""
from tools.tests.game_sequence_sound_callback_150238d8_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import body
import re
HEADER=r'''
typedef struct {
 u8 beforeB0[0xB0];s32 current[2];u8 beforeE8[0x30];u8 generation[2];u8 before140[0x56];
 s32 end[2];u8 before458[0x310];u8*values[2];u8 before788[0x328];u8 fading,rate;u8 tail[0x76];
} SoundGlobals18;
typedef struct{u8 before[16];SoundGlobals18 data;u8 after[16];} SoundGlobalsBank18;
typedef struct{u8 before[16];s32 step;u8 after[28];} StepBank18;
typedef struct{u8 before[16];SequenceSoundRecord50D80 data;u8 after[16];} RecordBank18;
typedef struct{u8 before[16];SequenceSoundState50D80 data;u8 after[16];} StateBank18;
typedef struct{s32 volume;u16 sound,retained;s32 callbackValue,pan,cents,mix,tail[2];} SoundOutput18;
typedef struct{u8 before[16];SoundOutput18 data;u8 after[16];} OutputBank18;
typedef struct{u8 before[16];SequenceSoundValues50D80 data[512];u8 after[16];} ValuesBank18;
extern SoundGlobalsBank18 globalBank;extern StepBank18 stepBank;extern RecordBank18 recordBank;
extern StateBank18 stateBank;extern OutputBank18 outputBank;extern ValuesBank18 valueBank;
#define D_800C35B0 (globalBank.data.current)
#define D_800C3640 (globalBank.data.end)
#define D_800C35E8 (globalBank.data.generation)
#define D_800C3958 (globalBank.data.values)
#define D_800C3C88 (globalBank.data.fading)
#define D_800C3C89 (globalBank.data.rate)
#define D_800BE9E4 (stepBank.step)
s32 func_150238D8(SequenceSoundRecord50D80*,s32*,s32*,s32*,s32*,s32*,u16*);
void func_10004074(void*);
s32 cbfd_sound_caller(SequenceSoundRecord50D80*,s32*,s32*,s32*,s32*,s32*,u16*,s32);
_Static_assert(sizeof(void*)==4&&sizeof(SequenceSoundRecord50D80)==48&&sizeof(SequenceSoundState50D80)==16&&sizeof(SequenceSoundValues50D80)==68,"SDK32 target layouts");
_Static_assert(sizeof(SoundGlobals18)==2048&&offsetof(SoundGlobals18,current)==0xB0&&offsetof(SoundGlobals18,generation)==0xE8&&offsetof(SoundGlobals18,end)==0x140,"Actual live global bank");
_Static_assert(offsetof(SoundGlobals18,values)==0x458&&offsetof(SoundGlobals18,fading)==0x788&&offsetof(SoundGlobals18,rate)==0x789,"Actual pointer and fade bytes");
_Static_assert(sizeof(SoundOutput18)==32&&offsetof(SoundOutput18,sound)==4&&offsetof(SoundOutput18,mix)==20,"Distinct typed output objects");
_Static_assert(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__,"Explicit native i386 codec");
'''
DRIVER=r'''
#include "native-sdk-v24.h"
#define WIRE_BYTES 37152u
extern const u8 cbfd_vector_start[],cbfd_vector_end[];
__asm__(".section .rodata\n.globl cbfd_vector_start\ncbfd_vector_start:\n.incbin \"VECTOR_PATH\"\n.globl cbfd_vector_end\ncbfd_vector_end:\n.text\n");
SoundGlobalsBank18 globalBank;StepBank18 stepBank;RecordBank18 recordBank;StateBank18 stateBank;
OutputBank18 outputBank;ValuesBank18 valueBank;
static u8 marker[16],encoded[WIRE_BYTES];static const u8*current;static u32 error,releaseCount;
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static u32 same(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 0;return 1;}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void putbe(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static u32 hostword(const void*p){const u8*b=p;return b[0]|((u32)b[1]<<8)|((u32)b[2]<<16)|((u32)b[3]<<24);}
static void setword(void*p,u32 v){u8*b=p;b[0]=v;b[1]=v>>8;b[2]=v>>16;b[3]=v>>24;}
static void scalar(void*d,u8*w,u32 n,u32 encode){u8*p=d;if(encode){if(n==4)putbe(w,hostword(p));else{w[0]=p[1];w[1]=p[0];}}else if(n==4)setword(p,be(w));else{p[0]=w[1];p[1]=w[0];}}
static void raw(void*d,u8*w,u32 n,u32 encode){if(encode)copy(w,d,n);else copy(d,w,n);}
static void codec(u8*w,u32 encode){
 u8*p=w;u32 i,j;raw(&stepBank,p,48,encode);scalar(&D_800BE9E4,p+16,4,encode);p+=48;
 raw(&globalBank.data,p,2048,encode);
 for(i=0;i<2;i++){
  scalar(D_800C35B0+i,p+0xB0+4*i,4,encode);scalar(D_800C3640+i,p+0x140+4*i,4,encode);
  if(encode){if(!D_800C3958[i])putbe(p+0x458+4*i,0);else{if(D_800C3958[i]!=(u8*)(valueBank.data+256*i))error=3;putbe(p+0x458+4*i,0x180000u+256*68*i);}}
  else{u32 v=be(p+0x458+4*i);if(v!=0&&v!=0x180000u+256*68*i)error=3;D_800C3958[i]=v?(u8*)(valueBank.data+256*i):0;}
 }p+=2048;
 raw(&recordBank,p,80,encode);
 for(i=0;i<=6;i+=2)scalar((u8*)&recordBank.data+i,p+16+i,2,encode);
 scalar(&recordBank.data.volume,p+28,4,encode);scalar(&recordBank.data.flags,p+32,4,encode);
 if(encode){if(recordBank.data.state!=&stateBank.data)error=3;putbe(p+40,0x160000u);}else{if(be(p+40)!=0x160000u)error=3;recordBank.data.state=&stateBank.data;}p+=80;
 raw(&stateBank,p,48,encode);for(i=4;i<=12;i+=2)scalar((u8*)&stateBank.data+i,p+16+i,2,encode);p+=48;
 raw(&outputBank,p,64,encode);scalar(&outputBank.data.volume,p+16,4,encode);scalar(&outputBank.data.sound,p+20,2,encode);scalar(&outputBank.data.retained,p+22,2,encode);
 for(i=8;i<32;i+=4)scalar((u8*)&outputBank.data+i,p+16+i,4,encode);p+=64;
 raw(&valueBank,p,34848,encode);
 for(i=0;i<512;i++)for(j=0;j<4;j++){u32 off=j==3?56:4*j;scalar((u8*)(valueBank.data+i)+off,p+16+68*i+off,4,encode);}p+=34848;
 raw(marker,p,16,encode);p+=16;if(p!=w+WIRE_BYTES)error=3;
}
static void initCanaries(void){u32 i;for(i=0;i<16;i++)globalBank.before[i]=globalBank.after[i]=(u8)(0xA5+i*7);}
static u32 canaries(void){u32 i;for(i=0;i<16;i++)if(globalBank.before[i]!=(u8)(0xA5+i*7)||globalBank.after[i]!=(u8)(0xA5+i*7))return 0;return 1;}
static s32*volumePointer(u32 alias,u32 group){
 if(alias==0||alias==4)return&outputBank.data.volume;if(alias==1)return&recordBank.data.volume;
 if(alias==2)return(s32*)&recordBank.data.flags;if(alias==5)return D_800C35B0+group;if(alias==7)return&D_800BE9E4;error=3;return&outputBank.data.volume;
}
void func_10004074(void*state){if(state!=&stateBank.data)error=6;releaseCount++;putbe(marker,0x13579BDF);stateBank.data.retained0F^=0x55;}
__attribute__((used,externally_visible)) int cbfd_native_run(void){
 const u8*p=cbfd_vector_start;u32 count=0,kind;
 for(;p<cbfd_vector_end;p+=be(p)){
  if(be(p)!=24+2*WIRE_BYTES||p+be(p)>cbfd_vector_end)return 2;
  for(kind=0;kind<3;kind++){
   s32 result,*volume;u16*sound;u32 alias,group;current=p;error=0;releaseCount=0;initCanaries();codec((u8*)(p+24),0);codec(encoded,1);
   if(error||!canaries()||!same(encoded,p+24,WIRE_BYTES))return 3;
   group=be(p+8);alias=be(p+12);volume=volumePointer(alias,group);sound=alias==4?&stateBank.data.remaining:&outputBank.data.sound;if(error)return 3;
   if(kind)result=cbfd_sound_caller(&recordBank.data,&outputBank.data.callbackValue,volume,&outputBank.data.pan,&outputBank.data.cents,&outputBank.data.mix,sound,kind==2);
   else result=func_150238D8(&recordBank.data,&outputBank.data.callbackValue,volume,&outputBank.data.pan,&outputBank.data.cents,&outputBank.data.mix,sound);
   if(error||releaseCount!=be(p+16)||(u32)result!=be(p+20))return 4;
   codec(encoded,1);if(error||!canaries()||!same(encoded,p+24+WIRE_BYTES,WIRE_BYTES))return 5;
  }count++;
 }return count==VECTOR_COUNT&&p==cbfd_vector_end?0:2;
}
__asm__(".text\n.globl _start\n.type _start,@function\n_start:\nandl $-16,%esp\ncall cbfd_native_run\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n.size _start,.-_start\n");
'''
def quiet(cmd,label):
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);p=O/(label+'.log');p.write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,(q.stdout+q.stderr)[-6500:])
def vectors():
    rows=[replace(c,phase=0)for c in cases()if c.alias in(0,1,2,4,5,7)and c.seed%2==0]
    rows +=[Case(remaining=r,fadein=i,fadeout=o,step=t,stop=s,current=x,end=y,fading=f,rate=z,generation=g,channel=j,volume=v,alias=a)for r,i,o,t,s,x,y,f,z,g,j,v,a in((100,30,0,1,0,5,10,0,30,5,255,65535,0),(5,0,30,1,0,5,10,0,30,5,128,65535,0),(20,0,20,0,0,5,10,0,30,5,0,32767,0),(100,0,0,1,1,10,10,0,30,5,0,32767,0),(65535,30,0,-2147483648,0,5,10,1,0,255,255,65535,4),(100,30,15,-2147483648,0,5,10,1,255,5,255,65535,7))]
    truth=struct.unpack('>182I',(O/'original-target.bin').read_bytes());data=bytearray()
    for c in rows:
        initial=fixture(c);m=compare(truth,c);packet=struct.pack('>5I',c.seed,c.group,c.alias,len(m.calls),m.r[2])+wire(initial)+wire(m.memory);data+=struct.pack('>I',len(packet)+4)+packet
    p=O/'native-vectors-v24.bin';assert not p.exists();p.write_bytes(data);(O/'vectors-v24.json').write_text(json.dumps(dict(passed=True,cases=len(rows),vector_bytes=len(data),vector_SHA256=sha(p),literal_original182_words_executed=True,all37152_bytes_and_return_release_count_unmasked=True,compatible_word_aliases_and_sound_timer_halfword_alias=True,cross_width_aliases_guest_only=[3,6,8],source_installed=False,new_matching_credit=0),indent=2)+'\n');return len(rows)
def main():
    dest=O/'native-v24.json';assert not dest.exists();count=vectors();source=(O/'candidate-final-v22.c').read_text();root=body(source,FN);defs=[]
    for name in('SequenceSoundState50D80','SequenceSoundRecord50D80','SequenceSoundValues50D80'):
        ms=re.findall(r'typedef struct\s*\{[^}]*\}\s*'+name+r';',source);assert len(ms)==1;defs.append(ms[0])
    header=O/'native-sdk-v24.h';header.write_text('#include <ultra64.h>\n#include <stddef.h>\n'+''.join(defs)+HEADER)
    rootfile=O/'native-root-v24.c';rootfile.write_text('#include "native-sdk-v24.h"\n'+root.replace('s32 '+FN,'__attribute__((noinline,noclone)) s32 '+FN,1))
    caller=O/'native-caller-v24.c';caller.write_text('#include "native-sdk-v24.h"\n__attribute__((noinline,noclone)) s32 cbfd_sound_caller(SequenceSoundRecord50D80*r,s32*a,s32*v,s32*p,s32*c,s32*m,u16*s,s32 indirect){s32(*volatile selected)(SequenceSoundRecord50D80*,s32*,s32*,s32*,s32*,s32*,u16*)=func_150238D8;return indirect?selected(r,a,v,p,c,m,s):func_150238D8(r,a,v,p,c,m,s);}\n')
    driver=O/'native-driver-v24.c';driver.write_text('#define VECTOR_COUNT '+str(count)+'\n'+DRIVER.replace('VECTOR_PATH',(O/'native-vectors-v24.bin').relative_to(R).as_posix()));profiles={};saved={}
    for label,opt,lto in(('O0','-O0',False),('O2','-O2',True),('O3','-O3',True)):
        flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns']+(['-flto','-Werror=lto-type-mismatch']if lto else[]);objects=[]
        for part,path in(('root',rootfile),('caller',caller),('driver',driver)):
            obj=O/('native-v24-'+label+'-'+part+'.o');quiet(flags+['-c',str(path),'-o',str(obj)],'native-v24-'+label+'-'+part);objects.append(obj)
        exe=O/('native-v24-'+label);quiet(flags+list(map(str,objects))+['-o',str(exe)],'native-v24-'+label+'-link');q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==0,(label,q.returncode);profiles[label]=dict(passed=True,exit=0,translation_units=3,calls=3*count,exe_SHA256=sha(exe));saved[label]=(flags,objects)
    mutations={'release-argument':('func_10004074(state)','func_10004074(record)'),'sequence-end-equality':('>= D_800C3640','> D_800C3640'),'Y-offset':('values->verticalOffset + values->y','values->y'),'fadeout-product':('baseVolume * (u32)remaining','baseVolume * ((u32)remaining + 1U)'),'fadein-wrap':('(u32)duration - (u32)remaining','(u32)duration + (u32)remaining'),'sentinel':('remaining != 0xFFFF','remaining != 0xFFFE'),'fade-divisor':('/ 30U','/ 31U')};controls=[];flags,objects=saved['O2']
    for name,(a,b)in mutations.items():
        assert a in root,name;bad=O/('native-v24-bad-'+name+'.c');bad.write_text('#include "native-sdk-v24.h"\n'+root.replace(a,b).replace('s32 '+FN,'__attribute__((noinline,noclone)) s32 '+FN,1));obj=bad.with_suffix('.o');quiet(flags+['-c',str(bad),'-o',str(obj)],'native-v24-bad-'+name+'-compile');exe=O/('native-v24-bad-'+name);quiet(flags+[str(obj),*map(str,objects[1:]),'-o',str(exe)],'native-v24-bad-'+name+'-link');q=subprocess.run([str(exe)],capture_output=True);assert q.returncode in(4,5),(name,q.returncode);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,vectors=count,total_calls=9*count,profiles=profiles,effective_defined_C_controls=controls,actual_SDK32_root_caller_driver_translation_units=3,explicit_big_endian_scalar_pointer_codec_and_full_bank_canaries=True,all37152_bytes_release_argument_and_count_return_checked=True,real256_element_typed_value_rows=True,strict_aliasing_UBSan_traps_fatal_LTO_type_mismatch=True,no_output_masks=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
