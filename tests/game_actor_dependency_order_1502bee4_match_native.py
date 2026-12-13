"""SDK32 root/caller/providers/driver TUs, explicit codecs and defined controls."""
from tools.tests.game_actor_dependency_order_1502bee4_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
import re
W=sum(n for _,n in REGIONS)
def function(s,name):
    at=s.index('void '+name+'(');opening=s.index('{',at);depth=0
    for i in range(opening,len(s)):
        if s[i]=='{':depth+=1
        elif s[i]=='}':
            depth-=1
            if depth==0:return s[at:i+1]+'\n'
    raise AssertionError('Unclosed source function')
def typedef(s,name):
    m=re.search(r'typedef struct '+name+r'\s*\{[\s\S]*?\} '+name+';',s);assert m,name;return m[0]
HEADER=r'''#ifndef CBFD_ACTOR_ORDER_NATIVE16_H
#define CBFD_ACTOR_ORDER_NATIVE16_H
#include <ultra64.h>
#include <stddef.h>
typedef u32 uintptr_t;
TYPEDEFS
enum { WIRE_SIZE=WIRE, ACTOR_BYTES=26*0x32C+32 };
enum { T_INIT=0x1503F964u,T_ZERO=0x100226F0u,T_UPDATE=0x1502BD84u,T_ATTACH=0x1502F3C8u,T_COPY=0x1502F948u,T_POST=0x15030468u,T_OPTION=0x1507C22Cu };
typedef struct {u8 prefix[16];ActorUpdate58F80 rows[26];u8 suffix[16];} ActorStorage;
typedef struct {u8 before70[16],final,between71[3];u32 mask;u8 before90[24],start,tail91[15];} Globals;
typedef struct {u8 lower[16];ActorStorage actors;Globals globals;u8 enable[32],mark[16],upper[16];} Banks;
typedef struct {u32 seed,phase,mutation,initial_enable,index,ordinal,ncalls,occurrences[7],private_seen;const u8 *calls,*snapshots;uintptr_t private_pointer;} Context;
extern Banks banks;extern Context context;
#define D_800CC2D0 (banks.actors.rows)
#define D_800D121C (banks.actors.rows+25)
#define D_800C3E74 (banks.globals.mask)
#define D_800C3E90 (banks.globals.start)
#define D_800C3E70 (banks.globals.final)
#define D_800BEAC0 (banks.enable[16])
_Static_assert(sizeof(void*)==4&&sizeof(s32)==4&&(s32)0xFFFFFFFFu<0,"SDK32");
_Static_assert(sizeof(ActorUpdate58F80)==812&&sizeof(ActorCopy58F80)==812,"actor views");
_Static_assert(offsetof(ActorUpdate58F80,active)==0&&offsetof(ActorUpdate58F80,predecessor)==0x65&&offsetof(ActorUpdate58F80,maskId)==0x274,"root fields");
_Static_assert(sizeof(ActorStorage)==ACTOR_BYTES&&sizeof(Globals)==64,"wire banks");
_Static_assert(offsetof(Globals,final)==16&&offsetof(Globals,mask)==20&&offsetof(Globals,start)==48,"global cells");
void func_1502BEE4(void);void func_1503F964(void);void func_1502BD84(ActorUpdate58F80*,s32);void func_1502F3C8(void);void func_1502F948(ActorCopy58F80*);s32 func_15030468(void);s32 func_1507C22C(s32);void cbfd_clear(void*,s32);
void cbfd_observe(u32,u32,u32,u32);void cbfd_die(int);void cbfd_encode(u8*);u32 cbfd_actor_address(const void*);void cbfd_run(unsigned);
#endif
'''
PROVIDERS=r'''#include "native-v16.h"
static void store32(u8*p,u32 v){p[0]=(u8)(v>>24);p[1]=(u8)(v>>16);p[2]=(u8)(v>>8);p[3]=(u8)v;}
static void effect(u32 target,u32 a0,u32 a1){
 u32 occurrence=context.occurrences[target==T_INIT?0:target==T_UPDATE?2:target==T_ATTACH?3:target==T_COPY?4:target==T_POST?5:6];unsigned i;
 store32(banks.mark,0x13570000u+context.ordinal);
 if(context.mutation==1&&target==T_INIT){i=(context.seed+3)%25;banks.actors.rows[i].active=1;banks.actors.rows[i].predecessor=0;banks.actors.rows[i].maskId=129;banks.globals.start=0xB6;}
 else if(context.mutation==2&&target==T_UPDATE&&occurrence==1)banks.actors.rows[(a1+1)%25].active=0;
 else if(context.mutation==3&&target==T_UPDATE&&occurrence==1){i=(a1+2)%25;banks.actors.rows[i].active=1;banks.actors.rows[i].predecessor=0;}
 else if(context.mutation==4&&target==T_UPDATE&&occurrence==1)banks.actors.rows[(a1+3)%25].predecessor=0;
 else if(context.mutation==5&&target==T_UPDATE)banks.actors.rows[(a0-0x800CC2D0u)/812].active=0;
 else if(context.mutation==6&&target==T_ATTACH){for(i=0;i<25;i++)banks.actors.rows[i].active=(i+context.seed)%2==0?1:0;}
 else if(context.mutation==7&&target==T_POST)banks.enable[16]=context.initial_enable?0:255;
 else if(context.mutation==8&&target==T_OPTION)banks.globals.final=0xAB;
 else if(context.mutation==9&&target==T_COPY&&occurrence==1){i=(a0-0x800CC2D0u)/812;banks.actors.rows[(i+1)%25].active=0;}
 else if(context.mutation==10&&target==T_INIT){for(i=0;i<25;i++)banks.actors.rows[i].active=0;}
 else if(context.mutation==11&&target==T_UPDATE&&occurrence==1)banks.globals.mask=0xF00D0000u;
 else if(context.mutation==12&&target==T_COPY&&occurrence==1)banks.enable[16]=context.initial_enable?0:255;
}
void func_1503F964(void){cbfd_observe(T_INIT,0,0,0);effect(T_INIT,0,0);}
void cbfd_clear(void*p,s32 n){
 if(p==NULL||n!=25||context.private_seen)cbfd_die(4);
 context.private_pointer=(uintptr_t)p;context.private_seen++;
 cbfd_observe(T_ZERO,2,0x40000u+context.phase-76u,(u32)n);
 /* Explicit native model of bzero's byte-clear contract. Original MIPS bzero
    executes in the guest oracle; native physical stack addresses are not compared. */
 for(s32 i=0;i<n;i++)((u8*)p)[i]=0;
}
void func_1502BD84(ActorUpdate58F80*p,s32 slot){u32 address=cbfd_actor_address(p);cbfd_observe(T_UPDATE,2,address,(u32)slot);effect(T_UPDATE,address,(u32)slot);}
void func_1502F3C8(void){cbfd_observe(T_ATTACH,0,0,0);effect(T_ATTACH,0,0);}
void func_1502F948(ActorCopy58F80*p){u32 address=cbfd_actor_address(p);cbfd_observe(T_COPY,1,address,0);effect(T_COPY,address,0);}
s32 func_15030468(void){cbfd_observe(T_POST,0,0,0);effect(T_POST,0,0);return(s32)0xDEADBEEFu;}
s32 func_1507C22C(s32 arg){cbfd_observe(T_OPTION,1,(u32)arg,0);effect(T_OPTION,(u32)arg,0);return(s32)0xDEADBEEFu;}
'''
CALLER=r'''#include "native-v16.h"
static void direct(void){func_1502BEE4();}
static void indirect(void){void(*callee)(void)=func_1502BEE4;callee();}
static void volatile_indirect(void){void(*volatile callee)(void)=func_1502BEE4;callee();}
void cbfd_run(unsigned mode){if(mode==0)direct();else if(mode==1)indirect();else volatile_indirect();}
'''
DRIVER=r'''#include "native-v16.h"
Banks banks;Context context;static unsigned vector_number,call_mode;static u8 scratch[WIRE_SIZE];
static u32 little(const u8*p){return(u32)p[0]|((u32)p[1]<<8)|((u32)p[2]<<16)|((u32)p[3]<<24);}
static u32 big(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void store32(u8*p,u32 v){p[0]=(u8)(v>>24);p[1]=(u8)(v>>16);p[2]=(u8)(v>>8);p[3]=(u8)v;}
void cbfd_die(int code){__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory","cc");__builtin_unreachable();}
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;while(n--)*a++=*b++;}
static void fill(void*d,u32 value,u32 n){u8*a=d;while(n--)*a++=(u8)value;}
static int cmp(const void*a,const void*b,u32 n){const u8*x=a,*y=b;while(n--)if(*x++!=*y++)return 1;return 0;}
static s32 syscall3(s32 number,s32 a,s32 b,s32 c){s32 value;__asm__ volatile("int $0x80":"=a"(value):"0"(number),"b"(a),"c"(b),"d"(c):"memory","cc");return value;}
static u8 vector_storage[128u*1024u*1024u];
u32 cbfd_actor_address(const void*p){uintptr_t value=(uintptr_t)p,base=(uintptr_t)banks.actors.rows;u32 delta;if(value<base||value>=base+26u*812u)cbfd_die(4);delta=(u32)(value-base);if(delta%812u)cbfd_die(4);return 0x800CC2D0u+delta;}
static void decode(const u8*p){unsigned i;fill(&banks,0xA5,sizeof(banks));copy(&banks.actors,p,ACTOR_BYTES);for(i=0;i<26;i++)banks.actors.rows[i].active=(s32)big(p+16+i*812);p+=ACTOR_BYTES;copy(&banks.globals,p,64);banks.globals.mask=big(p+20);p+=64;copy(banks.enable,p,32);p+=32;copy(banks.mark,p,16);}
void cbfd_encode(u8*p){unsigned i;copy(p,&banks.actors,ACTOR_BYTES);for(i=0;i<26;i++)store32(p+16+i*812,(u32)banks.actors.rows[i].active);p+=ACTOR_BYTES;copy(p,&banks.globals,64);store32(p+20,banks.globals.mask);p+=64;copy(p,banks.enable,32);p+=32;copy(p,banks.mark,16);}
void cbfd_observe(u32 target,u32 argc,u32 a0,u32 a1){const u8*p;unsigned kind;if(context.index>=context.ncalls)cbfd_die(4);p=context.calls+16u*context.index;if(little(p)!=target||little(p+4)!=argc||little(p+8)!=a0||little(p+12)!=a1)cbfd_die(4);cbfd_encode(scratch);if(cmp(scratch,context.snapshots+(size_t)context.index*WIRE_SIZE,WIRE_SIZE))cbfd_die(5);context.index++;kind=target==T_INIT?0:target==T_ZERO?1:target==T_UPDATE?2:target==T_ATTACH?3:target==T_COPY?4:target==T_POST?5:6;context.occurrences[kind]++;if(target!=T_ZERO)context.ordinal++;}
__attribute__((used,externally_visible)) int cbfd_native_run(void){
 const u8*p,*end;u32 length,total=0,runs=0;s32 fd,got;
 fd=syscall3(5,(s32)(u32)"VECTOR_PATH",0,0);if(fd<0)return 2;
 got=syscall3(19,fd,0,2);if(got<=0||(u32)got>sizeof(vector_storage))return 2;length=(u32)got;
 if(syscall3(19,fd,0,0)<0)return 2;
 while(total<length){got=syscall3(3,fd,(s32)(u32)(vector_storage+total),(s32)(length-total));if(got<=0)return 2;total+=(u32)got;}
 if(syscall3(6,fd,0,0)<0)return 2;p=vector_storage;end=p+length;
 while(p<end){u32 frame,ncalls;const u8*initial,*want,*snapshots;size_t expected;unsigned i;if((size_t)(end-p)<36)return 2;frame=little(p);ncalls=little(p+28);expected=36u+16u*ncalls+(size_t)(ncalls+2u)*WIRE_SIZE;if(frame!=expected||frame>(size_t)(end-p))return 2;initial=p+36u+16u*ncalls;want=initial+WIRE_SIZE;snapshots=want+WIRE_SIZE;
  for(call_mode=0;call_mode<3;call_mode++){fill(&context,0,sizeof(context));context.seed=little(p+4);context.phase=little(p+8);context.mutation=little(p+20);context.initial_enable=little(p+24);context.ncalls=ncalls;context.calls=p+36;context.snapshots=snapshots;decode(initial);cbfd_run(call_mode);if(context.index!=ncalls||context.private_seen!=1)cbfd_die(4);cbfd_encode(scratch);if(cmp(scratch,want,WIRE_SIZE))cbfd_die(5);for(i=0;i<16;i++)if(banks.lower[i]!=0xA5||banks.upper[i]!=0xA5)cbfd_die(5);runs++;}
  p+=frame;vector_number++;
 }

 return vector_number==VECTOR_COUNT&&runs==3u*VECTOR_COUNT&&p==end?0:2;
}
__asm__(".text\n.globl _start\n.type _start,@function\n_start:\nandl $-16,%esp\ncall cbfd_native_run\nmovl %eax,%ebx\nmovl $1,%eax\nint $0x80\n.size _start,.-_start\n");
'''
def vectors():
    dest=O/'native-vectors-v16.bin';assert not dest.exists();rows=[Case(seed=9000,pattern=3,masks=4,mutation=8,enable=0),*cases()];truth=struct.unpack('>176I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),SYMBOLS))
    with dest.open('wb')as f:
        for c in rows:
            initial=fixture(c);m=compare(truth,c);compare(raw,c);observations=m.observations;assert len(m.calls)==len(observations);calls=b''.join(struct.pack('<4I',target,len(args),*(list(args)+[0]*(2-len(args))))for target,args in m.calls);body=calls+wire(initial)+wire(m.memory)+b''.join(snapshot for _,_,snapshot in observations);header=struct.pack('<9I',36+len(body),c.seed,c.phase,c.pattern,c.masks,c.mutation,c.enable,len(m.calls),len(observations));f.write(header+body)
    row=dict(passed=True,vectors=len(rows),fresh_original_and_raw_guest_runs=2*len(rows),public_wire_bytes=W,source='actual original MIPS plus independent byte model',extra_final_flag_OPTION_effect_witness=True,vector_SHA256=sha(dest),source_installed=False,new_matching_credit=0);(O/'vectors-v16.json').write_text(json.dumps(row,indent=2)+'\n');return dest,rows
def compile_one(source,obj,opt,label):
    flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns']
    if opt!='-O0':flags+=['-flto','-Werror=lto-type-mismatch']
    q=subprocess.run([*flags,'-I',O.relative_to(R).as_posix(),'-c',source.relative_to(R).as_posix(),'-o',obj.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return flags
def link(objects,exe,flags,label):
    q=subprocess.run([*flags,'-Werror=lto-type-mismatch',*[p.relative_to(R).as_posix()for p in objects],'-o',exe.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);(O/(label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr)
def main():
    dest=O/'native-v16.json';assert not dest.exists()
    for name in('selected-source-v7','model-v9','owner-sdk-v12','callers-v13','proof-v14'):assert json.loads((O/(name+'.json')).read_bytes())['passed'],name
    s=(O/'candidate-v7.c').read_text();body=function(s,FN);assert body.count('bzero(')==1;body=body.replace('bzero(','cbfd_clear(');root='#include "native-v16.h"\n'+body
    # Replace only the value token, retaining the WIRE_SIZE identifier.
    header=HEADER.replace('TYPEDEFS','\n'.join(typedef(s,n)for n in('ActorUpdate58F80','ActorCopy58F80'))).replace('WIRE_SIZE=WIRE,','WIRE_SIZE='+str(W)+',')
    vector,rows=vectors()
    files={'native-v16.h':header,'native-v16-root.c':root,'native-v16-providers.c':PROVIDERS,'native-v16-caller.c':CALLER,'native-v16-driver.c':DRIVER.replace('VECTOR_PATH',vector.relative_to(R).as_posix()).replace('VECTOR_COUNT',str(len(rows)))}
    for name,text in files.items():p=O/name;assert not p.exists();p.write_text(text)
    profiles={};built={}
    for opt in('-O0','-O2','-O3'):
        label='native-v16-'+opt[1:];objects=[]
        for role in('root','providers','caller','driver'):
            obj=O/(label+'-'+role+'.o');flags=compile_one(O/('native-v16-'+role+'.c'),obj,opt,label+'-'+role);objects.append(obj)
        exe=O/label;link(objects,exe,flags,label+'-link');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);(O/(label+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.returncode,q.stdout+q.stderr);profiles[opt]=dict(passed=True,root_calls=3*len(rows),translation_units=4,exe_SHA256=sha(exe));built[opt]=(objects,flags)
    mutations=[('four-bit-mask','(actor->maskId + 31) & 31','(actor->maskId + 31) & 15'),('zero-mask-filter','if (actor->maskId != 0)','if (actor->maskId == 0)'),('inactive-mask-filter','if (actor->maskId != 0)','if (actor->active != 0 && actor->maskId != 0)'),('mask-scan24','+ 25));','+ 24));'),('positive-only-active','if (actor->active != 0)','if (actor->active > 0)'),('reverse-levels','for (slot = 1; slot <= maxDepth; slot++)','for (slot = maxDepth; slot > 0; slot--)'),('reverse-ties','for (index = 0; index < 25; index++)','for (index = 24; index >= 0; index--)'),('cached-inactive-skip','            func_1502BD84(((ActorUpdate58F80 *)D_800CC2D0) + ordered[slot], ordered[slot]);','            if ((((ActorUpdate58F80 *)D_800CC2D0) + ordered[slot])->active != 0) func_1502BD84(((ActorUpdate58F80 *)D_800CC2D0) + ordered[slot], ordered[slot]);'),('option-gate','if (D_800BEAC0 == 0)','if (D_800BEAC0 != 0)'),('uncleared-frame-flag','    D_800C3E70 = 0;','    (void)0;'),('wrong-update-slot','func_1502BD84(actor, slot);','func_1502BD84(actor, slot + 1);')];controls=[]
    objects,flags=built['-O2']
    for name,a,b in mutations:
        assert a in root,(name,a);p=O/('native-v16-bad-'+name+'.c');p.write_text(root.replace(a,b));obj=p.with_suffix('.o');compile_one(p,obj,'-O2','native-v16-bad-'+name+'-compile');exe=p.with_suffix('');link([obj,*objects[1:]],exe,flags,'native-v16-bad-'+name+'-link');q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);(O/('native-v16-bad-'+name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode in(4,5),(name,q.returncode,q.stdout+q.stderr);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,vectors=len(rows),total_root_calls=9*len(rows),profiles=profiles,actual_SDK32_root_caller_providers_driver_translation_units=4,public_wire_bytes=W,all_bytes_every_child_argument_every_boundary_snapshot_checked=True,explicit_endian_and_actor_pointer_codec=True,external_bank_canaries_checked=True,strict_aliasing_UBSan_traps_fatal_LTO_type_mismatch=True,existing_freestanding_SDK_runtime_no_system_libc=True,shared_vector_loaded_read_only_with_i386_syscalls=True,no_repeated_vector_embedding_in_binaries=True,defined_C_negative_controls=controls,actual_original_bzero_in_guest_native_uses_explicit_byte_clear_contract=True,native_private_pointer_logical_codec_no_physical_stack_parity_claim=True,other_children_explicit_opaque_typed_providers_not_full_parent_or_hardware=True,no_output_masks=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
