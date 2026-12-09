"""SDK32 constructor/caller, full defined-byte output and explicit indeterminate padding."""
from tools.tests.game_owner_ray_150efec8_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
BACKING=r'''
typedef u8 (*SelectorFunction11C2B0)(void);
typedef struct {u32 before;SelectorFunction11C2B0 function;u32 after;} NativeCallbackStorage;
typedef struct {u32 before;f32 first;f32 second;u32 after;} NativeFactorStorage;
typedef struct {u32 before;u32 value;u32 after;} NativeCounterStorage;
extern NativeCallbackStorage nativeCallback;extern NativeFactorStorage nativeFactors;extern NativeCounterStorage nativeCounter;
#define D_8008FD00 (nativeCallback.function)
#define D_800A1830 (nativeFactors.first)
#define D_800A1834 (nativeFactors.second)
'''
HARNESS=r'''
#include "native-types-v21.h"
NativeCallbackStorage nativeCallback __attribute__((section(".public_callback"),aligned(4),used));
NativeFactorStorage nativeFactors __attribute__((section(".public_factors"),aligned(4),used));
NativeCounterStorage nativeCounter __attribute__((section(".public_counter"),aligned(4),used));
u8 nativeOwner[0x350] __attribute__((section(".public_owner"),aligned(4),used));
u8 nativeOutput[0x220] __attribute__((section(".public_output"),aligned(4),used));
typedef char layouts[sizeof(void*)==4&&sizeof(f32)==4&&sizeof(s16)==2&&sizeof(OwnerRayPayload11C2B0)==12&&sizeof(OwnerRayDescriptor11C2B0)==88&&sizeof(OwnerRayParameters11C2B0)==108&&__builtin_offsetof(OwnerRayPayload11C2B0,value)==8&&__builtin_offsetof(OwnerRayDescriptor11C2B0,flags40)==0x40&&__builtin_offsetof(OwnerRayParameters11C2B0,selector59)==0x59&&__builtin_offsetof(OwnerRayParameters11C2B0,ownerLink)==0x60?1:-1];
static u32 seed,outcome,mutation,alias,alternate,stage,callbackDone,factoryDone;static u8*currentOwner;static u8*currentOutput;
static const u32 floats[]={FLOATS_TABLE};
typedef struct{u32 start,len;}Region;static Region regions[8];static u32 regionCount;static u8 scratch[2048];
static void raw_copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 get(const void*p,u32 n){u32 v=0;raw_copy(&v,p,n);return v;}static void put(void*p,u32 v,u32 n){raw_copy(p,&v,n);}
static void read_all(void*ptr,u32 n){u8*p=ptr;s32 got;while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(3),"b"(0),"c"(p),"d"(n):"memory");if(got<=0||(u32)got>n)__builtin_trap();p+=got;n-=got;}}
static void write_all(const void*ptr,u32 n){const u8*p=ptr;s32 got;while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(4),"b"(1),"c"(p),"d"(n):"memory");if(got<=0||(u32)got>n)__builtin_trap();p+=got;n-=got;}}
static void encode(u8*p,u32 v,u32 n){u32 j;for(j=0;j<n;j++)p[j]=(u8)(v>>(8*(n-1-j)));}
static u32 decode(const u8*p){return ((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void source_bytes(u8*out,const void*ptr,u32 n){u32 i;raw_copy(out,ptr,n);for(i=0;i<0x4c;i+=4)encode(out+i,get((const u8*)ptr+i,4),4);for(i=0x4c;i<0x54;i+=2)encode(out+i,get((const u8*)ptr+i,2),2);}
static void descriptor_bytes(u8*out,const void*ptr){u32 i;raw_copy(out,ptr,76);out[6]=out[7]=0;encode(out+2,get((const u8*)ptr+2,2),2);encode(out+4,get((const u8*)ptr+4,2),2);for(i=8;i<=12;i+=4)encode(out+i,get((const u8*)ptr+i,4),4);for(i=0x14;i<=0x40;i+=4)encode(out+i,get((const u8*)ptr+i,4),4);encode(out+0x48,get((const u8*)ptr+0x48,4),4);}
static void link_bytes(u8*out,const void*ptr){raw_copy(out,ptr,12);out[6]=out[7]=0;encode(out,get(ptr,4),4);encode(out+8,get((const u8*)ptr+8,4),4);}
static void snapshot(void){u32 i,j,off=0;u8 source[90],link[12],descriptor[76];u32 globals[]={0x8008fd00,0x800a1830,0x800a1834,0x800dc9f0};
 if(stage){descriptor_bytes(descriptor,currentOutput+0x18);source_bytes(source,currentOutput+0x110,90);if(stage==2)link_bytes(link,currentOutput+0x170);}
 for(i=0;i<regionCount;i++){u32 start=regions[i].start,n=regions[i].len;raw_copy(scratch+off,(void*)start,n);
  for(j=0;j<4;j++)if(start<=globals[j]&&globals[j]+4<=start+n)encode(scratch+off+globals[j]-start,get((void*)globals[j],4),4);
  if(((callbackDone&&(mutation&1))||(factoryDone&&(mutation&8)))&&start<=(u32)(currentOwner+0x50)&&(u32)(currentOwner+0x54)<=start+n)encode(scratch+off+(u32)(currentOwner+0x50)-start,get(currentOwner+0x50,4),4);
  if(stage)for(j=0;j<n;j++){u32 a=start+j,b=(u32)currentOutput;if(a>=b+0x18&&a<b+0x64)scratch[off+j]=descriptor[a-b-0x18];
   else if(a>=b+0x64&&a<b+0x70)scratch[off+j]=0;
   else if(a>=b+0x110&&a<b+0x16a)scratch[off+j]=source[a-b-0x110];
   else if(a>=b+0x16a&&a<b+0x170)scratch[off+j]=0;
   else if(a>=b+0x170&&a<b+0x17c)scratch[off+j]=stage==1?0:link[a-b-0x170];}
  off+=n;if(off>sizeof(scratch))__builtin_trap();}write_all(scratch,off);}
static void observe(u32 target,const u32*args,u32 n,const void*source,const void*descriptor,const void*link){u32 h[12],i;u8 packets[178];h[0]=target;h[1]=n;for(i=0;i<n;i++)h[2+i]=args[i];write_all(h,(n+2)*4);snapshot();for(i=0;i<sizeof(packets);i++)packets[i]=0;
 if(source)source_bytes(packets,source,90);if(descriptor)descriptor_bytes(packets+90,descriptor);if(link)link_bytes(packets+166,link);write_all(packets,sizeof(packets));}
__attribute__((noinline))void*memcpy(void*d,const void*s,u32 n){if(stage==1&&d==currentOutput+0x170&&n==12){u32 a[]={(u32)d,0xfeed0034,12};observe(0x10022ec0,a,3,0,0,s);raw_copy(d,s,n);stage=2;}else raw_copy(d,s,n);return d;}
__attribute__((noinline,section(".provider_select0"),used,aligned(4)))u8 selectDefault(void);
__attribute__((noinline,section(".provider_select1"),used,aligned(4)))u8 selectAlternate(void);
static u8 selectCommon(u32 target){observe(target,0,0,0,0,0);if(mutation&1){currentOwner[0x3b]^=0x55;put(currentOwner+0x50,0x13579bdf+seed,4);}if(mutation&2){put(&nativeFactors.first,floats[seed%11],4);put(&nativeFactors.second,floats[(seed+3)%11],4);nativeCallback.function=alternate?selectDefault:selectAlternate;}callbackDone=1;return (u8)(seed*73+0xc1);}
u8 selectDefault(void){return selectCommon(0x151d8fe0);}u8 selectAlternate(void){return selectCommon(0x151fffa0);}
__attribute__((noinline))u8*func_151407D0(void*source,s32 size,u8*descriptor,u8 kind,u8 mode,u8 first,u8 variant,s8 selector,u8 channel,s32 context){u32 i,a[]={0xfeed0098,(u32)size,0xfeed0040,kind,mode,first,variant,(u32)selector,channel,(u32)context};observe(0x151407d0,a,10,source,descriptor,0);factoryDone=1;if(size!=108)__builtin_trap();descriptor[1]=3;put(descriptor+0x40,get(descriptor+0x40,4)|0x40400000,4);
 if(mutation&8){currentOwner[0x3b]^=0xaa;put(currentOwner+0x50,0x2468ace0+seed,4);}if(!outcome)return 0;
 for(i=0;i<0x110;i++)currentOutput[i]=(u8)(seed*7+i*19+0x35);raw_copy(currentOutput+0x18,descriptor,88);raw_copy(currentOutput+0x110,source,(u32)size);put(currentOutput+0x154,0,4);currentOutput[0x169]=255;nativeCounter.value++;stage=1;return currentOutput;}
__attribute__((force_align_arg_pointer))void _start(void){u32 c,i,h[7],result[2];for(c=0;c<CASE_COUNT;c++){read_all(h,sizeof(h));seed=h[0];outcome=h[1];mutation=h[2];alias=h[3];alternate=h[4];regionCount=h[5];stage=callbackDone=factoryDone=0;currentOwner=(u8*)0x81100040;currentOutput=alias?currentOwner-0x100:(u8*)0x81102000;if(regionCount>8)__builtin_trap();read_all(regions,regionCount*sizeof(Region));
 for(i=0;i<regionCount;i++)read_all((void*)regions[i].start,regions[i].len);
 {u32 pointers[]={0x8008fd00,0x800a1830,0x800a1834,0x800dc9f0};for(i=0;i<4;i++)put((void*)pointers[i],decode((u8*)pointers[i]),4);}
 result[1]=(u32)invokeRay(currentOwner,(u8)(0xabcd1200+seed*37),(u8)(0x12348000+seed*53),(u8)(0x98760000+seed*71),(u8)(0xface0000+seed*97),(s32)(0x81234567+seed*0x10001),(u8)(0xbad00000+seed*113),(s32)(0x89abcdef+seed));result[0]=0;write_all(result,8);snapshot();}
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");__builtin_unreachable();}
'''
def regions(c):
    result=[]
    for p in addresses(c):
        if result and p==sum(result[-1]):result[-1][1]+=1
        else:result.append([p,1])
    return result
