"""SDK32 finite vectors through separate callback, dispatcher and provider TUs."""
from tools.tests.game_segment_emitter_150b6110_match_model import *
from tools.tests.game_segment_emitter_150b6110_match_sdk import PINS
from tools.tests.test_game_projected_packet_draw import native_command
import re
PROVIDER=r'''#include "native-v45d.h"
CbfdRecordStorage cbfd_record;CbfdActor cbfd_actor;u8 cbfd_output[160];u32 cbfd_trace[1281],cbfd_seed,cbfd_mode;
f32 D_8009FCBC,D_8009FCC0,D_8009FCC4,D_8009FCC8,D_800BE9A4;s32 D_800BE9E4;
void(*D_8008A4E8[73])(struct260*);void(*D_8008A4C0[1])(struct260*);
static u32 counts[7];static CompositeEffectPosition*first_pointer,*second_pointer;
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static u32 fb(f32 f){u32 v;copy(&v,&f,4);return v;}
static void put(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static void record(u32 t,u32 n,u32 a,u32 b,u32 c,u32 d,u32 e,u32 f,u32 g,u32 h){u32 i=cbfd_trace[0];if(i>=128)cbfd_fail();u32*p=cbfd_trace+1+10*i;p[0]=t;p[1]=n;p[2]=a;p[3]=b;p[4]=c;p[5]=d;p[6]=e;p[7]=f;p[8]=g;p[9]=h;cbfd_trace[0]=i+1;}
static void effect(u32 t,u32 ordinal){
 if(t==0x150ADA68u&&cbfd_mode==1){D_8009FCBC=.5f;D_8009FCC0=.75f;D_800BE9A4=.25f;cbfd_record.body.emitter.accumulator=2.25f;}
 else if(t==0x150ADA20u&&cbfd_mode==2){cbfd_actor.half[0]=(s16)(ordinal*11u-30u);cbfd_actor.half[2]=(s16)(32767u-ordinal);cbfd_actor.half[3]=(s16)(ordinal*23u-50u);}
 else if(t==0x15106F98u){put(cbfd_output+152,ordinal);put(cbfd_output+156,cbfd_mode);
  if(cbfd_mode==3&&ordinal==0)cbfd_record.body.emitter.accumulator=.75f;
  else if(cbfd_mode==4&&ordinal==0)cbfd_record.body.emitter.accumulator=2.5f;
  else if(cbfd_mode==5){cbfd_actor.half[0]=(s16)(ordinal*13u+7u);cbfd_actor.half[2]=(s16)(ordinal*17u-3u);cbfd_actor.half[3]=(s16)(-32000+(s32)ordinal);D_8009FCC8=99.25f;((u8*)&cbfd_record)[12]^=0x55;((u8*)&cbfd_record)[1]^=0xAA;}
 }else if(t==0x151494E0u)put(cbfd_output+148,0x4A);
}
void cbfd_provider_reset(void){for(u32 i=0;i<7;i++)counts[i]=0;first_pointer=second_pointer=0;for(u32 i=0;i<1281;i++)cbfd_trace[i]=0;for(u32 i=0;i<73;i++)D_8008A4E8[i]=0;D_8008A4E8[70]=func_150B6110;D_800BE9E4=0;}
void func_1516972C(struct102*p){(void)p;cbfd_fail();}
void func_151494E0(void*p,u8 command){if(p)cbfd_fail();record(0x151494E0u,2,0,command,0,0,0,0,0,0);effect(0x151494E0u,counts[0]++);}
f32 func_150ADA68(void){record(0x150ADA68u,0,0,0,0,0,0,0,0,0);effect(0x150ADA68u,counts[1]++);return(f32)(cbfd_seed&65535u)/65536.f;}
s32 func_150ADA20(void){static const u32 v[]={0,255,0xFFFFFFFFu,0x80000000u,128,129,257,0x7FFFFFFFu};u32 i=counts[2]++;record(0x150ADA20u,0,0,0,0,0,0,0,0,0);effect(0x150ADA20u,i);return(s32)v[(cbfd_seed+i)%8];}
static f32 trig(u32 t,f32 angle,u32 ordinal){static const f32 v[]={0.f,-0.f,.5f,-1.f,1.5f,-.75f,2.f};record(t,1,fb(angle),0,0,0,0,0,0,0);return v[(cbfd_seed+ordinal+(t==0x15047D60u))%7];}
void func_1514373C(f32 angle,f32 radius,f32*x,f32*z){u32 i=counts[3]++,token=(i&1)?0x74:0x80;if((u32)z!=(u32)x+8u||((u32)x&3u))cbfd_fail();if(i&1)second_pointer=(CompositeEffectPosition*)x;else first_pointer=(CompositeEffectPosition*)x;
 record(0x1514373Cu,4,fb(angle),fb(radius),token,token+8,0,0,0,0);f32 co=trig(0x15047C00u,angle,counts[4]++),si=trig(0x15047D60u,angle,counts[5]++);*x=radius*si;*z=radius*co;
}
static int disjoint(const void*a,u32 n,const void*b,u32 k){u32 p=(u32)a,q=(u32)b;return p+n>p&&q+k>q&&(p+n<=q||q+k<=p);}
void *func_15106F98(CompositeEffectPosition*a,CompositeEffectPosition*b,s32 subdivisions,SegmentPacket150B6110*p,f32 width,u8 mode,u8 group,s32 category){u8 packet[48];u32 i=counts[6]++;
 if(a!=first_pointer||b!=second_pointer||!disjoint(a,12,b,12)||!disjoint(a,12,p,48)||!disjoint(b,12,p,48)||((u32)p&3u))cbfd_fail();
 record(0x15106F98u,8,0x80,0x74,(u32)subdivisions,0x8C,fb(width),mode,group,(u32)category);
 for(u32 j=0;j<3;j++){u32 v;copy(&v,(const u8*)a+4*j,4);put(cbfd_output+4*j,v);copy(&v,(const u8*)b+4*j,4);put(cbfd_output+12+4*j,v);}
 copy(packet,(const void*)p,sizeof*p);copy(cbfd_output+24,packet,48);
 for(u32 j=0;j<5;j++){u32 v;copy(&v,packet+4*j,4);put(cbfd_output+24+4*j,v);}
 for(u32 j=0;j<5;j++){u16 v;copy(&v,packet+20+2*j,2);cbfd_output[44+2*j]=(u8)(v>>8);cbfd_output[45+2*j]=(u8)v;}
 for(u32 j=0;j<2;j++){u32 v;copy(&v,packet+32+4*j,4);put(cbfd_output+56+4*j,v);}
 effect(0x15106F98u,i);if(cbfd_mode==6){p->parameters[1]=12.25f;p->state^=0x80;}return 0;
}
'''
DRIVER=r'''#include "native-v45d.h"
static u8 vectors[16u*1024u*1024u],scratch[276],transcript[5124];static f32*const globals[5]={&D_8009FCBC,&D_8009FCC0,&D_8009FCC4,&D_8009FCC8,&D_800BE9A4};
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static u32 little(const u8*p){return(u32)p[0]|((u32)p[1]<<8)|((u32)p[2]<<16)|((u32)p[3]<<24);}
static void put(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static int cmp(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 1;return 0;}
static s32 syscall3(s32 n,s32 a,s32 b,s32 c){s32 v;__asm__ volatile("int $0x80":"=a"(v):"0"(n),"b"(a),"c"(b),"d"(c):"memory","cc");return v;}
void cbfd_fail(void){syscall3(1,4,0,0);__builtin_unreachable();}
static void decode(const u8*p){copy(&cbfd_record,p,sizeof cbfd_record);copy(&cbfd_actor,p+64,sizeof cbfd_actor);u32 v=be(p+44);copy(&cbfd_record.body.emitter.accumulator,&v,4);cbfd_record.body.emitter.actor=(u8*)&cbfd_actor;cbfd_record.body.header.unkE=(s16)(((u32)p[14]<<8)|p[15]);
 for(u32 j=0;j<5;j++){cbfd_actor.half[j]=(s16)(((u32)p[64+2*j]<<8)|p[65+2*j]);v=be(p+96+4*j);copy(globals[j],&v,4);}copy(cbfd_output,p+116,160);cbfd_provider_reset();}
static void encode(u8*p){if(cbfd_record.body.emitter.actor!=(u8*)&cbfd_actor)cbfd_fail();copy(p,&cbfd_record,sizeof cbfd_record);put(p+40,0x40000);u32 v;copy(&v,&cbfd_record.body.emitter.accumulator,4);put(p+44,v);u16 h=(u16)cbfd_record.body.header.unkE;p[14]=(u8)(h>>8);p[15]=(u8)h;copy(p+64,&cbfd_actor,sizeof cbfd_actor);
 for(u32 j=0;j<5;j++){h=(u16)cbfd_actor.half[j];p[64+2*j]=(u8)(h>>8);p[65+2*j]=(u8)h;copy(&v,globals[j],4);put(p+96+4*j,v);}copy(p+116,cbfd_output,160);static const u8 pad[]={30,31,45,46,47};for(u32 j=0;j<sizeof pad;j++)p[116+24+pad[j]]=0;for(u32 j=0;j<1281;j++)put(transcript+4*j,cbfd_trace[j]);}
__attribute__((used,externally_visible)) int cbfd_native_run(void){s32 fd,got;u32 length,total=0,count=0,runs=0;const u8*p,*end;fd=syscall3(5,(s32)(u32)"VECTOR_PATH",0,0);if(fd<0)return 2;got=syscall3(19,fd,0,2);if(got<=0||(u32)got>sizeof vectors)return 2;length=(u32)got;if(syscall3(19,fd,0,0)<0)return 2;
 while(total<length){got=syscall3(3,fd,(s32)(u32)(vectors+total),(s32)(length-total));if(got<=0)return 2;total+=(u32)got;}if(syscall3(6,fd,0,0)<0)return 2;p=vectors;end=p+length;
 while(p<end){if((size_t)(end-p)<5684)return 2;for(unsigned form=0;form<3;form++){cbfd_seed=little(p);cbfd_mode=little(p+4);decode(p+8);cbfd_run(form);encode(scratch);if(cmp(scratch,p+284,276)||cmp(transcript,p+560,5124))return 4;runs++;}p+=5684;count++;}return count==VECTOR_COUNT&&runs==3u*VECTOR_COUNT&&p==end?0:2;}
__asm__(".text\n.globl _start\n.type _start,@function\n_start:\nandl $-16,%esp\ncall cbfd_native_run\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n.size _start,.-_start\n");
'''

