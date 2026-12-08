"""SDK32 root/caller in distinct TUs; fixed-address typed backing and canonical bytes."""
from tools.tests.game_shared_resource_expiration_15084a18_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
HEADER=r'''
#include <ultra64.h>
#include "structs.h"
typedef struct {u32 tag;s32 handle;u32 reserved;} ResourceReleaseEntryAEB40;
typedef struct {s32 active;u8 pad004[0x288];u8* pair[14];u8* ids;u8 pad2C8;u8 count;u8 tail[0x62];} ActorRelease;
typedef struct {u8 before[8];ActorRelease actors[26];u8 after[8];} PoolStorage;
typedef struct {u8 before[8];ResourceReleaseEntryAEB40* lists[187];u8 gap[4];u16 counts[187];u8 after[8];} ListStorage;
typedef struct {u8 before[8];s32 uses[187];u8 after[8];} UseStorage;
typedef struct {u8 before[8];u8* resources[187];u8 after[8];} ResourceStorage;
typedef struct {u8 before[8];u8 refs[187];u8 gap[5];u8 timers[187];u8 after[8];} TimerStorage;
typedef struct {u8 before[8];u8 bytes[187*128];u8 after[8];} ArenaStorage;
typedef struct {u8 before[8];u8 bytes[26*8];u8 after[8];} IDStorage;
typedef struct {ResourceReleaseEntryAEB40 entries[8];u8 pad[160];} LinkGroup;
typedef struct {u8 before[8];LinkGroup groups[2];u8 after[8];} LinkStorage;
typedef struct {u8 before[8];ResourceReleaseEntryAEB40 entries[65535];u8 after[8];} BigStorage;
extern PoolStorage nativePool;extern ListStorage nativeLists;extern UseStorage nativeUses;
extern ResourceStorage nativeResources;extern TimerStorage nativeTimers;extern ArenaStorage nativeArena;
extern IDStorage nativeIDs;extern LinkStorage nativeLinks;extern BigStorage nativeBig;
#define D_800CC2D0 ((u8*)nativePool.actors)
#define D_800D121C (nativePool.actors[25].active)
#define D_800C5338 (nativeLists.lists)
#define D_800C5628 (nativeLists.counts)
#define D_800C5C08 (nativeUses.uses)
#define D_800D19A0 (nativeResources.resources)
#define D_800D1F80 (nativeTimers.refs)
#define D_800D2040 (nativeTimers.timers)
void func_150843AC(u8*,s32);void func_1510D720(s32);void func_10004074(void*);
void func_15084A18(void);void invokeExpiry(void);
typedef char p32[sizeof(void*)==4?1:-1];
typedef char sdkActor[sizeof(struct127)==0x32C&&__builtin_offsetof(struct127,unk2C9)==0x2C9?1:-1];
typedef char actorLayout[sizeof(ActorRelease)==0x32C&&__builtin_offsetof(ActorRelease,pair)==0x28C&&__builtin_offsetof(ActorRelease,ids)==0x2C4&&__builtin_offsetof(ActorRelease,count)==0x2C9?1:-1];
typedef char listLayout[sizeof(ResourceReleaseEntryAEB40)==12&&__builtin_offsetof(ListStorage,counts)==0x2F8?1:-1];
typedef char timerLayout[__builtin_offsetof(TimerStorage,timers)==0xC8?1:-1];
'''
HARNESS=r'''
#include "native-types-v59.h"
void*memcpy(void*d,const void*s,__SIZE_TYPE__ n){u8*a=d;const u8*b=s;__SIZE_TYPE__ j;for(j=0;j<n;j++)a[j]=b[j];return d;}
#define OWN(t,n) t n __attribute__((section(".public_" #n),aligned(4),used))
OWN(PoolStorage,nativePool);OWN(ListStorage,nativeLists);OWN(UseStorage,nativeUses);
OWN(ResourceStorage,nativeResources);OWN(TimerStorage,nativeTimers);OWN(ArenaStorage,nativeArena);
OWN(IDStorage,nativeIDs);OWN(LinkStorage,nativeLinks);OWN(BigStorage,nativeBig);
typedef struct {u32 address,count,stride,width,large;} Numeric;
typedef struct {u32 address,bytes,large;} Region;
REGION_TABLE
NUMERIC_TABLE
static u32 seed,mutation,large,ordinal;
static u8 scratch[1100000];
static void read_all(void*ptr,u32 n){u8*p=ptr;s32 got;while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(3),"b"(0),"c"(p),"d"(n):"memory");if(got<=0||(u32)got>n)__builtin_trap();p+=got;n-=got;}}
static void write_all(const void*ptr,u32 n){const u8*p=ptr;s32 got;while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(4),"b"(1),"c"(p),"d"(n):"memory");if(got<=0||(u32)got>n)__builtin_trap();p+=got;n-=got;}}
static u32 get(const void*p,u32 n){u32 v=0;__builtin_memcpy(&v,p,n);return v;}
static void put(void*p,u32 v,u32 n){__builtin_memcpy(p,&v,n);}
static void decode(void){u32 i,j,k,n,v;u8*p;for(i=0;i<sizeof(numeric)/sizeof(numeric[0]);i++){
 n=numeric[i].large?large*3:numeric[i].count;for(j=0;j<n;j++){p=(u8*)(numeric[i].address+j*numeric[i].stride);v=0;for(k=0;k<numeric[i].width;k++)v=(v<<8)|p[k];put(p,v,numeric[i].width);}}}
static void snapshot(void){u32 i,j,k,off=0,n,v,start,len;u8*q;for(i=0;i<sizeof(regions)/sizeof(regions[0]);i++){
 start=regions[i].address;len=regions[i].large?(large?large*12+16:0):regions[i].bytes;if(!len)continue;
 for(j=0;j<len;j++)scratch[off+j]=((u8*)start)[j];
 for(j=0;j<sizeof(numeric)/sizeof(numeric[0]);j++){n=numeric[j].large?large*3:numeric[j].count;
  if(!n||numeric[j].address<start||numeric[j].address>=start+len)continue;
  for(k=0;k<n;k++){u32 a=numeric[j].address+k*numeric[j].stride,w=numeric[j].width,t;v=get((void*)a,w);q=scratch+off+a-start;for(t=0;t<w;t++)q[t]=(u8)(v>>(8*(w-1-t)));}}
 off+=len;if(off>sizeof(scratch))__builtin_trap();}write_all(scratch,off);}
static void observe(u32 target,const u32*args,u32 n){u32 row[4],j;row[0]=target;row[1]=n;for(j=0;j<n;j++)row[2+j]=args[j];write_all(row,(n+2)*4);snapshot();if(++ordinal>=1024)__builtin_trap();}
static u32 primary(void){static const u8 ids[]={0,1,186,128,64,17,185,100};return ids[seed%8];}
static u8*resource(u32 i){return nativeArena.bytes+i*128+0x38;}
static void effect(u32 target,u32 record,u32 slot){u32 a=primary(),alt=(a+1)%187,j,g;ActorRelease*p;
 if(!mutation)return;
 if(target==0x150843AC){p=(ActorRelease*)record;j=(record-(u32)nativePool.actors)/0x32C;if(j>=25||slot>=7)__builtin_trap();
  {static const u8 counts[]={1,7,3,0};p->count=counts[(seed+ordinal)%4];}p->ids=nativeIDs.bytes+((j+1)%25)*8;
  p->pair[(slot*2+1)%14]=resource(alt);D_800D19A0[a]=resource(alt);D_800C5338[a]=nativeLinks.groups[ordinal&1].entries;D_800C5628[a]=ordinal%4;
  D_800D1F80[a]^=47;{static const u8 values[]={0,1,255,2};D_800D2040[a]=values[ordinal%4];}
 }else if(target==0x1510D720){static const u16 counts[]={1,3,0,2};D_800C5628[a]=counts[ordinal%4];D_800C5338[a]=nativeLinks.groups[(ordinal+1)&1].entries;
  for(g=0;g<2;g++)nativeLinks.groups[g].entries[(ordinal%7)+1].tag=(ordinal&1)?0x80000000UL:0;D_800D1F80[a]=(u8)ordinal;
 }else{static const u8 timers[]={0,1,255,254};if(target!=0x10004074)__builtin_trap();D_800D19A0[a]=resource(alt);D_800D2040[a]=timers[seed%4];D_800D1F80[a]=0xA7;}}
__attribute__((noinline))void func_150843AC(u8*p,s32 slot){u32 args[2]={(u32)p,(u32)slot};observe(0x150843AC,args,2);effect(0x150843AC,(u32)p,(u32)slot);}
__attribute__((noinline))void func_1510D720(s32 handle){u32 arg=(u32)handle;observe(0x1510D720,&arg,1);effect(0x1510D720,0,0);}
__attribute__((noinline))void func_10004074(void*p){u32 arg=(u32)p;observe(0x10004074,&arg,1);effect(0x10004074,0,0);}
__attribute__((force_align_arg_pointer))void _start(void){u32 c,i,header[4],bytes,total;for(c=0;c<CASE_COUNT;c++){
 read_all(header,sizeof(header));seed=header[0];mutation=header[1];large=header[2];ordinal=0;total=0;
 for(i=0;i<sizeof(regions)/sizeof(regions[0]);i++){bytes=regions[i].large?(large?large*12+16:0):regions[i].bytes;if(bytes){read_all((void*)regions[i].address,bytes);total+=bytes;}}
 if(total!=header[3])__builtin_trap();decode();invokeExpiry();header[0]=header[1]=0;write_all(header,8);snapshot();}
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");__builtin_unreachable();}
'''
def descriptors():
    nums=[(LISTS,187,4,4,0),(COUNTS,187,2,2,0),(USES,187,4,4,0),(RES,187,4,4,0)]
    for actor in range(26):
        p=POOL+actor*812;nums.extend(((p,1,4,4,0),(p+0x28c,15,4,4,0)))
    for group in range(2):nums.append((LINKS+group*256,24,4,4,0))
    nums.append((BIG,0,4,4,1))
    addresses=public_addresses(Case());segments=[]
    for a in addresses:
        if segments and a==segments[-1][0]+segments[-1][1]:segments[-1][1]+=1
        else:segments.append([a,1])
    regions_=[(p,n,0) for p,n in segments]+[(BIG-8,0,1)]
    return nums,regions_
