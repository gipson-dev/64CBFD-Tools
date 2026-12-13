"""Four SDK32 TUs, complete field codecs, real typed callers and defined controls."""
from tools.tests.game_white_view_overlay_15172f70_match_model import *
from tools.tests.game_white_view_overlay_15172f70_match_sdk import PINS
from tools.tests.test_game_projected_packet_draw import native_command
import ast,re
HEADER=r'''#ifndef CBFD_OVERLAY_NATIVE14_H
#define CBFD_OVERLAY_NATIVE14_H
#include <ultra64.h>
#include <stddef.h>
RECORD
extern s32 D_800BE628;extern u8 D_800DD2D0;
Gfx *func_15172F70(Gfx *);
typedef Gfx *(*OverlayCallback)(Gfx *);
extern OverlayCallback overlay_callbacks[1];
Gfx *cbfd_run(unsigned,Gfx *);
PINS
#endif
'''
PROVIDER=r'''#include "native-v14.h"
s32 D_800BE628;u8 D_800DD2D0;
OverlayCallback overlay_callbacks[1]={func_15172F70};
'''
CALLER=r'''#include "native-v14.h"
Gfx *cbfd_run(unsigned mode,Gfx *commands){
 if(mode==0)return func_15172F70(commands);
 if(mode==1)return overlay_callbacks[0](commands);
 {OverlayCallback volatile callback=overlay_callbacks[0];return callback(commands);}
}
'''
DRIVER=r'''#include "native-v14.h"
typedef struct{u8 before[16];OverlayRectangle15172F70 rectangle;u8 after[28];} ViewStorage;
_Static_assert(sizeof(ViewStorage)==96&&offsetof(ViewStorage,rectangle)==16,"complete typed view");
static Gfx bank[20];static ViewStorage views[2];
static u8 ptr_before[16],ptr_after[16],alpha_before[16],alpha_after[16];
static u8 scratch[293],vector_storage[2u*1024u*1024u],before_bank[160],before_views[192];
static u32 window_start,selected_view,view_token;static Gfx *commands;
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static void fill(void*d,u8 v,u32 n){u8*p=d;while(n--)*p++=v;}
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static u32 little(const u8*p){return(u32)p[0]|((u32)p[1]<<8)|((u32)p[2]<<16)|((u32)p[3]<<24);}
static void put(u8*p,u32 v){p[0]=(u8)(v>>24);p[1]=(u8)(v>>16);p[2]=(u8)(v>>8);p[3]=(u8)v;}
static int cmp(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 1;return 0;}
static s32 syscall3(s32 n,s32 a,s32 b,s32 c){s32 v;__asm__ volatile("int $0x80":"=a"(v):"0"(n),"b"(a),"c"(b),"d"(c):"memory","cc");return v;}
static void die(int n){syscall3(1,n,0,0);__builtin_unreachable();}
static void decode(const u8*p,unsigned mode){u32 value;
 selected_view=mode&1u;commands=bank+2+mode;window_start=(u32)((u8*)commands-(u8*)bank)-16u;
 fill(bank,0xC3,sizeof(bank));fill(views,0x9D,sizeof(views));
 for(u32 i=0;i<128;i+=4){value=be(p+i);copy((u8*)bank+window_start+i,&value,4);}
 copy(views+selected_view,p+128,96);
 for(u32 i=0;i<4;i++){u32 at=16u+0x24u+4u*i;value=be(p+128+at);copy((u8*)(views+selected_view)+at,&value,4);}
 copy(ptr_before,p+224,16);copy(ptr_after,p+244,16);view_token=be(p+240);
 if(view_token==0)D_800BE628=0;
 else if(view_token==0x70000u)D_800BE628=(s32)(u32)&views[selected_view].rectangle;
 else die(2);
 copy(alpha_before,p+260,16);D_800DD2D0=p[276];copy(alpha_after,p+277,16);
 copy(before_bank,bank,sizeof(bank));copy(before_views,views,sizeof(views));
}
static void encode(u8*p){u32 value;
 for(u32 i=0;i<128;i+=4){copy(&value,(const u8*)bank+window_start+i,4);put(p+i,value);}
 copy(p+128,views+selected_view,96);
 for(u32 i=0;i<4;i++){u32 at=16u+0x24u+4u*i;copy(&value,(const u8*)(views+selected_view)+at,4);put(p+128+at,value);}
 copy(p+224,ptr_before,16);copy(p+244,ptr_after,16);
 if((view_token==0&&D_800BE628!=0)||(view_token==0x70000u&&(u32)D_800BE628!=(u32)&views[selected_view].rectangle))die(4);
 put(p+240,view_token);copy(p+260,alpha_before,16);p[276]=D_800DD2D0;copy(p+277,alpha_after,16);
}
__attribute__((used,externally_visible)) int cbfd_native_run(void){s32 fd,got;u32 length,total=0,count=0,runs=0;const u8*p,*end;
 fd=syscall3(5,(s32)(u32)"VECTOR_PATH",0,0);if(fd<0)return 2;got=syscall3(19,fd,0,2);if(got<=0||(u32)got>sizeof(vector_storage))return 2;length=(u32)got;if(syscall3(19,fd,0,0)<0)return 2;
 while(total<length){got=syscall3(3,fd,(s32)(u32)(vector_storage+total),(s32)(length-total));if(got<=0)return 2;total+=(u32)got;}if(syscall3(6,fd,0,0)<0)return 2;p=vector_storage;end=p+length;
 while(p<end){if((size_t)(end-p)<594)return 2;
  for(unsigned mode=0;mode<3;mode++){decode(p+8,mode);Gfx *answer=cbfd_run(mode,commands);if(answer!=commands+little(p+4)/8u)return 4;encode(scratch);if(cmp(scratch,p+301,293))return 4;
   if(cmp(views,before_views,sizeof(views)))return 4;
   if(cmp(bank,before_bank,window_start)||cmp((u8*)bank+window_start+128,before_bank+window_start+128,sizeof(bank)-window_start-128))return 4;runs++;}
  p+=594;count++;
 }return count==VECTOR_COUNT&&runs==3u*VECTOR_COUNT&&p==end?0:2;
}
__asm__(".text\n.globl _start\n.type _start,@function\n_start:\nandl $-16,%esp\ncall cbfd_native_run\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n.size _start,.-_start\n");
'''
def function(s):
    start=s.index('Gfx *'+FN+'(');opening=s.index('{',start);depth=0
    for i in range(opening,len(s)):
        if s[i]=='{':depth+=1
        elif s[i]=='}':
            depth-=1
            if not depth:return s[start:i+1]+'\n'
    raise AssertionError('Unclosed source function')
