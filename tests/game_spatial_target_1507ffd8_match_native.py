"""SDK32 typed spatial predicate, public-state stream and compiled controls."""
from tools.tests.game_spatial_target_1507ffd8_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
BACKING=r"""
typedef struct {u8 before[16];NearbyGroupsAC030 value;u8 after[16];} NativeGroups;
typedef struct {u8 before[16];NearbyNodeAC030*values[208];u8 after[16];} NativeHeads;
typedef struct {u8 before[16];NearbyActorAC030 values[8];u8 after[16];} NativeActors;
typedef struct {NearbyNodeAC030 value;u8 tail[0x5C];} NativeNodeSlot;
typedef struct {u8 before[16];NativeNodeSlot values[6];u8 after[16];} NativeNodes;
typedef struct {u32 before;f32 value;u32 after;} NativeRange;
typedef struct {u32 value;u8 tail[12];} NativeMark;
extern NativeGroups nativeGroups;extern NativeHeads nativeHeads;extern NativeActors nativeActors;extern NativeNodes nativeNodes;extern NativeRange nativeRange;extern NativeMark nativeMark;
#define D_80086C50 (nativeGroups.value)
#define D_800DCE50 (nativeHeads.values)
#define D_800CC2D0 ((u8*)nativeActors.values)
#define D_8009BD04 (nativeRange.value)
"""
HARNESS=r"""
#include "native-types-v19.h"
NativeGroups nativeGroups __attribute__((section(".public_groups"),aligned(4),used));
NativeHeads nativeHeads __attribute__((section(".public_heads"),aligned(4),used));
NativeActors nativeActors __attribute__((section(".public_actors"),aligned(4),used));
NativeNodes nativeNodes __attribute__((section(".public_nodes"),aligned(4),used));
NativeRange nativeRange __attribute__((section(".public_range"),aligned(4),used));
NativeMark nativeMark __attribute__((section(".public_mark"),aligned(4),used));
typedef char layouts[sizeof(void*)==4&&sizeof(f32)==4&&sizeof(NearbyActorAC030)==0x32C&&sizeof(NearbyNodeAC030)==0xA4&&sizeof(NearbyGroupsAC030)==12&&sizeof(NativeNodeSlot)==256&&__builtin_offsetof(NearbyNodeAC030,next)==8&&__builtin_offsetof(NearbyNodeAC030,position)==0x98&&__builtin_offsetof(NearbyActorAC030,position)==0x14?1:-1];
static u32 seed,gate,accept,scenario,mutation,areaCount,angleCount,regionCount;
static NearbyActorAC030*currentActor;
typedef struct{u32 start,len;} Region;
static Region regions[8];static u8 scratch[8192];static u32 wordAddresses[256],wordCount;
static void raw_copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 get(const void*p){u32 v;raw_copy(&v,p,4);return v;}
static void put(void*p,u32 v){raw_copy(p,&v,4);}
static void read_all(void*ptr,u32 n){u8*p=ptr;s32 k;while(n){__asm__ volatile("int $0x80":"=a"(k):"0"(3),"b"(0),"c"(p),"d"(n):"memory");if(k<=0||(u32)k>n)__builtin_trap();p+=k;n-=k;}}
static void write_all(const void*ptr,u32 n){const u8*p=ptr;s32 k;while(n){__asm__ volatile("int $0x80":"=a"(k):"0"(4),"b"(1),"c"(p),"d"(n):"memory");if(k<=0||(u32)k>n)__builtin_trap();p+=k;n-=k;}}
static u32 decode(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void encode(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static void words(void){u32 i,j;wordCount=0;for(i=0;i<3;i++)wordAddresses[wordCount++]=0x80086c50+4*i;for(i=0;i<208;i++)wordAddresses[wordCount++]=0x800dce50+4*i;wordAddresses[wordCount++]=0x8009bd04;wordAddresses[wordCount++]=0x811f0000;for(i=0;i<3;i++)wordAddresses[wordCount++]=(u32)currentActor+0x14+4*i;for(i=0;i<6;i++){wordAddresses[wordCount++]=0x81100000+256*i+8;for(j=0;j<3;j++)wordAddresses[wordCount++]=0x81100000+256*i+0x98+4*j;}if(wordCount>256)__builtin_trap();}
static void snapshot(void){u32 i,j,off=0;for(i=0;i<regionCount;i++){u32 p=regions[i].start,n=regions[i].len;if(off+n>sizeof(scratch))__builtin_trap();raw_copy(scratch+off,(void*)p,n);for(j=0;j<wordCount;j++)if(p<=wordAddresses[j]&&wordAddresses[j]+4<=p+n)encode(scratch+off+wordAddresses[j]-p,get((void*)wordAddresses[j]));off+=n;}write_all(scratch,off);}
static void observe(u32 target,const u32*args,u32 n){u32 h[12],i;h[0]=target;h[1]=n;for(i=0;i<n;i++)h[i+2]=args[i];write_all(h,4*(n+2));snapshot();}
static void effect(u32 target,u32 n,NearbyNodeAC030*node){
 nativeMark.value++;
 if(target==0x150a3194&&(mutation&1)){currentActor->position.x=7.5f+(f32)n;currentActor->position.y=-9.25f+(f32)n;currentActor->position.z=5.5f+(f32)n;D_80086C50.values[0]=23;D_80086C50.values[1]=21;D_80086C50.values[2]=22;}
 if(target==0x15037698&&(mutation&2)){D_8009BD04=0.0f;D_80086C50.values[0]=22;D_80086C50.values[1]=23;D_80086C50.values[2]=21;D_800DCE50[23]=&nativeNodes.values[5].value;currentActor->position.y+=1.0f;if(n==1)node->next=&nativeNodes.values[4].value;}
}
__attribute__((noinline))void*func_150A3194(s32 kind,s32 type,s32 x,s32 y,s32 z){
 u32 a[]={(u32)kind,(u32)type,(u32)x,(u32)y,(u32)z};u32 n=++areaCount;
 observe(0x150a3194,a,5);effect(0x150a3194,n,0);
 return((gate==1&&n==1)||(gate==2&&n==2))?(void*)0x81234500:0;
}
__attribute__((noinline))s32 func_15037698(s32 index,s32 source,s32 basis,f32 x,f32 y,f32 z,f32*out,f32 limit,s32 bypass,s32 mode){
 u32 a[]={(u32)index,(u32)source,(u32)basis,get(&x),get(&y),get(&z),0xfeed007c,get(&limit),(u32)bypass,(u32)mode};
 u32 n=++angleCount,i,matches=0;NearbyNodeAC030*node=0;observe(0x15037698,a,10);
 for(i=0;i<6;i++){NearbyNodeAC030*p=&nativeNodes.values[i].value;if(get(&p->position.x)==a[3]&&get(&p->position.y)==a[4]&&get(&p->position.z)==a[5]){node=p;matches++;}}
 if(matches!=1)__builtin_trap();effect(0x15037698,n,node);out[0]=x;out[1]=y;out[2]=z;
 return accept&&n==accept?(s32)(seed%3==0?1:seed%3==1?0x100:0x80000000):0;
}
__attribute__((force_align_arg_pointer))void _start(void){
 u32 c,i,j,h[8],result[2];
 for(c=0;c<CASE_COUNT;c++){
  read_all(h,sizeof(h));seed=h[0];gate=h[1];accept=h[2];scenario=h[3];mutation=h[4];regionCount=h[7];areaCount=angleCount=0;currentActor=&nativeActors.values[seed%7];
  if(regionCount>8||(mutation&4)||h[6])__builtin_trap();read_all(regions,regionCount*sizeof(Region));
  for(i=0;i<regionCount;i++)read_all((void*)regions[i].start,regions[i].len);
  words();for(j=0;j<wordCount;j++){u8*p=(u8*)wordAddresses[j];put(p,decode(p));}
  result[0]=0;result[1]=(u32)invokeNearby(currentActor);write_all(result,8);snapshot();
 }
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");__builtin_unreachable();
}
"""