def prepare():
    assert json.loads((O/'guest-v55.json').read_bytes())['passed'] and json.loads((O/'transfer-v57.json').read_bytes())['passed']
    source=(O/'candidate-v49.c').read_text();start=source.index('/* Expire unreferenced');end=source.index('\n}',start)+2
    root='#include "native-types-v59.h"\n'+source[start:end]+'\n'
    cases=[c for c in corpus() if c.alias!=2];nums,regions_=descriptors()
    ntable='static const Numeric numeric[]={'+','.join('{'+','.join(map(str,row))+'}' for row in nums)+'};'
    rtable='static const Region regions[]={'+','.join('{'+','.join(map(str,row))+'}' for row in regions_)+'};'
    harness=HARNESS.replace('NUMERIC_TABLE',ntable).replace('REGION_TABLE',rtable).replace('CASE_COUNT',str(len(cases)))
    files={'native-types-v59.h':HEADER,'native-root-v59.c':root,'native-harness-v59.c':harness,'native-caller-v59.c':'#include "native-types-v59.h"\n__attribute__((noinline))void invokeExpiry(void){func_15084A18();}\n'}
    for name,txt in files.items():p=O/name;assert not p.exists();p.write_text(txt)
    inp=O/'native-input-v59.bin';exp=O/'native-expected-v59.bin';assert not inp.exists() and not exp.exists()
    with inp.open('wb') as f,exp.open('wb') as g:
        for index,c in enumerate(cases):
            initial=fixture(c);addresses=public_addresses(c);result,calls,obs=reference(initial,c,addresses);data=public_bytes(initial,c,addresses)
            f.write(struct.pack('<4I',c.seed,c.mutation,c.large,len(data)));f.write(data)
            for (t,args),snapshot in zip(calls,obs):g.write(struct.pack('<'+str(2+len(args))+'I',t,len(args),*args));g.write(snapshot)
            g.write(bytes(8));g.write(public_bytes(result,c,addresses))
            if index%16==0:print(json.dumps(dict(native_vectors=index+1,total=len(cases))),flush=True)
    return O/'native-root-v59.c',cases