def source_parts():
    text=(O/'candidate-v28.c').read_text();a=text.index('typedef struct {\n    f32 parameters[5];');b=text.index('void '+FN+'(struct260 *record)',a);c=text.index('\nvoid func_150B6450(',b);return text[a:b],text[b:c].strip()+'\n'
def native_wire(m,c):
    assert read(m,c.record+40)==c.actor
    w=bytearray(wire(m,c,True))
    for i in PADDING:w[116+24+i]=0
    return bytes(w)
def vectors():
    p=O/'native-vectors-v45d.bin';assert not p.exists();truth=struct.unpack('>208I',(O/'original-target.bin').read_bytes());count=0
    with p.open('wb')as f:
        for c in cases():
            if not math.isfinite(floating(c.accumulator)):continue
            initial=fixture(c);end,calls,snapshots=reference(initial,c);compare(truth,c,initial);trace=[len(calls)]+[0]*1280
            for i,(t,args)in enumerate(calls):
                args=list(args);home=c.stack+c.phase-200
                if t==POINT:args[2]-=home;args[3]-=home
                elif t==CREATE:args[0]-=home;args[1]-=home;args[3]-=home
                trace[1+10*i:1+10*i+10]=[t,len(args),*args,*([0]*(8-len(args)))]
            assert len(trace)==1281
            f.write(struct.pack('<II',U(c.seed),c.mode)+native_wire(initial,c)+native_wire(end,c)+struct.pack('>1281I',*trace));count+=1
    assert count==1177 and p.stat().st_size==count*5684
    v=dict(passed=True,cases=count,bytes=p.stat().st_size,record_bytes=5684,wire_bytes=276,transcript_bytes=5124,SHA256=sha(p),packet_padding_only_excluded=list(PADDING));(O/'vectors-v45d.json').write_text(json.dumps(v,indent=2)+'\n');return v
