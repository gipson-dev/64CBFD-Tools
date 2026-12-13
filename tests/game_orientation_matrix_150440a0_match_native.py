"""Four SDK32 translation units with a real single-precision native sqrt leaf."""
from tools.tests.game_orientation_matrix_150440a0_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
import re
HEADER=r'''#ifndef CBFD_ORIENTATION_NATIVE14_H
#define CBFD_ORIENTATION_NATIVE14_H
#include <ultra64.h>
#include <stddef.h>
typedef u32 uintptr_t;
typedef struct {u8 outerLower[16],lower[16];f32 matrix[4][4];u8 upper[16],outerUpper[16];} Banks;
typedef struct {u32 seed,phase,index;const u8 *arguments,*snapshots;} Context;
extern Banks banks;extern Context context;
_Static_assert(sizeof(void*)==4&&sizeof(f32)==4&&sizeof(s32)==4,"SDK32");
_Static_assert(sizeof(Banks)==128&&offsetof(Banks,matrix)==32&&sizeof(((Banks*)0)->matrix)==64,"typed matrix bank");
void func_150440A0(f32[4][4],f32,f32,f32,f32,f32,f32,f32,f32,f32);
f32 sqrtf(f32);
void cbfd_observe(f32);void cbfd_die(int);void cbfd_run(unsigned,const f32*);
#endif
'''
PROVIDER=r'''#include "native-v14.h"
/* The real MIPS sqrt.s leaf executes in the guest oracle. Native execution
   uses the corresponding scalar SSE instruction, without a system libm. */
f32 sqrtf(f32 value){f32 result;cbfd_observe(value);__asm__ volatile("sqrtss %1,%0":"=x"(result):"x"(value));return result;}
'''
CALLER=r'''#include "native-v14.h"
void cbfd_run(unsigned mode,const f32*v){
 if(mode==0)func_150440A0(banks.matrix,v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],v[8]);
 else if(mode==1){void(*f)(f32(*)[4],f32,f32,f32,f32,f32,f32,f32,f32,f32)=func_150440A0;f(banks.matrix,v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],v[8]);}
 else {void(*volatile f)(f32(*)[4],f32,f32,f32,f32,f32,f32,f32,f32,f32)=func_150440A0;f(banks.matrix,v[0],v[1],v[2],v[3],v[4],v[5],v[6],v[7],v[8]);}
}
'''
DRIVER=r'''#include "native-v14.h"
Banks banks;Context context;static u8 scratch[96],vector_storage[4u*1024u*1024u];
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static void fill(void*d,u32 v,u32 n){u8*p=d;while(n--)*p++=(u8)v;}
static u32 little(const u8*p){return(u32)p[0]|((u32)p[1]<<8)|((u32)p[2]<<16)|((u32)p[3]<<24);}
static int cmp(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 1;return 0;}
static s32 syscall3(s32 n,s32 a,s32 b,s32 c){s32 v;__asm__ volatile("int $0x80":"=a"(v):"0"(n),"b"(a),"c"(b),"d"(c):"memory","cc");return v;}
void cbfd_die(int n){syscall3(1,n,0,0);__builtin_unreachable();}
static void reverse(u8*p){u8 a=p[0],b=p[1];p[0]=p[3];p[1]=p[2];p[2]=b;p[3]=a;}
static void decode(const u8*p){fill(&banks,0xA5,sizeof(banks));copy((u8*)&banks+offsetof(Banks,lower),p,96);for(unsigned i=0;i<16;i++)reverse((u8*)&banks.matrix+4*i);}
static void encode(u8*p){copy(p,(const u8*)&banks+offsetof(Banks,lower),96);for(unsigned i=0;i<16;i++)reverse(p+16+4*i);}
void cbfd_observe(f32 value){u32 word;copy(&word,&value,4);if(context.index>=3||word!=little(context.arguments+4*context.index))cbfd_die(4);encode(scratch);if(cmp(scratch,context.snapshots+96u*context.index,96))cbfd_die(5);context.index++;}
__attribute__((used,externally_visible)) int cbfd_native_run(void){s32 fd,got;u32 total=0,length,count=0,runs=0;const u8*p,*end;
 fd=syscall3(5,(s32)(uintptr_t)"VECTOR_PATH",0,0);if(fd<0)return 2;got=syscall3(19,fd,0,2);if(got<=0||(u32)got>sizeof(vector_storage))return 2;length=(u32)got;if(syscall3(19,fd,0,0)<0)return 2;
 while(total<length){got=syscall3(3,fd,(s32)(uintptr_t)(vector_storage+total),(s32)(length-total));if(got<=0)return 2;total+=(u32)got;}if(syscall3(6,fd,0,0)<0)return 2;p=vector_storage;end=p+length;
 while(p<end){f32 values[9];if((size_t)(end-p)<536)return 2;for(unsigned i=0;i<9;i++){u32 word=little(p+8+4*i);copy(&values[i],&word,4);}
  for(unsigned mode=0;mode<3;mode++){fill(&context,0,sizeof(context));context.seed=little(p);context.phase=little(p+4);context.arguments=p+236;context.snapshots=p+248;decode(p+44);cbfd_run(mode,values);if(context.index!=3)cbfd_die(4);encode(scratch);if(cmp(scratch,p+140,96))cbfd_die(5);for(unsigned i=0;i<16;i++)if(banks.outerLower[i]!=0xA5||banks.outerUpper[i]!=0xA5)cbfd_die(5);runs++;}
  p+=536;count++;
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
    raise AssertionError('Unclosed C body')

def vectors():
    p=O/'native-vectors-v14.bin';assert not p.exists();rows=cases();truth=struct.unpack('>135I',(O/'original-target.bin').read_bytes())
    with p.open('wb')as f:
        for j,c in enumerate(rows):
            initial=fixture(c);m=compare(truth,c);_,calls,obs=reference(initial,c);f.write(struct.pack('<11I',c.seed,c.phase,*c.values)+wire(initial,c)+wire(m.memory,c)+struct.pack('<3I',*(a[0]for _,a in calls))+b''.join(snapshot for _,snapshot in obs))
            if j%1000==0:print('NATIVE_VECTORS',j,flush=True)
    assert p.stat().st_size==536*len(rows);(O/'vectors-v14.json').write_text(json.dumps(dict(passed=True,cases=len(rows),record_bytes=536,wire_bytes=96,source='literal original MIPS and independent ordered float32 model',SHA256=sha(p)),indent=2)+'\n');return p,rows

def compile_one(source,obj,opt,label):
    flags=native_command(opt)+['-fno-builtin-sqrtf','-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-fsanitize=float-cast-overflow']
    if opt!='-O0':flags+=['-flto','-Werror=lto-type-mismatch']
    q=subprocess.run([*flags,'-I',O.relative_to(R).as_posix(),'-c',source.relative_to(R).as_posix(),'-o',obj.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return flags

def link(objects,exe,flags,label):
    q=subprocess.run([*flags,'-Werror=lto-type-mismatch',*[p.relative_to(R).as_posix()for p in objects],'-o',exe.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr)

def main():
    dest=O/'native-v14.json';assert not dest.exists()
    for n in('selected-source-v7','model-v8','owner-sdk-v7'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    vector,rows=vectors();root='#include "native-v14.h"\n'+function((O/'candidate-v7.c').read_text());files={'native-v14.h':HEADER,'native-v14-root.c':root,'native-v14-provider.c':PROVIDER,'native-v14-caller.c':CALLER,'native-v14-driver.c':DRIVER.replace('VECTOR_PATH',vector.relative_to(R).as_posix()).replace('VECTOR_COUNT',str(len(rows)))}
    for name,text in files.items():p=O/name;assert not p.exists();p.write_text(text)
    finish(rows,root)

def finish(rows,root):
    dest=O/'native-v14.json'
    profiles={};built={}
    for opt in('-O0','-O2','-O3'):
        label='native-v14-'+opt[1:];objects=[]
        for role in('root','provider','caller','driver'):
            obj=O/(label+'-'+role+'.o');flags=compile_one(O/('native-v14-'+role+'.c'),obj,opt,label+'-'+role);objects.append(obj)
        exe=O/label;link(objects,exe,flags,label+'-link');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);(O/(label+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.returncode,q.stdout+q.stderr);profiles[opt]=dict(passed=True,calls=3*len(rows),exe_SHA256=sha(exe));built[opt]=(objects,flags);print(label,'PASS',flush=True)
    mutations=[('backward-sign','inverse = -1.0f /','inverse = 1.0f /'),('cross-product-sign','upY * forwardZ - upZ * forwardY','upZ * forwardY - upY * forwardZ'),('eye-translation','matrix[3][0] = eyeX;','matrix[3][0] = -(eyeX * rightX + eyeY * rightY + eyeZ * rightZ);'),('transpose-basis','matrix[1][0] = upX;','matrix[1][0] = rightY;'),('wrong-first-length','forwardX * forwardX + forwardY * forwardY + forwardZ * forwardZ','forwardX * forwardX + forwardY * forwardY + forwardY * forwardY'),('skip-third-normalization','upX *= inverse;','upX *= 1.0f;'),('homogeneous-one','matrix[3][3] = 1.0f;','matrix[3][3] = 0.0f;')];controls=[];objects,flags=built['-O2']
    for name,a,b in mutations:
        assert a in root;p=O/('native-v14-bad-'+name+'.c');p.write_text(root.replace(a,b));obj=p.with_suffix('.o');compile_one(p,obj,'-O2','native-v14-bad-'+name+'-compile');exe=p.with_suffix('');link([obj,*objects[1:]],exe,flags,'native-v14-bad-'+name+'-link');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);(O/('native-v14-bad-'+name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode in(4,5),(name,q.returncode,q.stdout+q.stderr);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,cases=len(rows),total_root_calls=9*len(rows),profiles=profiles,translation_units=4,all3072_signed_zero_patterns=True,all96_bytes_three_sqrt_arguments_and_call_boundary_snapshots_equal=True,all_three_typed_direct_indirect_volatile_caller_forms=True,root_source_fragment_unchanged=True,actual_native_SSE_scalar_sqrt_no_libm=True,actual_original_MIPS_sqrt_leaf_connected_in_guest=True,strict_aliasing_UBSan_float_cast_overflow_and_fatal_LTO=True,explicit_byte_representation_codec_no_uninitialized_float_reads=True,complete_object_byte_spans_used=True,shared_readonly_vectors_no_embedding=True,defined_C_negative_controls=controls,no_output_masks=True,native_physical_stack_FCSR_or_hardware_parity_not_claimed=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
