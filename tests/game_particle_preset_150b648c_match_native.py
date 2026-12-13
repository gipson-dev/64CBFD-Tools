"""Four real SDK32 TUs, complete-object codecs and read-only oracle vectors."""
from tools.tests.game_particle_preset_150b648c_match_model import *
from tools.tests.game_particle_preset_150b648c_match_sdk import PINS
from tools.tests.test_game_projected_packet_draw import native_command
import re
PROVIDER=r'''#include "native-v18.h"
vertex D_8009FC3C[3];f32 D_8009FC60[3],D_8009FC6C[3],D_8009FC78[3];
s16 D_8009FC84[5],D_8009FC8E[3][2];f32 D_8009A220[65];
f32 D_8009FCCC,D_8009FCD0,D_8009FCD4,D_8009FCD8,D_8009FCDC,D_8009FCE0,D_8009FCE4;
u8 cbfd_output[128];u32 cbfd_trace[37],cbfd_mode;vertex *cbfd_direction_pointer;
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static void put(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static void record(u32 t,u32 n,u32 a,u32 b,u32 c,u32 d){u32 i=cbfd_trace[0];if(i>=6)cbfd_fail();u32*p=cbfd_trace+1+6*i;p[0]=t;p[1]=n;p[2]=a;p[3]=b;p[4]=c;p[5]=d;cbfd_trace[0]=i+1;}
f32 func_151423D8(u8 angle){u32 i=(angle&64)?64-(angle&63):angle&63;record(0x151423D8u,1,angle,0,0,0);if((angle&192)==0||(angle&192)==192)return D_8009A220[i];return-D_8009A220[i];}
void func_15143794(s16 heading,s16 pitch,f32 radius,vertex*direction){u32 value;copy(&value,&radius,4);record(0x15143794u,4,(u32)(s32)heading,(u32)(s32)pitch,value,0x30);cbfd_direction_pointer=direction;
 f32 a=func_151423D8((u8)heading),b=func_151423D8((u8)(heading-64)),c=func_151423D8((u8)pitch),d=func_151423D8((u8)(pitch-64));f32 r=radius*c;direction->x=r*b;direction->y=-radius*d;direction->z=r*a;
}
u8 *func_150B3F5C(f32*source,vertex*position,s16 count){
 const f32(*complete)[16]=(const f32(*)[16])source;u8 packet[64],point[12];u32 v;u16 h;u32 p=(u32)source,q=(u32)position;
 if((p&3)||(q&3)||p+64<=p||q+12<=q||!((p+64<=q)||(q+12<=p)))cbfd_fail();
 if(cbfd_direction_pointer&&(void*)cbfd_direction_pointer!=(void*)complete)cbfd_fail();
 record(0x150B3F5Cu,3,0x30,0x24,(u32)(s32)count,0);copy(packet,(const void*)complete,sizeof*complete);copy(point,(const void*)position,sizeof*position);
 copy(cbfd_output+16,packet,64);
 {static const u8 offsets[]={0,4,8,12,20,24,32,40,44,60};for(u32 i=0;i<sizeof offsets;i++){u32 at=offsets[i];copy(&v,packet+at,4);put(cbfd_output+16+at,v);}}
 for(u32 i=0;i<2;i++){u32 at=i?54:38;copy(&h,packet+at,2);cbfd_output[16+at]=(u8)(h>>8);cbfd_output[17+at]=(u8)h;}
 for(u32 i=0;i<3;i++){copy(&v,point+4*i,4);put(cbfd_output+80+4*i,v);}
 put(cbfd_output+92,(u32)(s32)count);put(cbfd_output+96,cbfd_mode);
 if(cbfd_mode==2){D_8009FCCC=37.25f;D_8009A220[22]=-.75f;}
 return cbfd_mode?cbfd_output+16:0;
}
'''
CALLER=r'''#include "native-v18.h"
typedef void(*PresetCallback)(u8);
static PresetCallback callbacks[1]={func_150B648C};
void cbfd_run(unsigned form,u8 preset){if(form==0){func_150B648C(preset);return;}if(form==1){callbacks[0](preset);return;}{PresetCallback volatile callback=callbacks[0];callback(preset);}}
'''
DRIVER=r'''#include "native-v18.h"
static u8 pool[3136],vector_storage[16u*1024u*1024u],scratch[3524],trace_scratch[148];
static f32*const scalars[7]={&D_8009FCCC,&D_8009FCD0,&D_8009FCD4,&D_8009FCD8,&D_8009FCDC,&D_8009FCE0,&D_8009FCE4};
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static u32 little(const u8*p){return(u32)p[0]|((u32)p[1]<<8)|((u32)p[2]<<16)|((u32)p[3]<<24);}
static u16 half(const u8*p){return(u16)(((u32)p[0]<<8)|p[1]);}
static void put(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static int cmp(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 1;return 0;}
static s32 syscall3(s32 n,s32 a,s32 b,s32 c){s32 v;__asm__ volatile("int $0x80":"=a"(v):"0"(n),"b"(a),"c"(b),"d"(c):"memory","cc");return v;}
void cbfd_fail(void){syscall3(1,4,0,0);__builtin_unreachable();}
static void decode_array(void*object,const u8*p,u32 n){for(u32 i=0;i<n;i+=4){u32 v=be(p+i);copy((u8*)object+i,&v,4);}}
static void encode_array(u8*p,const void*object,u32 n){for(u32 i=0;i<n;i+=4){u32 v;copy(&v,(const u8*)object+i,4);put(p+i,v);}}
static void decode(const u8*p,u32 mode){u32 v;u16 h;copy(pool,p,sizeof pool);decode_array((void*)&D_8009FC3C,p,36);decode_array((void*)&D_8009FC60,p+36,12);decode_array((void*)&D_8009FC6C,p+48,12);decode_array((void*)&D_8009FC78,p+60,12);
 for(u32 i=0;i<5;i++){h=half(p+72+2*i);copy((u8*)&D_8009FC84+2*i,&h,2);}for(u32 i=0;i<6;i++){h=half(p+82+2*i);copy((u8*)&D_8009FC8E+2*i,&h,2);}
 for(u32 i=0;i<7;i++){v=be(p+144+4*i);copy(scalars[i],&v,4);}decode_array((void*)&D_8009A220,p+3136,260);copy(cbfd_output,p+3396,128);cbfd_mode=mode;cbfd_direction_pointer=0;for(u32 i=0;i<37;i++)cbfd_trace[i]=0;
}
static void encode(u8*p){u32 v;u16 h;copy(p,pool,sizeof pool);encode_array(p,(const void*)&D_8009FC3C,36);encode_array(p+36,(const void*)&D_8009FC60,12);encode_array(p+48,(const void*)&D_8009FC6C,12);encode_array(p+60,(const void*)&D_8009FC78,12);
 for(u32 i=0;i<5;i++){copy(&h,(const u8*)&D_8009FC84+2*i,2);p[72+2*i]=h>>8;p[73+2*i]=h;}for(u32 i=0;i<6;i++){copy(&h,(const u8*)&D_8009FC8E+2*i,2);p[82+2*i]=h>>8;p[83+2*i]=h;}
 for(u32 i=0;i<7;i++){copy(&v,scalars[i],4);put(p+144+4*i,v);}encode_array(p+3136,(const void*)&D_8009A220,260);copy(p+3396,cbfd_output,128);
 {static const u8 padding[]={17,18,19,29,30,31,37,57,58,59};for(u32 i=0;i<sizeof padding;i++)p[3396+16+padding[i]]=0;}
 for(u32 i=0;i<37;i++)put(trace_scratch+4*i,cbfd_trace[i]);
}
__attribute__((used,externally_visible)) int cbfd_native_run(void){s32 fd,got;u32 length,total=0,count=0,runs=0;const u8*p,*end;
 fd=syscall3(5,(s32)(u32)"VECTOR_PATH",0,0);if(fd<0)return 2;got=syscall3(19,fd,0,2);if(got<=0||(u32)got>sizeof vector_storage)return 2;length=(u32)got;if(syscall3(19,fd,0,0)<0)return 2;
 while(total<length){got=syscall3(3,fd,(s32)(u32)(vector_storage+total),(s32)(length-total));if(got<=0)return 2;total+=(u32)got;}if(syscall3(6,fd,0,0)<0)return 2;p=vector_storage;end=p+length;
 while(p<end){if((size_t)(end-p)<7204)return 2;for(unsigned form=0;form<3;form++){decode(p+8,little(p+4));cbfd_run(form,(u8)little(p));encode(scratch);if(cmp(scratch,p+3532,3524)||cmp(trace_scratch,p+7056,148))return 4;runs++;}p+=7204;count++;}
 return count==VECTOR_COUNT&&runs==3u*VECTOR_COUNT&&p==end?0:2;
}
__asm__(".text\n.globl _start\n.type _start,@function\n_start:\nandl $-16,%esp\ncall cbfd_native_run\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n.size _start,.-_start\n");
'''
def extract():
    source=(O/'candidate-v11.c').read_text();at=source.index('void '+FN+'(u8 preset)');end=source.index('\ns32 func_150B66DC',at);fragment=source[at:end].rstrip()+'\n';start=source.index('/* A complete 64-byte source packet;');return source[start:at],fragment
