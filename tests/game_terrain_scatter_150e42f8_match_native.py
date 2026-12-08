"""SDK32 separate caller/root, typed global backing, LTO and trapping UBSan."""
from tools.tests.game_terrain_scatter_150e42f8_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
HEADER=r'''
#include <ultra64.h>
typedef struct {u8 before[8];s16 xyz[3];u8 after[10];} CenterStorage;
typedef struct {u32 before;f32 value;u32 after;} HeightStorage;
typedef struct {u8 before[8];u8*base;u8 gap0[12];s32 count;u8 gap1[12];u32*table;u8 after[4];} GroundStorage;
typedef struct {u8 before[8];u32 values[32];u8 after[24];} TableStorage;
extern CenterStorage nativeCenter;extern HeightStorage nativeHeight;extern GroundStorage nativeGround;extern TableStorage nativeTable;
#define D_800D99F0 (nativeCenter.xyz)
#define D_800A1060 (*(const f32*)&nativeHeight.value)
#define D_800DBE3C (nativeGround.base)
#define D_800DBE4C (nativeGround.count)
#define D_800DBE5C (nativeGround.table)
s32 func_150ADA20(void);s32 func_1510F8D8(s32,s32,s32,u32*);u32 func_1510F8CC(u32);
void func_150E4550(f32,f32,f32,s32,u32,u8*,s32);void func_150E42F8(s32);void invokeScatter(s32);
typedef char widths[sizeof(void*)==4&&sizeof(s16)==2&&sizeof(s32)==4&&sizeof(f32)==4?1:-1];
typedef char groundLayout[sizeof(GroundStorage)==48&&__builtin_offsetof(GroundStorage,count)==24&&__builtin_offsetof(GroundStorage,table)==40?1:-1];
'''
HARNESS=r'''
#include "native-types-v28.h"
#define OWN(t,n) t n __attribute__((section(".public_" #n),aligned(4),used))
OWN(CenterStorage,nativeCenter);OWN(HeightStorage,nativeHeight);OWN(GroundStorage,nativeGround);OWN(TableStorage,nativeTable);
void*memcpy(void*d,const void*s,__SIZE_TYPE__ n){u8*a=d;const u8*b=s;__SIZE_TYPE__ j;for(j=0;j<n;j++)a[j]=b[j];return d;}
typedef struct {u32 start,len;} Region;typedef struct {u32 start,count,stride,width;} Numeric;
REGION_TABLE
NUMERIC_TABLE
static u32 seed,mutation,delta,ordinal,counters[4];static u32*escaped;static u8 scratch[512];
static void read_all(void*ptr,u32 n){u8*p=ptr;s32 got;while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(3),"b"(0),"c"(p),"d"(n):"memory");if(got<=0||(u32)got>n)__builtin_trap();p+=got;n-=got;}}
static void write_all(const void*ptr,u32 n){const u8*p=ptr;s32 got;while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(4),"b"(1),"c"(p),"d"(n):"memory");if(got<=0||(u32)got>n)__builtin_trap();p+=got;n-=got;}}
static u32 get(const void*p,u32 n){u32 v=0;memcpy(&v,p,n);return v;}
static void put(void*p,u32 v,u32 n){memcpy(p,&v,n);}
static void decode(void){u32 i,j,k,v;u8*p;for(i=0;i<sizeof(numeric)/sizeof(numeric[0]);i++)for(j=0;j<numeric[i].count;j++){p=(u8*)(numeric[i].start+j*numeric[i].stride);v=0;for(k=0;k<numeric[i].width;k++)v=(v<<8)|p[k];put(p,v,numeric[i].width);}}
static void snapshot(void){u32 i,j,k,t,v,off=0;for(i=0;i<sizeof(regions)/sizeof(regions[0]);i++){
 u32 start=regions[i].start,len=regions[i].len;for(j=0;j<len;j++)scratch[off+j]=((u8*)start)[j];
 for(j=0;j<sizeof(numeric)/sizeof(numeric[0]);j++)if(numeric[j].start>=start&&numeric[j].start<start+len)for(k=0;k<numeric[j].count;k++){
  u32 a=numeric[j].start+k*numeric[j].stride,w=numeric[j].width;v=get((void*)a,w);for(t=0;t<w;t++)scratch[off+a-start+t]=(u8)(v>>(8*(w-1-t)));}
 off+=len;if(off>sizeof(scratch))__builtin_trap();}write_all(scratch,off);}
static void observe(u32 t,const u32*args,u32 n){u32 a[9],i;a[0]=t;a[1]=n;for(i=0;i<n;i++)a[i+2]=args[i];write_all(a,(n+2)*4);snapshot();if(++ordinal>128)__builtin_trap();}
__attribute__((noinline))s32 func_150ADA20(void){static const s32 values[]={(-2147483647-1),-2147483647,-1001,-1000,-501,-500,-499,-1,0,1,499,500,501,1000,2147483647};u32 n=++counters[0];s32 value=values[(seed+n-1)%15];observe(0x150ada20,0,0);
 if(mutation&1){nativeCenter.xyz[0]=(s16)(0x1234+n);nativeCenter.xyz[2]=(s16)(0x9234+n);put(&nativeHeight.value,0x3f800000+n,4);}return value;}
__attribute__((noinline))s32 func_1510F8D8(s32 x,s32 y,s32 z,u32*out){static const s32 heights[]={-10000,-9999,0,1,-1,16777215,16777216,16777217,(-2147483647-1),2147483647};u32 n=++counters[1],args[]={(u32)x,(u32)y,(u32)z,0xfeed0058};s32 value=heights[(seed+n-1)%10];observe(0x1510f8d8,args,4);escaped=out;
 if((seed+n)%7!=0)*out=(seed+n)%11==0?0:0x81200000UL+delta;
 if(mutation&2){static const s32 counts[]={0,4,-1,2};nativeGround.base=(u8*)(0x81200000UL+((n&1)?12:0));nativeGround.count=counts[n%4];nativeGround.table=nativeTable.values+((n&1)?4:0);}return value;}
__attribute__((noinline))u32 func_1510F8CC(u32 value){u32 n=++counters[2],result=value&31;observe(0x1510f8cc,&value,1);if(mutation&4){*escaped=0xf1234567UL+n;nativeGround.base=(u8*)0x81200018UL;nativeGround.count=7;nativeTable.values[n%32]=0xdeadbeefUL+n;}return result;}
__attribute__((noinline))void func_150E4550(f32 x,f32 y,f32 z,s32 flag,u32 kind,u8*tri,s32 alpha){u32 args[7];memcpy(args,&x,4);memcpy(args+1,&y,4);memcpy(args+2,&z,4);args[3]=(u32)flag;args[4]=kind;args[5]=(u32)tri;args[6]=(u32)alpha;observe(0x150e4550,args,7);counters[3]++;if(mutation&2){nativeGround.count=4;nativeGround.base=(u8*)0x81200000UL;}}
__attribute__((force_align_arg_pointer))void _start(void){u32 c,i,h[6];for(c=0;c<CASE_COUNT;c++){
 read_all(h,sizeof(h));seed=h[0];mutation=h[2];delta=h[3];ordinal=0;escaped=0;for(i=0;i<4;i++)counters[i]=0;
 for(i=0;i<sizeof(regions)/sizeof(regions[0]);i++)read_all((void*)regions[i].start,regions[i].len);
 decode();invokeScatter((s32)h[1]);h[0]=h[1]=0;write_all(h,8);snapshot();}
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");__builtin_unreachable();}
'''
def prepare():
    cases=[c for c in corpus() if not c.alias and not c.limit]
    nums=[(CENTER,3,2,2),(SENTINEL,1,4,4),(BASE,1,4,4),(COUNT,1,4,4),(TABLE,1,4,4),(ARENA,32,4,4)]
    regions=[]
    for p in PUBLIC:
        if regions and p==sum(regions[-1]):regions[-1][1]+=1
        else:regions.append([p,1])
    ntable='static const Numeric numeric[]={'+','.join('{'+','.join(map(str,r))+'}' for r in nums)+'};'
    rtable='static const Region regions[]={'+','.join('{'+','.join(map(str,r))+'}' for r in regions)+'};'
    source=(O/'candidate-root-v20.c').read_text();root='#include "native-types-v28.h"\n'+source[source.index('/* Try terrain'):]
    files={'native-types-v28.h':HEADER,'native-root-v28.c':root,'native-harness-v28.c':HARNESS.replace('NUMERIC_TABLE',ntable).replace('REGION_TABLE',rtable).replace('CASE_COUNT',str(len(cases))),
        'native-caller-v28.c':'#include "native-types-v28.h"\n__attribute__((noinline))void invokeScatter(s32 n){func_150E42F8(n);}\n'}
    for n,s in files.items():p=O/n;assert not p.exists();p.write_text(s)
    inp=O/'native-input-v28.bin';exp=O/'native-expected-v28.bin';assert not inp.exists() and not exp.exists()
    with inp.open('wb') as f,exp.open('wb') as g:
        for c in cases:
            initial=fixture(c);m,calls,obs,prefix=reference(initial,c);assert not prefix
            f.write(struct.pack('<6I',c.seed,U(c.attempts),c.mutation,U(c.delta),U(c.extent),c.sentinel));f.write(public(initial))
            for (t,args),snapshot in zip(calls,obs):
                if t==QUERY:args=(*args[:3],0xfeed0058)
                g.write(struct.pack('<'+str(2+len(args))+'I',t,len(args),*args));g.write(snapshot)
            g.write(bytes(8));g.write(public(m))
    return O/'native-root-v28.c',cases