def compile_one(source,obj,opt,label):
    flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-fsanitize=float-cast-overflow']
    if opt!='-O0':flags+=['-flto','-Werror=lto-type-mismatch']
    q=subprocess.run([*flags,'-I',O.relative_to(R).as_posix(),'-c',source.relative_to(R).as_posix(),'-o',obj.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return flags
def link(objects,exe,flags,label):
    q=subprocess.run([*flags,'-Werror=lto-type-mismatch',*[p.relative_to(R).as_posix()for p in objects],'-o',exe.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr)
def main():
    dest=O/'native-v45d.json';assert not dest.exists()
    for n in('model-v42b','owner-sdk-v43b','objects-v44'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    v=vectors();prefix,fragment=source_parts();pins='\n'.join('typedef char cbfd_pin_'+str(i)+'[('+expr.replace('offsetof(','__builtin_offsetof(')+')?1:-1];'for i,(_,expr)in enumerate(PINS))
    header='#ifndef CBFD_SEGMENT_NATIVE45_H\n#define CBFD_SEGMENT_NATIVE45_H\n#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\ntypedef struct{f32 x,y,z;} CompositeEffectPosition;\n'+prefix+'''
void func_150B6110(struct260*);void func_15149264(struct260*);void cbfd_run(unsigned);
typedef struct{SegmentRecord150B6110 body;u8 tail[12];} CbfdRecordStorage;typedef struct{s16 half[5];u8 tail[22];} CbfdActor;
extern CbfdRecordStorage cbfd_record;extern CbfdActor cbfd_actor;extern u8 cbfd_output[160];extern u32 cbfd_trace[1281],cbfd_seed,cbfd_mode;extern s32 D_800BE9E4;
extern void(*D_8008A4E8[73])(struct260*);extern void(*D_8008A4C0[1])(struct260*);void func_1516972C(struct102*);void cbfd_provider_reset(void);void cbfd_fail(void)__attribute__((noreturn));f32 func_150ADA68(void);s32 func_150ADA20(void);
'''+pins+'\ntypedef char cbfd_storage_pin[(sizeof(CbfdRecordStorage)==64&&sizeof(CbfdActor)==32)?1:-1];\n#endif\n'
    (O/'native-v45d.h').write_text(header);(O/'native-root-v45d.c').write_text('#include "native-v45d.h"\n'+fragment);(O/'native-provider-v45d.c').write_text(PROVIDER)
    caller=(B/'conker/src/game/done/game_1765E0.c').read_text();a=caller.index('void func_15149264(');b=caller.index('\nvoid func_15149318(',a);caller=caller[a:b].replace('func_1516972C(arg0);','func_1516972C((struct102*)arg0);')
    caller+='\nvoid cbfd_run(unsigned form){struct260*p=&cbfd_record.body.header;if(form==0){func_150B6110(p);return;}if(form==1){func_15149264(p);return;}{void(*volatile callback)(struct260*)=D_8008A4E8[70];callback(p);}}\n'
    (O/'native-caller-v45d.c').write_text('#include "native-v45d.h"\n'+caller);(O/'native-driver-v45d.c').write_text(DRIVER.replace('VECTOR_PATH',(O/'native-vectors-v45d.bin').relative_to(R).as_posix()).replace('VECTOR_COUNT',str(v['cases'])))
    runs=[];shared={}
    for opt,label in(('-O0','O0'),('-O2','O2-LTO'),('-O3','O3-LTO')):
        objects=[]
        for name in('root','provider','caller','driver'):
            obj=O/('native-'+label+'-'+name+'-v45d.o');flags=compile_one(O/('native-'+name+'-v45d.c'),obj,opt,'native-'+label+'-'+name+'-v45d');objects.append(obj)
        exe=O/('native-'+label+'-v45d');link(objects,exe,flags,'native-'+label+'-link-v45d');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.returncode,q.stdout+q.stderr)
        runs.append(dict(profile=label,cases=v['cases'],calls=3*v['cases'],exit=0,exe_SHA256=sha(exe)));shared[label]=(objects,flags);print(json.dumps(dict(stage='native_passed',profile=label,calls=3*v['cases'])),flush=True)
    checked=[];objects,flags=shared['O2-LTO']
    controls=[('state-command','func_151494E0(0, 0x4A)','func_151494E0(0, 0x4B)'),('state-gate','actor[0x14] == 1','actor[0x14] == 2'),('descriptor','packet.duration = 40','packet.duration = 41'),('angle','% 129U + 64','% 129U + 65'),('threshold','emitter->accumulator > 1.0f','emitter->accumulator >= 1.0f'),('context','1, ((u8 *)record)[0xC], ((u8 *)record)[1]','1, ((u8 *)record)[1], ((u8 *)record)[0xC]')]
    for name,a,b in controls:
        assert a in fragment,name;p=O/('native-control-'+name+'-v45d.c');p.write_text('#include "native-v45d.h"\n'+fragment.replace(a,b));obj=p.with_suffix('.o');compile_one(p,obj,'-O2','native-control-'+name+'-v45d');exe=p.with_suffix('');link([obj,*objects[1:]],exe,flags,'native-control-'+name+'-link-v45d');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);assert q.returncode==4 and not(q.stdout or q.stderr),(name,q.returncode,q.stdout+q.stderr);checked.append(dict(name=name,exit=4,compiled_defined_C_control=True))
    # The provider changes only the actor pointer after a real emission. An
    # unguarded token codec accepts that change; the guarded codec must reject it.
    changed=PROVIDER.replace('effect(0x15106F98u,i);if(cbfd_mode==6)', 'effect(0x15106F98u,i);cbfd_record.body.emitter.actor=cbfd_output;if(cbfd_mode==6)')
    assert changed!=PROVIDER
    p=O/'native-pointer-provider-v45d.c';p.write_text(changed);bad=p.with_suffix('.o');compile_one(p,bad,'-O2','native-pointer-provider-v45d')
    text=(O/'native-driver-v45d.c').read_text();guard='if(cbfd_record.body.emitter.actor!=(u8*)&cbfd_actor)cbfd_fail();';assert text.count(guard)==1
    p=O/'native-unguarded-driver-v45d.c';p.write_text(text.replace(guard,''));unguarded=p.with_suffix('.o');compile_one(p,unguarded,'-O2','native-unguarded-driver-v45d')
    codec_control=[]
    for name,driver,wanted in [('unguarded-mask',unguarded,0),('guarded-identity',objects[3],4)]:
        exe=O/('native-pointer-'+name+'-v45d');link([objects[0],bad,objects[2],driver],exe,flags,'native-pointer-'+name+'-link-v45d');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);assert q.returncode==wanted and not(q.stdout or q.stderr),(name,q.returncode,q.stdout+q.stderr);codec_control.append(dict(name=name,exit=q.returncode,defined_C_pointer_mutation=True))
    row=dict(passed=True,record_pointer_token_requires_actual_object_identity=True,codec_control=codec_control,all_vectors_fresh_after_disjoint_actor_and_equality_fixture_correction=True,vectors=v['cases'],positive_typed_calls=9*v['cases'],translation_units=4,profiles=runs,actual_C_dispatcher_and_direct_and_volatile_forms=True,all24_SDK_pins_in_each_TU=True,strict_aliasing_UBSan_float_cast_traps_fatal_LTO=True,whole64byte_record32byte_actor20byte_globals160byte_output_codecs=True,all276_observed_bytes_and5124_transcript_bytes_equal=True,descriptor_all43_defined_bytes_compared=True,only5_padding_bytes_excluded=list(PADDING),pointer_tokens_only_after_real_identity_alignment_and_disjoint_object_checks=True,full_creator_trig_rng_hardware_FCSR_gameplay_not_claimed=True,controls=checked,vectors_SHA256=v['SHA256'],source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