def compile_one(source,obj,opt,label):
    flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-fsanitize=float-cast-overflow']
    if opt!='-O0':flags+=['-flto','-Werror=lto-type-mismatch']
    q=subprocess.run([*flags,'-I',O.relative_to(R).as_posix(),'-c',source.relative_to(R).as_posix(),'-o',obj.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return flags
def link(objects,exe,flags,label):
    q=subprocess.run([*flags,'-Werror=lto-type-mismatch',*[p.relative_to(R).as_posix()for p in objects],'-o',exe.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr)
def vectors():
    p=O/'native-vectors-v18.bin';assert not p.exists();truth=struct.unpack('>148I',(O/'original-target.bin').read_bytes());count=0
    with p.open('wb')as f:
        for c in cases():
            if(c.preset&255)>=3:continue
            initial=fixture(c);end,calls,snapshot,value=reference(initial,c);compare(truth,c,initial);trace=[len(calls)]+[0]*36
            for i,(target,args)in enumerate(calls):
                args=list(args)
                if target==DIRECTION:assert args[3]==c.stack+c.phase-112+48;args[3]=0x30
                elif target==CREATE:assert args[:2]==[c.stack+c.phase-112+48,c.stack+c.phase-112+36];args[:2]=[0x30,0x24]
                assert len(args)<=4;trace[1+6*i:1+6*i+6]=[target,len(args),*args,*([0]*(4-len(args)))]
            f.write(struct.pack('<II',U(c.preset),c.mode)+wire(initial,c,native=True)+wire(end,c,native=True)+struct.pack('>37I',*trace));count+=1
    assert count==1164 and p.stat().st_size==7204*count
    row=dict(passed=True,cases=count,record_bytes=7204,wire_bytes=3524,trace_bytes=148,readonly_vector_file=p.name,SHA256=sha(p),bytes=p.stat().st_size,all_vectors_from_independent_original_checked_reference=True,native_padding_excluded_only_at_declared10_bytes=list(PADDING))
    (O/'vectors-v18.json').write_text(json.dumps(row,indent=2)+'\n');return row
def main():
    dest=O/'native-v18.json';assert not dest.exists()
    for n in('model-v13','owner-sdk-v14','objects-v15b'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    reuse=False;v=vectors()
    prefix,fragment=extract();pins='\n'.join('typedef char cbfd_pin_'+str(i)+'[('+expr.replace('offsetof(','__builtin_offsetof(')+')?1:-1];'for i,(_,expr)in enumerate(PINS))
    header='''#ifndef CBFD_PRESET_NATIVE18_H
#define CBFD_PRESET_NATIVE18_H
#include <ultra64.h>
#include "structs.h"
#include <stddef.h>
'''+prefix+'''
void func_150B648C(u8);void cbfd_run(unsigned,u8);
extern vertex D_8009FC3C[3];extern f32 D_8009FC60[3],D_8009FC6C[3],D_8009FC78[3],D_8009A220[65];extern s16 D_8009FC84[5],D_8009FC8E[3][2];
extern u8 cbfd_output[128];extern u32 cbfd_trace[37],cbfd_mode;extern vertex*cbfd_direction_pointer;
void cbfd_fail(void) __attribute__((noreturn));
'''+pins+'\n#endif\n'
    (O/'native-v18.h').write_text(header);root=O/'native-root-v18.c';root.write_text('#include "native-v18.h"\n'+fragment);(O/'native-provider-v18.c').write_text(PROVIDER);(O/'native-caller-v18.c').write_text(CALLER);(O/'native-driver-v18.c').write_text(DRIVER.replace('VECTOR_PATH',(O/'native-vectors-v18.bin').relative_to(R).as_posix()).replace('VECTOR_COUNT',str(v['cases'])))
    runs=[];shared={}
    for opt,label in(('-O0','O0'),('-O2','O2-LTO'),('-O3','O3-LTO')):
        objects=[]
        for name in('root','provider','caller','driver'):
            obj=O/('native-'+label+'-'+name+'-v18.o');flags=compile_one(O/('native-'+name+'-v18.c'),obj,opt,'native-'+label+'-'+name+'-v18');objects.append(obj)
        exe=O/('native-'+label+'-v18');link(objects,exe,flags,'native-'+label+'-link-v18');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.returncode,q.stdout+q.stderr)
        runs.append(dict(profile=label,cases=v['cases'],typed_calls=3*v['cases'],exit=0,exe_SHA256=sha(exe)));shared[label]=(objects,flags);print(json.dumps(dict(stage='native_profile_passed',profile=label,typed_calls=3*v['cases'])),flush=True)
    controls=[('first-angle','func_151423D8(0xAA)','func_151423D8(0xAB)'),('direction-scale','* 10.0f','* 11.0f'),('default-heading','func_15143794(24, 15,','func_15143794(25, 15,'),('radius','9.34999943f','9.25f'),('header-byte','packet.fields.field10 = 4;','packet.fields.field10 = 5;'),('header-halfword','packet.fields.field26 = 255;','packet.fields.field26 = 254;'),('count-column','D_8009FC8E[preset][0]','D_8009FC8E[preset][1]'),('table-position','D_8009FC3C[preset]','D_8009FC3C[(preset + 1U) % 3U]'),('preset-gate','preset == 0','preset == 1'),('float-field','packet.fields.field14 = D_8009FCD8;','packet.fields.field14 = D_8009FCDC;')]
    checked=[];objects,flags=shared['O2-LTO']
    for name,a,b in controls:
        assert a in fragment,name;p=O/('native-control-'+name+'-v18.c');p.write_text('#include "native-v18.h"\n'+fragment.replace(a,b));obj=p.with_suffix('.o');compile_one(p,obj,'-O2','native-control-'+name+'-v18');exe=p.with_suffix('');link([obj,*objects[1:]],exe,flags,'native-control-'+name+'-link-v18');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);assert q.returncode==4 and not(q.stdout or q.stderr),(name,q.returncode,q.stdout+q.stderr);checked.append(dict(name=name,defined_C_control=True,exit=4))
    row=dict(passed=True,vector_generation_explicitly_reused_under_recorded_hash=reuse,vectors=v['cases'],positive_typed_calls=9*v['cases'],profiles=runs,typed_translation_units=4,three_direct_indirect_volatile_call_forms=True,strict_aliasing_UBSan_float_cast_traps_fatal_LTO=True,actual_SDK19_pins_in_every_TU=True,complete64byte_packet_array_and12byte_vertex_codecs=True,complete_named_global_objects_encoded_from_their_whole_object_bases=True,all3524_observed_bytes_plus148_transcript_bytes_equal=True,ten_declared_padding_bytes_only_excluded_from_native_values=list(PADDING),pointer_role_canonicalization_only_after_actual_same_object_identity_and_disjoint_object_checks=True,physical_global_adjacency_not_claimed=True,native_valid_presets=[0,1,2],native_private_stack_hardware_FCSR_and_actual_creator_allocation_not_claimed=True,readonly_vectors=v['readonly_vector_file'],vectors_SHA256=v['SHA256'],source_fragment_SHA256=hashlib.sha256(fragment.encode()).hexdigest(),defined_C_controls=checked,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='defined_C_controls'}),flush=True)
if __name__=='__main__':main()