def compile_run(opt,label,root):
    exe=O/label;assert not exe.exists();layout={'nativeCenter':CENTER-8,'nativeHeight':SENTINEL-4,'nativeGround':BASE-8,'nativeTable':ARENA-8}
    cmd=native_command(opt)+['-flto','-fstrict-aliasing','-Wstrict-aliasing=2',str(root),str(O/'native-harness-v28.c'),str(O/'native-caller-v28.c')]+[f'-Wl,--section-start=.public_{n}={p:#x}' for n,p in layout.items()]+['-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    out=O/(label+'-output.bin');assert not out.exists()
    with(O/'native-input-v28.bin').open('rb') as f,out.open('wb') as g:q=subprocess.run([str(exe)],cwd=R,stdin=f,stdout=g,stderr=subprocess.PIPE,timeout=30)
    (O/(label+'-stderr.log')).write_bytes(q.stderr);return q.returncode,out.read_bytes(),cmd
def main():
    dest=O/'native-v28.json';assert not dest.exists();root,cases=prepare();expected=(O/'native-expected-v28.bin').read_bytes();commands=[]
    for opt in('-O0','-O2','-O3'):
        rc,actual,cmd=compile_run(opt,'native-v28-'+opt[1:],root)
        assert rc==0 and actual==expected,(opt,rc,len(actual),len(expected),next((i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b),None))
        commands.append(cmd);print(json.dumps(dict(profile=opt,cases=len(cases),passed=True)),flush=True)
    text=root.read_text();controls=[]
    changes={'unsigned-rng':('func_150ADA20() % 500','(u32)func_150ADA20() % 500'),'radius':('% 500','% 499'),'stride':('/ 12','/ 16'),
        'reload-sentinel':('(f32)y != noHeight','(f32)y != D_800A1060'),'query-height':('x, 10000, z','x, 9999, z'),'alpha-width':('triangleAddress, 255','triangleAddress, 254')}
    for label,(a,b) in changes.items():
        assert a in text;changed=text.replace(a,b)
        if label=='reload-sentinel':changed=changed.replace('    f32 noHeight;\n','').replace('        noHeight = D_800A1060;\n','')
        p=O/('native-negative-v28-'+label+'.c');assert not p.exists();p.write_text(changed);rc,actual,_=compile_run('-O2','native-negative-v28-'+label,p)
        assert rc==0 and actual!=expected,(label,rc,len(actual));controls.append(label)
    report=dict(passed=True,cases_per_profile=len(cases),native_executions=len(cases)*3,profiles=['O0','O2','O3'],effective_compiled_controls=controls,
        SDK32_separate_typed_caller_LTO_strict_aliasing_trapping_UBSan=True,actual_sdk_widths_and_typed_global_layouts_checked=True,
        all_public_bytes_provider_arguments_and_snapshots_equal=True,native_pointer_bits_preserved_with_fixed_address_typed_sections=True,
        signed_modulo_and_address_subtraction_edges_and_mutable_triangle_output=True,sentinel_read_is_const_qualified_over_mutable_native_backing=True,
        escaped_output_table_alias_and_INTMAX_prefix_guest_only=True,source_installed=False,matching_credit=0,commands=commands)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='commands'}),flush=True)
if __name__=='__main__':main()