def native_public(m,c,phase=0):return public(m,c,phase=phase,native=True)
def prepare():
    cases=[c for c in corpus() if not c.stack_owner and not c.mutation&4]
    source=(O/'candidate-v17.c').read_text();start=source.index('typedef struct {\n    u8 *owner;\n    u8 identity;\n    u8 selector;');end=source.index('/* Create the ray effect',start)
    header='#include <ultra64.h>\n#include "structs.h"\n'+source[start:end]
    old='extern u8 (*D_8008FD00)(void);\nextern f32 D_800A1830, D_800A1834;';assert old in header;header=header.replace(old,BACKING)
    prototype='u8 *func_150EFEC8(u8 *,u8,u8,u8,u8,s32,u8,s32);\nu8 *invokeRay(u8 *,u8,u8,u8,u8,s32,u8,s32);\n'
    header+=prototype;root='#include "native-types-v21.h"\n'+source[end:source.index('\n/* Follow the active owner',end)]
    caller='#include "native-types-v21.h"\n__attribute__((noinline))u8*invokeRay(u8*p,u8 a,u8 b,u8 c,u8 d,s32 e,u8 f,s32 g){return func_150EFEC8(p,a,b,c,d,e,f,g);}\n'
    harness=HARNESS.replace('FLOATS_TABLE',','.join(hex(v)+'U' for v in FLOATS)).replace('CASE_COUNT',str(len(cases)))
    for n,s in {'native-types-v21.h':header,'native-root-v21.c':root,'native-caller-v21.c':caller,'native-harness-v21.c':harness}.items():p=O/n;assert not p.exists();p.write_text(s)
    inp=O/'native-input-v21.bin';exp=O/'native-expected-v21.bin';assert not inp.exists() and not exp.exists()
    with inp.open('wb') as f,exp.open('wb') as g:
        for c in cases:
            initial=Machine(streams()[0],c).initial;m,calls,obs,value=reference(initial,c);rr=regions(c)
            f.write(struct.pack('<7I',c.seed,c.outcome,c.mutation,c.alias,c.alternate,len(rr),0));f.write(b''.join(struct.pack('<2I',*r) for r in rr));f.write(public(initial,c))
            for (t,a),(snapshot,src,desc,link) in zip(calls,obs):
                phase=1 if t==COPY else 0;view=dict(zip(addresses(c),snapshot));g.write(struct.pack('<'+str(2+len(a))+'I',t,len(a),*a));g.write(native_public(view,c,phase))
                dd=bytearray(desc or bytes(76));dd[6:8]=bytes(2);ll=bytearray(link or bytes(12));ll[6:8]=bytes(2);g.write((src or bytes(90))+dd+ll)
            g.write(struct.pack('<2I',0,value));g.write(native_public(m,c,2))
    return O/'native-root-v21.c',cases