def compile_one(source,obj,opt,label):
    flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-fsanitize=float-cast-overflow']
    if opt!='-O0':flags+=['-flto','-Werror=lto-type-mismatch']
    q=subprocess.run([*flags,'-I',O.relative_to(R).as_posix(),'-c',source.relative_to(R).as_posix(),'-o',obj.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return flags
def link(objects,exe,flags,label):
    q=subprocess.run([*flags,'-Werror=lto-type-mismatch',*[p.relative_to(R).as_posix()for p in objects],'-o',exe.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr)
def vectors():
    p=O/'native-vectors-v14.bin';assert not p.exists();truth=struct.unpack('>219I',(O/'original-target.bin').read_bytes());selected=[]
    with p.open('wb')as stream:
        for c in cases():
            if c.alpha and not all(math.isfinite(floating(v))and 0<=floating(v)<2**32 for v in c.values):continue
            initial=fixture(c);m=compare(truth,c);expected=m.r[2]-c.output;assert expected in(0,80)
            stream.write(struct.pack('<2I',c.seed,expected)+wire(initial,c)+wire(m.memory,c));selected.append(c)
    assert len(selected)==486 and p.stat().st_size==594*len(selected)and{c.alpha for c in selected}==set(range(256))
    row=dict(passed=True,cases=len(selected),wire_bytes=293,record_bytes=594,all256_alpha_bytes=True,source='actual original MIPS and independent ordered reference',SHA256=sha(p))
    (O/'vectors-v14.json').write_text(json.dumps(row,indent=2)+'\n');return p,selected
def main():
    dest=O/'native-v14.json';assert not dest.exists()
    for n in('selected-source-v7','owner-sdk-v9','model-v8','caller-owner-v11'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    vector,rows=vectors();source=(O/'candidate-v7.c').read_text();record=re.search(r'typedef struct\s*\{[^{}]*\}\s*OverlayRectangle15172F70;',source);assert record
    header=HEADER.replace('RECORD',record[0]).replace('PINS','\n'.join('_Static_assert('+e+',"'+n+'");'for n,e in PINS));root='#include "native-v14.h"\n'+function(source)
    files={'native-v14.h':header,'native-v14-root.c':root,'native-v14-provider.c':PROVIDER,'native-v14-caller.c':CALLER,'native-v14-driver.c':DRIVER.replace('VECTOR_PATH',vector.relative_to(R).as_posix()).replace('VECTOR_COUNT',str(len(rows)))}
    for n,s in files.items():p=O/n;assert not p.exists();p.write_text(s)
    profiles={};built={}
    for opt in('-O0','-O2','-O3'):
        label='native-v14-'+opt[1:];objects=[]
        for role in('root','provider','caller','driver'):
            obj=O/(label+'-'+role+'.o');flags=compile_one(O/('native-v14-'+role+'.c'),obj,opt,label+'-'+role);objects.append(obj)
        exe=O/label;link(objects,exe,flags,label+'-link');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);(O/(label+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.returncode,q.stdout+q.stderr)
        profiles[opt]=dict(passed=True,calls=3*len(rows),exe_SHA256=sha(exe));built[opt]=(objects,flags);print(label,'PASS',flush=True)
    mutations=[('alpha-gate','alpha != 0','alpha == 255'),('geometry-mask','G_ZBUFFER | G_FOG','G_FOG'),('white-channel','255, 255, 255, alpha','254, 255, 255, alpha'),('alpha-value','255, 255, 255, alpha','255, 255, 255, (alpha ^ 1U)'),('render-mode','G_RM_CLD_SURF, G_RM_CLD_SURF2','G_RM_XLU_SURF, G_RM_XLU_SURF2'),('coordinate-shift','->bottom, 2, 10)','->bottom, 3, 10)'),('coordinate-width','->bottom, 2, 10)','->bottom, 2, 9)'),('left-field','->left, 14, 10)','->top, 14, 10)'),('return-pointer','return commands;','return commands - (alpha ? 1 : 0);'),('texture-LOD','gDPSetTextureLOD(commands++, G_TL_TILE);','')]
    controls=[];objects,flags=built['-O2']
    for name,a,b in mutations:
        assert root.count(a)==1,(name,root.count(a));p=O/('native-v14-bad-'+name+'.c');assert not p.exists();p.write_text(root.replace(a,b));obj=p.with_suffix('.o');compile_one(p,obj,'-O2','native-v14-bad-'+name+'-compile');exe=p.with_suffix('');link([obj,*objects[1:]],exe,flags,'native-v14-bad-'+name+'-link')
        q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);(O/('native-v14-bad-'+name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==4,(name,q.returncode,q.stdout+q.stderr);controls.append(dict(name=name,exit=4))
    row=dict(passed=True,cases=len(rows),total_root_calls=9*len(rows),profiles=profiles,translation_units=4,all293_wire_bytes_return_and_canaries_equal=True,all256_alpha_bytes=True,root_source_fragment_unchanged=True,source_fragment_SHA256=hashlib.sha256(function(source).encode()).hexdigest(),SDK_pins=len(PINS),strict_aliasing_UBSan_float_cast_overflow_and_fatal_LTO=True,two_valid_typed_view_pointer_objects_and_null_skip=True,three_typed_call_forms_and_output_offsets=True,complete_object_byte_spans_and_explicit_field_codecs=True,global_canary_objects_independent_not_physical_adjacency_claim=True,no_output_masks=True,shared_readonly_vectors_no_embedding=True,defined_C_negative_controls=controls,native_conversion_domain='finite nonnegative below2pow32; zero alpha skips all conversions',native_physical_guest_alias_FCSR_or_hardware_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