def compile_run(opt,label,root):
    exe=O/label;assert not exe.exists();layout={'nativePool':POOL-8,'nativeLists':LISTS-8,'nativeUses':USES-8,'nativeResources':RES-8,'nativeTimers':REFS-8,'nativeArena':ARENA-8,'nativeIDs':IDS-8,'nativeLinks':LINKS-8,'nativeBig':BIG-8}
    cmd=native_command(opt)+['-flto','-fstrict-aliasing','-Wstrict-aliasing=2',str(root),str(O/'native-harness-v59.c'),str(O/'native-caller-v59.c')]+[f'-Wl,--section-start=.public_{name}={addr:#x}' for name,addr in layout.items()]+['-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    out=O/(label+'-output.bin');assert not out.exists()
    with (O/'native-input-v59.bin').open('rb') as f,out.open('wb') as g:q=subprocess.run([str(exe)],cwd=R,stdin=f,stdout=g,stderr=subprocess.PIPE,timeout=60)
    (O/(label+'-stderr.log')).write_bytes(q.stderr);return q.returncode,out.read_bytes(),cmd
def main():
    dest=O/'native-v59.json';assert not dest.exists();root,cases=prepare();expected=(O/'native-expected-v59.bin').read_bytes();commands=[]
    for opt in('-O0','-O2','-O3'):
        rc,actual,cmd=compile_run(opt,'native-v59-'+opt[1:],root);assert rc==0 and actual==expected,(opt,rc,len(actual),len(expected),next((i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b),None));commands.append(cmd)
        print(json.dumps(dict(native_profile=opt,passed=True,cases=len(cases))),flush=True)
    text=root.read_text();controls=[]
    changes={'timer-sentinel':('*timer != 255','*timer != 254'),'slot-count':('slot < cursor[0x2C9]','slot + 1 < cursor[0x2C9]'),
     'unsigned-tag':('->tag >= 0x10000000U','->tag > 0x10000000U'),'unsigned-count':('offset < D_800C5628[identity]','offset < (s16)D_800C5628[identity]'),
     'release-offset':('*resource - 0x38','*resource - 0x34'),'timer-decrement':('(*timer)--','(*timer) -= 2')}
    for label,(a,b) in changes.items():
        assert text.count(a)==1,(label,text.count(a));p=O/('native-negative-v59-'+label+'.c');assert not p.exists();p.write_text(text.replace(a,b));rc,actual,_=compile_run('-O2','native-negative-v59-'+label,p)
        assert rc==0 and actual!=expected,(label,rc,len(actual));controls.append(label)
    result=dict(passed=True,cases_per_profile=len(cases),native_executions=len(cases)*3,profiles=['O0','O2','O3'],effective_compiled_controls=controls,
      SDK32_separate_typed_caller_LTO_strict_aliasing_trapping_UBSan=True,actual_struct127_size_and_count_offset_checked=True,typed_resource_and_actor_backing=True,
      original_pointer_bits_with_fixed_address_sections=True,full_public_bytes_provider_arguments_and_call_snapshots_equal=True,
      endian_numeric_fields_explicitly_canonicalized=True,byte_ID_ref_timer_aliases_covered=True,cross_type_entry_actor_alias_guest_only=True,
      unsigned_halfword_edges=[0,32768,65535],source_installed=False,matching_credit=0,commands=commands)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='commands'}),flush=True)
if __name__=='__main__':main()
