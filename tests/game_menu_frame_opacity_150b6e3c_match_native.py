"""Run the actual C through four SDK32 translation units and explicit wire codecs."""
from tools.tests.game_menu_frame_opacity_150b6e3c_match_model import *
from tools.tests.game_menu_frame_opacity_150b6e3c_match_sdk import PINS
from tools.tests.test_game_projected_packet_draw import native_command
import re

PROVIDER=r'''#include "native-v20.h"
s32 D_800BE9E4;u8 D_80091918[16],cbfd_initial_image[16];
MenuCallback D_8008CA20[11]={[5]=func_150B6E3C};
'''
CALLER=r'''#include "native-v20.h"
void cbfd_run(unsigned mode,void *record){
 if(mode==0)func_150B6E3C(record);
 else if(mode==1)D_8008CA20[5](record);
 else {MenuCallback volatile callback=D_8008CA20[5];callback(record);}
}
'''
DRIVER=r'''#include "native-v20.h"
typedef struct {u8 lower[16];SlidingMenuRecord150B6E3C record;u8 remainder[0xF0-0x48];u8 upper[16];} Banks;
_Static_assert(sizeof(Banks)==272&&offsetof(Banks,record)==16,"complete typed bank");
static Banks banks;static u8 scratch[276],vector_storage[8u*1024u*1024u];
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static u32 be(const u8*p,u32 n){u32 v=0;while(n--)v=(v<<8)|*p++;return v;}
static void put(u8*p,u32 v,u32 n){while(n){p[--n]=(u8)v;v>>=8;}}
static int cmp(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 1;return 0;}
static s32 syscall3(s32 n,s32 a,s32 b,s32 c){s32 v;__asm__ volatile("int $0x80":"=a"(v):"0"(n),"b"(a),"c"(b),"d"(c):"memory","cc");return v;}
static void die(int n){syscall3(1,n,0,0);__builtin_unreachable();}
static void decode(const u8*p){u32 word;
 copy(&banks,p,272);
 if(be(p+16+0x10,4)==0x50000)banks.record.image=cbfd_initial_image;
 else if(be(p+16+0x10,4)==0x80091918u)banks.record.image=D_80091918;
 else die(2);
 banks.record.frameGate=(s32)be(p+16+0x18,4);banks.record.targetY=(s32)be(p+16+0x1C,4);banks.record.transitionPhase=(s32)be(p+16+0x20,4);
 banks.record.frameCursor=(s16)be(p+16+0x26,2);word=be(p+16+0x30,4);copy(&banks.record.yPosition,&word,4);
 banks.record.width=(s16)be(p+16+0x3C,2);banks.record.height=(s16)be(p+16+0x3E,2);D_800BE9E4=(s32)be(p+272,4);
}
static void encode(u8*p){u32 word,image;
 if(banks.record.image==(void*)cbfd_initial_image)image=0x50000;
 else if(banks.record.image==(void*)D_80091918)image=0x80091918u;
 else die(4);
 copy(p,&banks,272);put(p+16+0x10,image,4);put(p+16+0x18,(u32)banks.record.frameGate,4);put(p+16+0x1C,(u32)banks.record.targetY,4);put(p+16+0x20,(u32)banks.record.transitionPhase,4);
 put(p+16+0x26,(u16)banks.record.frameCursor,2);copy(&word,&banks.record.yPosition,4);put(p+16+0x30,word,4);
 put(p+16+0x3C,(u16)banks.record.width,2);put(p+16+0x3E,(u16)banks.record.height,2);put(p+272,(u32)D_800BE9E4,4);
}
__attribute__((used,externally_visible)) int cbfd_native_run(void){s32 fd,got;u32 total=0,length,count=0,runs=0;const u8*p,*end;
 fd=syscall3(5,(s32)(u32)"VECTOR_PATH",0,0);if(fd<0)return 2;got=syscall3(19,fd,0,2);if(got<=0||(u32)got>sizeof(vector_storage))return 2;length=(u32)got;if(syscall3(19,fd,0,0)<0)return 2;
 while(total<length){got=syscall3(3,fd,(s32)(u32)(vector_storage+total),(s32)(length-total));if(got<=0)return 2;total+=(u32)got;}if(syscall3(6,fd,0,0)<0)return 2;p=vector_storage;end=p+length;
 while(p<end){if((size_t)(end-p)<560)return 2;
  for(unsigned mode=0;mode<3;mode++){decode(p+8);cbfd_run(mode,&banks.record);encode(scratch);if(cmp(scratch,p+284,276))return 4;runs++;}
  p+=560;count++;
 }return count==VECTOR_COUNT&&runs==3u*VECTOR_COUNT&&p==end?0:2;
}
__asm__(".text\n.globl _start\n.type _start,@function\n_start:\nandl $-16,%esp\ncall cbfd_native_run\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n.size _start,.-_start\n");
'''

def function(s):
    m=re.search(r'^void '+FN+r'\([^;{}]*\)\s*\{',s,re.M);assert m;start=m.start();opening=s.index('{',start);depth=0
    for i in range(opening,len(s)):
        if s[i]=='{':depth+=1
        elif s[i]=='}':
            depth-=1
            if not depth:return s[start:i+1]+'\n'
    raise AssertionError('Unclosed actual C function')