def regions(c):
    out=[]
    for p in addresses(c):
        if out and p==sum(out[-1]):out[-1][1]+=1
        else:out.append([p,1])
    return out

def prepare():
    cases=[c for c in corpus() if not c.stack_actor and not c.mutation&4 and c.scenario!=5]
    source=(O/'candidate-v7.c').read_text()
    start=source.index('typedef struct {\n    f32 x, y, z;\n} NearbyPositionAC030;')
    end=source.index('/* Find a nearby list',start)
    header='#include <ultra64.h>\n'+source[start:end]
    first=header.index('extern NearbyGroupsAC030 D_80086C50;')
    last=header.index('void *func_150A3194',first)
    header=header[:first]+BACKING+header[last:]
    header+='s32 func_1507FFD8(NearbyActorAC030 *);\ns32 invokeNearby(NearbyActorAC030 *);\n'
    root='#include "native-types-v19.h"\n'+source[end:]
    caller='#include "native-types-v19.h"\n__attribute__((noinline))s32 invokeNearby(NearbyActorAC030*p){return func_1507FFD8(p);}\n'
    for n,text in {'native-types-v19.h':header,'native-root-v19.c':root,'native-caller-v19.c':caller,'native-harness-v19.c':HARNESS.replace('CASE_COUNT',str(len(cases)))}.items():
        q=O/n;assert not q.exists();q.write_text(text)
    inp=O/'native-input-v19.bin';exp=O/'native-expected-v19.bin'
    assert not inp.exists() and not exp.exists()
    with inp.open('wb') as f,exp.open('wb') as g:
        for c in cases:
            initial=Machine(streams()[0],c).initial
            m,calls,obs,value=reference(initial,c);rr=regions(c)
            f.write(struct.pack('<8I',c.seed,c.gate,c.accept,c.scenario,c.mutation,c.phase,c.stack_actor,len(rr)))
            f.write(b''.join(struct.pack('<2I',*r) for r in rr));f.write(public(initial,c))
            for (t,a),snapshot in zip(calls,obs):
                g.write(struct.pack('<'+str(2+len(a))+'I',t,len(a),*a));g.write(snapshot)
            g.write(struct.pack('<2I',0,value));g.write(public(m,c))
    return O/'native-root-v19.c',cases