def compile_run(opt,label,root):
    exe=O/label;assert not exe.exists();layout={'callback':CALLBACK-4,'factors':C0-4,'counter':COUNT-4,'owner':OWNER-0x110,'output':OUTPUT-16,'select0':SELECT,'select1':ALTERNATE}
    cmd=native_command(opt)+['-flto','-fstrict-aliasing','-Wstrict-aliasing=2',str(root),str(O/'native-harness-v21.c'),str(O/'native-caller-v21.c')]
    cmd+=[f'-Wl,--section-start=.{"provider_" if n.startswith("select") else "public_"}{n}={p:#x}' for n,p in layout.items()]+['-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    symbols=subprocess.check_output(['nm',str(exe)],text=True)
    assert f'{SELECT:08x} T selectDefault' in symbols and f'{ALTERNATE:08x} T selectAlternate' in symbols
    out=O/(label+'-output.bin');assert not out.exists()
    with (O/'native-input-v21.bin').open('rb') as f,out.open('wb') as g:q=subprocess.run([str(exe)],cwd=R,stdin=f,stdout=g,stderr=subprocess.PIPE,timeout=30)
    (O/(label+'-stderr.log')).write_bytes(q.stderr)
    with out.open('rb') as a,(O/'native-expected-v21.bin').open('rb') as b:
        equal=True
        while True:
            x=a.read(65536);y=b.read(65536)
            if x!=y:equal=False;break
            if not x:break
    return q.returncode,equal,cmd
def main():
    dest=O/'native-v21.json';assert not dest.exists();root,cases=prepare();commands=[]
    for opt in('-O0','-O2','-O3'):
        rc,equal,cmd=compile_run(opt,'native-v21-'+opt[1:],root);assert rc==0 and equal,(opt,rc,equal);commands.append(cmd);print(json.dumps(dict(profile=opt,cases=len(cases),passed=True)),flush=True)
    text=root.read_text();controls=[]
    changes={'source-size':('&parameters, 0x6C','&parameters, 0x68'),'signed-selector':('parameters.selector59 = -1;','parameters.selector59 = 1;'),'duration':('descriptor.duration = 300;','descriptor.duration = 301;'),
        'owner-offset':('created + 0x170','created + 0x174'),'full-pointer':('return created;','return (u8 *)((u32)created & 255);'),'identity-lifetime':('    parameters.ownerLink.identity = owner[0x3B];\n','')}
    for label,(a,b) in changes.items():
        assert a in text;changed=text.replace(a,b)
        if label=='identity-lifetime':changed=changed.replace('    descriptor.preset = D_8008FD00();','    descriptor.preset = D_8008FD00();\n    parameters.ownerLink.identity = owner[0x3B];')
        p=O/('native-negative-v21-'+label+'.c');assert not p.exists();p.write_text(changed);rc,equal,_=compile_run('-O2','native-negative-v21-'+label,p);assert rc!=0 or not equal,(label,rc,equal);controls.append(label)
    report=dict(passed=True,cases_per_profile=len(cases),native_executions=len(cases)*3,profiles=['O0','O2','O3'],effective_compiled_controls=controls,
        SDK32_separate_typed_caller_LTO_strict_aliasing_trapping_UBSan=True,source108_descriptor88_owner12_and_field_offsets_checked=True,
        every_defined_public_byte_provider_word_and_initialized_packet_byte_equal=True,indeterminate_copied_padding_and_unfilled_owner_tail_explicitly_masked=True,
        source_object_is_full_108_bytes_and_descriptor_is_full_88_bytes_no_C_overread=True,callback_mutation_and_owner_output_alias_qualified=True,incoming_home_mutation_and_stack_owner_guest_only=True,
        comparison_streamed=True,source_installed=False,matching_credit=0,commands=commands)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='commands'}),flush=True)
if __name__=='__main__':main()