def vectors():
    p=O/'native-vectors-v20.bin';assert not p.exists();rows=cases();truth=struct.unpack('>152I',(O/'original-target.bin').read_bytes())
    with p.open('wb')as f:
        for j,c in enumerate(rows):
            initial=fixture(c);m=compare(truth,c);f.write(struct.pack('<2I',c.seed,c.phase)+wire(initial,c)+wire(m.memory,c))
            if j%2000==0:print('NATIVE_VECTORS',j,flush=True)
    assert p.stat().st_size==560*len(rows)
    (O/'vectors-v20.json').write_text(json.dumps(dict(passed=True,cases=len(rows),record_bytes=560,wire_bytes=276,before_and_after_source='literal original MIPS and independent finite float32 model',SHA256=sha(p)),indent=2)+'\n');return p,rows

def compile_one(source,obj,opt,label):
    flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-fsanitize=float-cast-overflow']
    if opt!='-O0':flags+=['-flto','-Werror=lto-type-mismatch']
    q=subprocess.run([*flags,'-I',O.relative_to(R).as_posix(),'-c',source.relative_to(R).as_posix(),'-o',obj.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return flags

def link(objects,exe,flags,label):
    q=subprocess.run([*flags,'-Werror=lto-type-mismatch',*[p.relative_to(R).as_posix()for p in objects],'-o',exe.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr)

def main():
    dest=O/'native-v20.json';assert not dest.exists()
    for n in('selected-source-v16','model-v17','owner-sdk-v18','callers-v19'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    vector,rows=vectors();source=(O/'candidate-v35.c').read_text();record=re.search(r'typedef struct\s*\{[^{}]*\}\s*SlidingMenuRecord150B6E3C;',source);assert record
    header='#ifndef CBFD_MENU_ANIMATION_NATIVE20_H\n#define CBFD_MENU_ANIMATION_NATIVE20_H\n#include <ultra64.h>\n#include <stddef.h>\n'+record[0]+'\nextern s32 D_800BE9E4;\nextern u8 D_80091918[],cbfd_initial_image[];\nvoid func_150B6E3C(void *);\ntypedef void(*MenuCallback)(void *);\nextern MenuCallback D_8008CA20[11];\nvoid cbfd_run(unsigned,void *);\n'+'\n'.join('_Static_assert('+expr+',"'+name+'");'for name,expr in PINS)+'\n#endif\n'
    root='#include "native-v20.h"\n'+function(source);files={'native-v20.h':header,'native-v20-root.c':root,'native-v20-provider.c':PROVIDER,'native-v20-caller.c':CALLER,'native-v20-driver.c':DRIVER.replace('VECTOR_PATH',vector.relative_to(R).as_posix()).replace('VECTOR_COUNT',str(len(rows)))}
    for n,s in files.items():p=O/n;assert not p.exists();p.write_text(s)
    profiles={};built={}
    for opt in('-O0','-O2','-O3'):
        label='native-v20-'+opt[1:];objects=[]
        for role in('root','provider','caller','driver'):
            obj=O/(label+'-'+role+'.o');flags=compile_one(O/('native-v20-'+role+'.c'),obj,opt,label+'-'+role);objects.append(obj)
        exe=O/label;link(objects,exe,flags,label+'-link');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);(O/(label+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.returncode,q.stdout+q.stderr)
        profiles[opt]=dict(passed=True,calls=3*len(rows),exe_SHA256=sha(exe));built[opt]=(objects,flags);print(label,'PASS',flush=True)
    mutations=[('phase-gate','record->transitionPhase != 0','record->transitionPhase == 0'),('unsigned-frame-gate','record->frameCursor == record->frameGate','(u16)record->frameCursor == record->frameGate'),('tick-rate','D_800BE9E4 * 3','D_800BE9E4 * 2'),('bob-threshold','140.0f','141.0f'),('cursor-step','record->frameCursor + 256','record->frameCursor + 128'),('unsigned-cursor-reset','record->frameCursor >= (record->frameLimit << 8)','(u16)record->frameCursor >= (record->frameLimit << 8)'),('move-fade-rate','((u32)amount << 3)','((u32)amount << 2)'),('settled-fade-rate','((u32)amount * 9U)','((u32)amount * 8U)'),('special-target','record->targetY == 170','record->targetY == 171'),('terminal-phase','record->transitionPhase == 3','record->transitionPhase == 2'),('terminal-image','record->image = D_80091918;','record->image = cbfd_initial_image;'),('terminal-opacity','record->opacity = 255;','record->opacity = 254;')]
    controls=[];objects,flags=built['-O2']
    for name,a,b in mutations:
        assert a in root;p=O/('native-v20-bad-'+name+'.c');assert not p.exists();p.write_text(root.replace(a,b));obj=p.with_suffix('.o');compile_one(p,obj,'-O2','native-v20-bad-'+name+'-compile');exe=p.with_suffix('');link([obj,*objects[1:]],exe,flags,'native-v20-bad-'+name+'-link');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);(O/('native-v20-bad-'+name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==4,(name,q.returncode,q.stdout+q.stderr);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,cases=len(rows),total_root_calls=9*len(rows),profiles=profiles,translation_units=4,all276_wire_bytes_and_canaries_equal=True,all_three_actual_void_pointer_direct_registry_and_volatile_call_forms=True,root_source_fragment_unchanged=True,source_fragment_SHA256=hashlib.sha256(function(source).encode()).hexdigest(),SDK_pins=len(PINS),strict_aliasing_UBSan_float_cast_overflow_and_fatal_LTO=True,explicit_big_endian_codec_and_two_valid_pointer_object_tokens=True,complete_object_byte_spans_used=True,shared_readonly_vectors_no_embedding=True,defined_C_negative_controls=controls,no_output_masks=True,finite_float_signed_truncation_and_signed_three_tick_product_domain=True,native_physical_guest_stack_FCSR_or_hardware_parity_not_claimed=True,complete_original_parent_execution_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