def compile_run(opt,label,root):
    exe=O/label;assert not exe.exists()
    layout={'groups':GROUPS-16,'heads':HEADS-16,'actors':BASE-16,'nodes':NODES-16,'range':RANGE-4,'mark':MARK}
    cmd=native_command(opt)+['-flto','-fstrict-aliasing','-Wstrict-aliasing=2',str(root),str(O/'native-harness-v19.c'),str(O/'native-caller-v19.c')]
    cmd+=[f'-Wl,--section-start=.public_{n}={p:#x}' for n,p in layout.items()]+['-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True)
    (O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    out=O/(label+'-output.bin');assert not out.exists()
    with (O/'native-input-v19.bin').open('rb') as f,out.open('wb') as g:
        q=subprocess.run([str(exe)],cwd=R,stdin=f,stdout=g,stderr=subprocess.PIPE,timeout=30)
    (O/(label+'-stderr.log')).write_bytes(q.stderr)
    with out.open('rb') as a,(O/'native-expected-v19.bin').open('rb') as b:
        equal=True
        while True:
            x=a.read(65536);y=b.read(65536)
            if x!=y:equal=False;break
            if not x:break
    return q.returncode,equal,cmd

def main():
    dest=O/'native-v19.json';assert not dest.exists();root,cases=prepare();commands=[]
    for opt in('-O0','-O2','-O3'):
        rc,equal,cmd=compile_run(opt,'native-v19-'+opt[1:],root)
        assert rc==0 and equal,(opt,rc,equal);commands.append(cmd)
        print(json.dumps(dict(profile=opt,cases=len(cases),passed=True)),flush=True)
    text=root.read_text()
    changes={
        'area-subtype':('func_150A3194(4, 5,','func_150A3194(4, 6,'),
        'strict-range':('distanceSquared < rangeSquared','distanceSquared <= rangeSquared'),
        'threshold-lifetime':('if (distanceSquared < rangeSquared)','if (distanceSquared < D_8009BD04)'),
        'actor-stride':('/ 0x32C,','/ 0x330,'),
        'angle-limit':('output, 90.0f,','output, 91.0f,'),
        'full-boolean-result':('return 1;','return 0x100;')}
    controls=[]
    for label,(a,b) in changes.items():
        assert a in text;changed=text.replace(a,b)
        if label=='threshold-lifetime':changed=changed.replace('    f32 rangeSquared;'+chr(10),'').replace('        rangeSquared = D_8009BD04;'+chr(10),'')
        p=O/('native-negative-v19-'+label+'.c');assert not p.exists();p.write_text(changed)
        rc,equal,_=compile_run('-O2','native-negative-v19-'+label,p)
        assert rc!=0 or not equal,(label,rc,equal);controls.append(label)
    report=dict(passed=True,cases_per_profile=len(cases),native_executions=len(cases)*3,profiles=['O0','O2','O3'],effective_compiled_controls=controls,
        SDK32_separate_typed_root_and_caller_LTO_strict_aliasing_trapping_UBSan=True,
        actual_actor812_node164_groups12_output_array12_layout_checked=True,all_public_bytes_provider_words_and_observations_equal=True,
        node_NaN_infinity_distance_equal_edge_and_mutable_threshold_groups_heads_and_links=True,
        invalid_actor_float_conversion_stack_actor_and_home_mutation_guest_only=True,
        no_C_dummy_padding_or_added_source_operations=True,comparison_streamed=True,source_installed=False,matching_credit=0,commands=commands)
    dest.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='commands'}),flush=True)
if __name__=='__main__':main()
