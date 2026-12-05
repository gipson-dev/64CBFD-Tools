"""Separate SDK32 target/caller/provider against independent binary32 wire cases."""
from pathlib import Path
from dataclasses import replace
import json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_trail_history_update_151b7998_match as p
from tools.tests import game_trail_history_update_151b7998_models as g
def owner(m):
    b=bytearray(g.data(m,g.OWNER-32,256));b[32+148:32+152]=bytes(4);return bytes(b)
def records(m):
    b=bytearray(g.data(m,g.RECORDS-32,2624))
    for i in range(128):
        for j in(0,4,8,12):at=32+20*i+j;b[at:at+4]=b[at:at+4][::-1]
    return bytes(b)
def cases():
    caps=(1,2,3,4,7,10,12,20,32,127)
    for i in range(1024):
        cap=caps[i%10];count=(-128,-1,0,1,2,3,19,127)[(i//3)%8]
        yield g.Case(capacity=cap,head=(i//7)%cap,tail=(i//11)%cap,count=count,pattern=(i//13)%7,rm=(i//5)%4,seed=i%16,limit=(g.bits(1198.),g.bits(1.),0)[(i//17)%3],null_records=count<2 and i%3==0)
def corpus(path):
    with path.open('xb')as out:
        for c in cases():
            initial=g.fixture(c);final,_,_,_=g.reference(initial,c);csr=0x1f80|([0,3,2,1][c.rm]<<13)
            out.write(struct.pack('<3I',c.limit,csr,int(c.null_records))+owner(initial)+records(initial)+owner(final)+records(final))
    assert path.stat().st_size==1024*5772
def header():
    source=(p.O/'selected-source.c').read_text();a=source.index('typedef struct {');b=source.index('} ActorPosition151B6320;',a)+len('} ActorPosition151B6320;');vector=source[a:b]
    end=source.index('} TrailOwner151B77F4;')+len('} TrailOwner151B77F4;');a=source.rindex('typedef struct {',0,source.index('} TrailRecord151B77F4;'));types=source[a:end]
    return '#include <ultra64.h>\n#include "native_runtime.h"\n'+vector+'\n'+types+'''
extern f32 D_800AA484;
s32 func_151B7998(TrailOwner151B77F4 *);
_Static_assert(sizeof(void*)==4&&sizeof(long)==4,"SDK32");
_Static_assert(sizeof(TrailOwner151B77F4)==156&&__builtin_offsetof(TrailOwner151B77F4,records)==148,"owner156/records94");
_Static_assert(sizeof(TrailRecord151B77F4)==20&&__builtin_offsetof(TrailRecord151B77F4,distance)==12&&__builtin_offsetof(TrailRecord151B77F4,opacity)==16,"record20");
'''
HARNESS=r'''
f32 D_800AA484;u32 N248_route;
typedef struct {u32 limit,initialCSR,nullRecords;u8 ownerIn[256],recordsIn[2624],ownerExpected[256],recordsExpected[2624];} Wire;
typedef struct {u8 low[32];TrailOwner151B77F4 value;u8 high[68];} OwnerArena;
typedef struct {u8 low[32];TrailRecord151B77F4 value[128];u8 high[32];} RecordArena;
_Static_assert(sizeof(Wire)==5772&&sizeof(OwnerArena)==256&&sizeof(RecordArena)==2624,"wire/arenas");
static Wire w;static OwnerArena owner;static RecordArena records;
static u32 csr(void){u32 x;__asm__ volatile("stmxcsr %0":"=m"(x));return x;}
static void setcsr(u32 x){__asm__ volatile("ldmxcsr %0"::"m"(x):"memory");}
extern s32 call_target(TrailOwner151B77F4 *);
static void prepare(void){memcpy(&owner,w.ownerIn,256);memcpy(&records,w.recordsIn,2624);owner.value.records=w.nullRecords?0:records.value;memcpy(&D_800AA484,&w.limit,4);setcsr(w.initialCSR);}
static int verify(s32 result){u8 observed[256];u32 control=csr()&~63U;if(result!=1||control!=w.initialCSR||owner.value.records!=(w.nullRecords?0:records.value))return 1;memcpy(observed,&owner,256);memset(observed+32+148,0,4);return memcmp(observed,w.ownerExpected,256)||memcmp(&records,w.recordsExpected,2624);}
static void diagnostic(unsigned i){char b[18]="native case 0000\n";unsigned j;b[17]=0;for(j=0;j<4;j++)b[12+j]="0123456789abcdef"[(i>>(12-4*j))&15];__asm__ volatile("int $0x80"::"a"(4),"b"(2),"c"(b),"d"(17):"memory");}
__attribute__((used,externally_visible)) int main(void){u32 saved=csr();for(N248_route=0;N248_route<2;N248_route++){FILE *f=fopen(CASE_PATH,"rb");unsigned i;if(!f)return 43;for(i=0;i<1024;i++){s32 answer;if(fread(&w,sizeof(w),1,f)!=1)return 44;prepare();answer=call_target(&owner.value);if(verify(answer)){diagnostic(i);setcsr(saved);fclose(f);return 42;}}fclose(f);}setcsr(saved);return 0;}
'''
def main():
    where=p.O/'native-sdk32';assert not where.exists();where.mkdir();root=Path(tempfile.mkdtemp(prefix='cbfd-n248-native-'));path=root/'cases.bin';corpus(path);shutil.copyfile(path,where/'cases.bin');pre=header()
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    (where/'provider.c').write_text(pre+HARNESS.replace('CASE_PATH',json.dumps(str(path))))
    (where/'caller.c').write_text(pre+'extern u32 N248_route;\ns32 call_target(TrailOwner151B77F4 *p){s32(*volatile fn)(TrailOwner151B77F4*)=func_151B7998;return N248_route?fn(p):func_151B7998(p);}\n')
    source=(p.O/'selected-source.c').read_text();a,b=p.function_span(source,p.FN);body=source[a:b]
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(where),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    def run(name,text,opt='-O2',lto=False,expected=0):
        src=where/(name+'-target.c');src.write_text(pre+text+'\n');exe=where/(name+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(src),str(where/'caller.c'),str(where/'provider.c'),str(where/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-1800:]);dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);q=subprocess.run([str(dst)],capture_output=True,text=True,timeout=30);(where/(name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(name,q.returncode,q.stderr);print(json.dumps(dict(profile=name,exit=q.returncode)),flush=True);return dict(profile=name,exit=q.returncode)
    profiles=[run(name,body,opt,lto)for name,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    controls=[('limit-comparison','total > limit','total >= limit'),('cut-x','dx = x1 - x0','dx = x1 + x0'),('cut-y','y1 - dy * ratio','y1 - dx * ratio'),('opacity-scale','255.0f * reciprocal','254.0f * reciprocal'),('prune-count','owner->count--;','owner->count++;'),('opacity-byte','(u32)distance','(u32)(distance * 0.5f)'),('reciprocal','1.0f / total','2.0f / total'),('return','return 1;','return 0;')]
    for name,old,new in controls:assert old in body;run('wrong-'+name,body.replace(old,new,1),expected=42)
    row=dict(cases_per_profile=2048,executions=8192,profiles=profiles,separate_SDK32_target_provider_one_word_caller=True,direct_and_volatile_routes=True,owner156_record20_actual_capacity20_and_capacity127=True,full_owner_128_record_arenas_canaries_and_record_pointer_identity=True,all_four_rounding_modes_and_control_preserved=True,native_cast_exception_flags_not_cross_platform_contract=True,guest_FCSR_restoration_qualified_separately=True,finite_terminating_defined_unsigned_conversion_domain=True,strict_aliasing_trapping_UBSan_and_LTO_type_checks=True,independent_binary32_reference_wire_cases=True,effective_controls=len(controls),corpus_sha256=p.sha(where/'cases.bin'),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
