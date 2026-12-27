"""Separate SDK32 target, providers and five-word caller with live callback effects."""
from pathlib import Path
import json,shutil,subprocess,sys,tempfile
from tools.experiments import game_callback_particle_151b7328_match as p
def prefix():
    source=(p.O/'selected-source.c').read_text();a=source.index('typedef struct {');b=source.index('} ActorPosition151B6320;',a)+len('} ActorPosition151B6320;');point=source[a:b];a=source.index('typedef struct { u8 retained00[0x14]');b=source.index('/* Submit one randomized particle',a);c=source.index('typedef struct {',b);d=source.index('/* Create a callback-owned record',c)
    return '#include <ultra64.h>\n#include "native_runtime.h"\n'+point+'\n'+source[a:b]+'\n'+source[c:d]+'''\nu8 *func_15147A80(void *,s32,s32,s32,s32,s32,s32,s32,void *,u8,s32);
extern u8 *func_151B7328(const void *,u8,s32,u8,s32);
_Static_assert(sizeof(void*)==4&&sizeof(long)==4,"SDK32");
_Static_assert(sizeof(CallbackRequest151B7328)==28&&sizeof(CallbackPayload151B7328)==16&&sizeof(ParticleDefinition151B7144)==112,"packet extents");
'''
HARNESS=r'''
ActorPosition151B6320 D_800A5480;
ParticlePalette151B7328 D_800AA460;
f32 D_800AA480;
u32 N245_route;
typedef struct { u8 first[16]; ActorPosition151B6320 position; u8 rest[124]; CallbackPayload151B7328 *payload; } Record;
typedef struct { CallbackPayload151B7328 header; u8 bytes[64]; } Allocation;
_Static_assert(__builtin_offsetof(Record,payload)==0x98,"record payload pointer");
static Record record;
static Allocation aux,alternate;
static CallbackRequest151B7328 *request;
static u8 input[64],expected[112],particle[112];
static u32 caseNumber,calls,integerCalls,bad,copyCalls,sampleBits,numbers[3],expectedFP,expectedCSR;
static u8 callbackIndex,priority;
static s32 payloadBytes,context;
static u32 csr(void){u32 x;__asm__ volatile("stmxcsr %0":"=m"(x));return x;}
static void setcsr(u32 x){__asm__ volatile("ldmxcsr %0"::"m"(x):"memory");}
static f32 real(u32 v){f32 x;memcpy(&x,&v,4);return x;}
static u32 bits(f32 x){u32 v;memcpy(&v,&x,4);return v;}
static u32 epochCSR(unsigned n){return 0x1f80U|(((caseNumber/256+n)%4)<<13)|((caseNumber+n*7)%64);}
static int allocates(void){return(caseNumber%8)!=0;}
static int succeeds(void){return(caseNumber%8)!=1;}
static int mutates(void){return(caseNumber&2)!=0;}
static u32 vectorBits(unsigned epoch,unsigned i){return mutates()?0x3f000000U+epoch*0x10000U+i*0x1000U:0x3fa00000U+i*0x100000U;}
static u32 requestBits(unsigned epoch,unsigned i){return mutates()?0x40000000U+epoch*0x10000U+i*0x1000U:vectorBits(0,i);}
static u32 colorWord(unsigned epoch,unsigned i){return mutates()?0xfedcba00U+epoch*7U+i:0x12345600U+i*17U;}
static u32 addendBits(unsigned epoch){return mutates()?0x3e000000U+epoch*0x10000U:0x41c80000U;}
static void change(unsigned epoch){unsigned i;for(i=0;i<3;i++){u32 v=vectorBits(epoch,i);memcpy((u8 *)&D_800A5480+4*i,&v,4);if(request){v=requestBits(epoch,i);memcpy((u8 *)&request->position+4*i,&v,4);}}for(i=0;i<4;i++)D_800AA460.entries[i]=(s32)colorWord(epoch,i);{u32 v=addendBits(epoch);memcpy(&D_800AA480,&v,4);}}
static void boundary(unsigned wanted){++calls;if(calls!=wanted||csr()!=(wanted==5?expectedCSR:epochCSR(wanted-1)))bad=1;if(mutates())change(wanted);setcsr(epochCSR(wanted));}
static void put32(unsigned at,u32 v){memcpy(expected+at,&v,4);}
static void put16(unsigned at,u16 v){memcpy(expected+at,&v,2);}
u8 *func_15147A80(void *q,s32 size,s32 entry,s32 active,s32 first,s32 second,s32 resources,s32 value,void *optional,u8 mode,s32 ctx){
    CallbackRequest151B7328 *r=q;unsigned i;request=r;
    if(size!=payloadBytes+16||entry!=20||active||first!=14||second!=14||resources||value||optional||mode!=priority||ctx!=context||r->duration!=300||r->flags!=20||r->kind!=16||r->mode!=2||r->count!=20)bad=1;
    for(i=0;i<3;i++){u32 v;memcpy(&v,(u8 *)&r->position+4*i,4);if(v!=vectorBits(0,i))bad=1;}
    /* The original factory carries six unspecified request bytes unchanged. */
    memcpy(&record.position,q,28);record.payload=&aux.header;boundary(1);return allocates()?(u8 *)&record:0;
}
/* Compiler calls resolve here; explicit copying avoids recursion under -fno-builtin. */
void *memcpy(void *dst,const void *src,unsigned n){u8 *d=dst;const u8 *s=src;unsigned i;for(i=0;i<n;i++)d[i]=s[i];return dst;}
static s32 commonCallback(void *r,void *pos){
    unsigned i;Record *owner=r;if(owner!=&record||pos!=&record.position||aux.header.particle||aux.header.payload!=aux.bytes||aux.header.callback!=callbackIndex)bad=1;
    for(i=0;i<(unsigned)payloadBytes;i++)if(aux.bytes[i]!=input[i])bad=1;
    if(caseNumber&4)record.payload=&alternate.header;boundary(2); /* Native copies are ordinary C library calls, not providers. */
    return succeeds()?(caseNumber&1?-1:1):0;
}
static s32 callback0(void *r,void *p){if(callbackIndex!=0)bad=1;return commonCallback(r,p);}
static s32 callback1(void *r,void *p){if(callbackIndex!=1)bad=1;return commonCallback(r,p);}
s32 (*D_8008FB90[])(void *,void *)={callback0,callback1};
void func_1516972C(u8 *r){if(r!=(u8 *)&record)bad=1;boundary(3);}
s32 func_150ADA20(void){unsigned n=integerCalls++;if(n>=3){bad=1;return 0;}boundary(n==0?3:n==1?5:6);return(s32)numbers[n];}
f32 func_150ADA68(void){boundary(4);return real(sampleBits);}
void *func_15130280(ParticleDefinition151B7144 *q,u8 kind,void *extra,s32 size,u8 mode,s32 ctx){
    unsigned i;if(kind!=1||extra||size||mode!=priority||ctx!=context)bad=1;
    for(i=0;i<103;i++)if(((u8 *)q)[i]!=expected[i])bad=1;
    memcpy(particle,q,112);for(i=0;i<103;i++)if(particle[i]!=expected[i])bad=1;
    boundary(7);return caseNumber&1?particle:0;
}
extern u8 *call_target(const void *,u8,s32,u8,s32);
static void prepare(void){
    static const u32 rng[]={0,1,2,3,0x7fffffffU,0x80000000U,0xffffffffU};
    static const u32 samples[]={0,0x80000000U,0x3e800000U,0x3f000000U,0x3f800000U,0xbf800000U,1,0x7f7fffffU,0xff7fffffU};
    unsigned i;f32 x,c=800.0f,addend;u32 save=csr();
    numbers[0]=rng[caseNumber%7];numbers[1]=rng[(caseNumber/3)%7];numbers[2]=rng[(caseNumber/7)%7];sampleBits=samples[(caseNumber/11)%9];
    callbackIndex=caseNumber&1;priority=caseNumber&255;context=(s32)(caseNumber*0x87654321U);payloadBytes=(s32[]){0,1,8,16,31}[caseNumber%5];
    memset(&record,0x59,sizeof(record));memset(&aux,0x37,sizeof(aux));memset(&alternate,0x83,sizeof(alternate));for(i=0;i<64;i++)input[i]=(u8)(caseNumber+i*13);
    request=0;change(0);calls=integerCalls=copyCalls=bad=0;
    memset(expected,0xa5,112);put32(0,0x200005);put32(4,0);put16(8,0x1303);put16(10,300);put32(12,0);put32(16,0);
    for(i=20;i<=28;i++)expected[i]=255;expected[29]=(u8)colorWord(2,numbers[0]&3);
    put16(30,1);put16(32,255);put16(34,1);put32(36,0x3f800000U);
    x=real(sampleBits);addend=real(addendBits(4));setcsr(epochCSR(4));__asm__ volatile("mulss %1,%0; addss %2,%0":"+x"(x):"x"(c),"x"(addend):"memory");expectedFP=bits(x);expectedCSR=csr();setcsr(save);put32(40,expectedFP);put32(44,expectedFP);
    for(i=0;i<3;i++){put32(48+4*i,requestBits(4,i));put32(60+4*i,vectorBits(4,i));put32(72+4*i,vectorBits(4,i));}
    put32(84,0);put32(88,0x4c000U|((numbers[1]&1)*64)|((numbers[2]&1)*128));put32(92,0);
    expected[96]=6;expected[97]=5;expected[98]=expected[99]=expected[100]=expected[102]=255;expected[101]=0;setcsr(epochCSR(0));
}
__attribute__((used,externally_visible)) int main(void){u32 save=csr();for(N245_route=0;N245_route<2;N245_route++)for(caseNumber=0;caseNumber<1024;caseNumber++){
    u8 *result;prepare();result=call_target(input,callbackIndex,payloadBytes,priority,context);
    if(result!=(allocates()&&succeeds()?(u8 *)&record:0))bad=1;
    if(allocates()&&succeeds()){if(calls!=7||integerCalls!=3||csr()!=epochCSR(7)||aux.header.particle!=(caseNumber&1?particle:0))bad=1;}else if(calls!=(allocates()?3:1)||integerCalls)bad=1;
    if(bad){setcsr(save);return 42;}
}setcsr(save);return 0;}
'''
def main():
    where=p.O/'native-sdk32';assert not where.exists();where.mkdir();pre=prefix();root=Path(tempfile.mkdtemp(prefix='cbfd-n245-native-'))
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    # This fixture supplies the copy routine itself so calls made by the target
    # and provider share one separately compiled implementation.
    runtime=(where/'native_runtime.c').read_text();start=runtime.find('void *memcpy(')
    if start>=0:
        brace=runtime.index('{',start);depth=1;j=brace+1
        while depth:depth+=(runtime[j]=='{')-(runtime[j]=='}');j+=1
        runtime=runtime[:start]+runtime[j:];(where/'native_runtime.c').write_text(runtime)
    (where/'provider.c').write_text(pre+HARNESS)
    (where/'caller.c').write_text(pre+'extern u32 N245_route;\nu8 *call_target(const void *a,u8 b,s32 c,u8 d,s32 e){u8*(*volatile fn)(const void*,u8,s32,u8,s32)=func_151B7328;return N245_route?fn(a,b,c,d,e):func_151B7328(a,b,c,d,e);}\n')
    selected=(p.O/'selected-source.c').read_text();a=selected.index('u8 *func_151B7328(');b=selected.index('\ntypedef',a);body=selected[a:b]
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(where),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    def run(name,text,opt='-O2',lto=False,expected=0):
        src=where/(name+'-target.c');src.write_text(pre+text+'\n');exe=where/(name+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(src),str(where/'caller.c'),str(where/'provider.c'),str(where/'native_runtime.c'),'-o',str(exe)];q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2400:]);dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);q=subprocess.run([str(dst)],capture_output=True,text=True);(where/(name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(name,q.returncode,q.stderr);print(json.dumps(dict(profile=name,exit=q.returncode)),flush=True);return dict(profile=name,exit=q.returncode)
    profiles=[run(name,body,opt,lto)for name,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    fixed_flags='0x4000 | 0x8000 | 0x40000' if '0x4000 | 0x8000 | 0x40000' in body else '0x4C000'
    controls=[('size','+ 16U','+ 15U'),('callback','D_8008FB90[callbackIndex]','D_8008FB90[callbackIndex ^ 1]'),('color','& 3','& 2'),('extent','* 800.0f','* 801.0f'),('flags',fixed_flags,'0x4C100'),('tail','packet.retained66[0] = 255','packet.retained66[0] = 254'),('return','return record;','return NULL;'),('saved-header','saved->particle =','(*(CallbackPayload151B7328 **)(record + 0x98))->particle =')]
    for name,old,new in controls:assert old in body;run('wrong-'+name,body.replace(old,new,1),expected=42)
    row=dict(cases_per_profile=2048,executions=8192,profiles=profiles,separate_target_provider_and_five_word_caller=True,direct_and_volatile_function_routes=True,SDK32_request28_header16_particle112=True,initialized_particle_bytes_observed=103,unspecified_particle_bytes_not_asserted_fixed=9,full_factory_request_copy_and_user_payload_copy=True,strict_aliasing_trapping_UBSan_LTO_type_checks=True,all_256_priority_bytes=True,two_callback_routes_and_failure_paths=True,live_exposed_request_and_global_mutations=True,record_payload_redirection_does_not_replace_saved_header=True,native_FP_sticky_and_rounding_boundaries_observed=True,hardware_FP_or_gameplay_acceptance_claimed=False,effective_controls=len(controls),owned_temp_root=str(root),source_installed=selected==(p.R/'conker/src/game/generated_1E37D0.c').read_text(),matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
