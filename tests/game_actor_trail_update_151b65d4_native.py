"""Separate SDK32 target/providers/caller against independent binary32 wire cases."""
from pathlib import Path
import json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_actor_trail_update_151b65d4_match as p
from tools.tests import game_actor_trail_update_151b65d4_models as g
from tools.tests import game_actor_trail_update_151b65d4_fp as fp
ARRAYS=(('oi',148),('pi',44),('ai',64),('ri',336),('api',44),('ari',336),('gi',12),('ph',44),('gh',12),('oe',148),('pe',44),('ae',64),('re',336),('ape',44),('are',336),('ge',12))
def endian(blob,fields):
    b=bytearray(blob)
    for at,n in fields:b[at:at+n]=b[at:at+n][::-1]
    return bytes(b)
def actor(m):return endian(g.data(m,g.ACTOR,64),[(i,4)for i in(0,20,24,28,60)])
def owner(m):return endian(g.data(m,g.OWNER,148),[(16,4),(20,4),(24,4),(30,2)])
def payload(m,a):return endian(g.data(m,a,44),[(i,4)for i in range(8,40,4)])
def records(m,a):return endian(g.data(m,a,336),[(i*28+j,4)for i in range(12)for j in(0,4,8,12,20,24)])
def globals_bytes(m):return b''.join(struct.pack('<I',g.read(m,a))for a in(g.DT,g.FACTOR,g.TEXFACTOR))
def native_cases():
    from dataclasses import replace
    for j in range(1024):
        cap=(1,2,3,4,7,8,10,12)[j%8]
        yield g.Case(active=0 if j%11==0 else 1,actor_identity=36 if j%13==0 else 37,speed=tuple(map(g.bits,(14.,14.75,15.,30.)))[j%4],capacity=cap,head=(j//7)%cap,tail=(j//11)%cap,count=(j//3)%cap,fraction=tuple(map(g.bits,(0.,.5,1.,1.25,2.,3.75,7.)))[j%7],sample=tuple(map(g.bits,(0.,.125,1.,2.,4.)))[j%5],texture=tuple(map(g.bits,(0.,16384.,16385.,65537.)))[j%4],mutation=j%4,rm=(j//4)%4,seed=j%16)
def corpus(path):
    count=0
    with path.open('xb')as out:
        for c in native_cases():
            before=g.fixture(c);after,ops,calls,obs,csr,outer,wraps=g.reference(before,c);initial=0x1f80|([0,3,2,1][c.rm]<<13);provider=0x1f80|([0,3,2,1][g.provider_csr(c)]<<13)|((c.seed*7)&63)
            def flags(operations):
                value=0
                for fn,a,b,old in operations:value|=fp.operation(a,b,fn,old&3)[1]
                return value
            delta=g.home(c)-24
            if calls:
                assert len(calls)==1 and len(ops)>=4
                helper=initial|flags(ops[:4]);final=provider|flags(ops[4:]);mid=dict(before);mid.update(obs[0][0])
                for j,b in enumerate(obs[0][1]):mid[delta+j]=b
                diff=struct.unpack('>3I',obs[0][1]);g.effect(mid,c,delta);newdiff=tuple(g.read(mid,delta+4*j)for j in range(3))
            else:helper=0;final=initial|flags(ops);mid=dict(before);diff=newdiff=(0,0,0)
            meta=(c.sample,c.mutation,initial,provider,helper,final,len(calls),1,*diff,*newdiff);assert len(meta)==14
            pieces=(owner(before),payload(before,g.PAYLOAD),actor(before),records(before,g.RECORDS),payload(before,g.ALT_PAYLOAD),records(before,g.ALT_RECORDS),globals_bytes(before),payload(mid,g.PAYLOAD),globals_bytes(mid),owner(after),payload(after,g.PAYLOAD),actor(after),records(after,g.RECORDS),payload(after,g.ALT_PAYLOAD),records(after,g.ALT_RECORDS),globals_bytes(after))
            assert list(map(len,pieces))==[n for _,n in ARRAYS]
            out.write(struct.pack('<14I',*meta)+b''.join(pieces));count+=1
    assert count==1024 and path.stat().st_size==1024*2080
    return count
def prefix():
    source=(p.O/'selected-source.c').read_text();a=source.index('typedef struct {');b=source.index('} ActorPosition151B6320;',a)+len('} ActorPosition151B6320;');point=source[a:b];a=source.index('typedef struct {\n    u32 active;');b=source.index('/* Add interpolated trail',a)
    return '#include <ultra64.h>\n#include "native_runtime.h"\n'+point+'\nextern f32 D_800BE9A4;\n'+source[a:b]+'''\ns32 func_151B65D4(TrailOwner151B65D4 *);
_Static_assert(sizeof(void*)==4&&sizeof(long)==4,"SDK32");
_Static_assert(sizeof(TrailOwner151B65D4)==156&&__builtin_offsetof(TrailOwner151B65D4,records)==0x94&&__builtin_offsetof(TrailOwner151B65D4,payload)==0x98,"owner");
_Static_assert(sizeof(TrailPayload151B65D4)==44&&sizeof(TrailActor151B65D4)==64&&sizeof(TrailPoint151B65D4)==28,"linked trail types");
'''
HARNESS=r'''
f32 D_800BE9A4,D_800AA474,D_800AA478;
u32 N246_route;
typedef struct {u32 sample,mutation,initialCSR,providerCSR,helperCSR,finalCSR,calls,result,delta[3],newDelta[3]; WIRE_ARRAYS } Wire;
_Static_assert(sizeof(Wire)==2080,"wire format");
typedef struct {u8 low[16];TrailOwner151B65D4 value;u8 high[16];} OwnerArena;
typedef struct {u8 low[16];TrailPayload151B65D4 value;u8 high[16];} PayloadArena;
typedef struct {u8 low[16];TrailActor151B65D4 value;u8 high[16];} ActorArena;
typedef struct {u8 low[16];TrailPoint151B65D4 value[12];u8 high[16];} RecordArena;
static Wire w;static OwnerArena owner;static PayloadArena payload,altPayload;static ActorArena actor;static RecordArena records,altRecords;static unsigned bad,calls;
static u32 csr(void){u32 x;__asm__ volatile("stmxcsr %0":"=m"(x));return x;}
static void setcsr(u32 x){__asm__ volatile("ldmxcsr %0"::"m"(x):"memory");}
static u32 bits(f32 x){u32 n;memcpy(&n,&x,4);return n;}
static f32 real(u32 n){f32 x;memcpy(&x,&n,4);return x;}
static void globals(const u8 *v){memcpy(&D_800BE9A4,v,4);memcpy(&D_800AA474,v+4,4);memcpy(&D_800AA478,v+8,4);}
static int guard(const u8 *a){unsigned j;for(j=0;j<16;j++)if(a[j]!=0xa7)return 1;return 0;}
f32 func_15143E64(f32 *delta){
    unsigned j;if(++calls!=1||w.calls!=1||csr()!=w.helperCSR)bad=1;
    for(j=0;j<3;j++)if(bits(delta[j])!=w.delta[j])bad=1;
    if(w.mutation&1){memcpy(delta,w.newDelta,12);memcpy(&payload.value.position,w.ph+8,12);globals(w.gh);}
    if(w.mutation&2){owner.value.payload=&altPayload.value;owner.value.records=altRecords.value;}
    setcsr(w.providerCSR);return real(w.sample);
}
extern s32 call_target(TrailOwner151B65D4 *);
static void prepare(void){
    memset(&owner,0xa7,sizeof(owner));memset(&payload,0xa7,sizeof(payload));memset(&actor,0xa7,sizeof(actor));memset(&records,0xa7,sizeof(records));memset(&altPayload,0xa7,sizeof(altPayload));memset(&altRecords,0xa7,sizeof(altRecords));
    memcpy(&owner.value,w.oi,148);memcpy(&payload.value,w.pi,44);memcpy(&actor.value,w.ai,64);memcpy(records.value,w.ri,336);memcpy(&altPayload.value,w.api,44);memcpy(altRecords.value,w.ari,336);
    owner.value.payload=&payload.value;owner.value.records=records.value;payload.value.actor=&actor.value;globals(w.gi);calls=bad=0;setcsr(w.initialCSR);
}
static int verify(s32 answer){
    u8 actualGlobals[12];unsigned redirected=w.calls&&(w.mutation&2);u32 final=csr();memcpy(actualGlobals,&D_800BE9A4,4);memcpy(actualGlobals+4,&D_800AA474,4);memcpy(actualGlobals+8,&D_800AA478,4);
    if((u32)answer!=w.result||calls!=w.calls||final!=w.finalCSR)bad=1;
    if(memcmp(&owner.value,w.oe,148)||memcmp((u8 *)&payload.value+4,w.pe+4,40)||memcmp(&actor.value,w.ae,64)||memcmp(records.value,w.re,336)||memcmp((u8 *)&altPayload.value+4,w.ape+4,40)||memcmp(altRecords.value,w.are,336)||memcmp(actualGlobals,w.ge,12))bad=1;
    if(owner.value.payload!=(redirected?&altPayload.value:&payload.value)||owner.value.records!=(redirected?altRecords.value:records.value)||payload.value.actor!=&actor.value)bad=1;
    if(guard(owner.low)||guard(owner.high)||guard(payload.low)||guard(payload.high)||guard(actor.low)||guard(actor.high)||guard(records.low)||guard(records.high)||guard(altPayload.low)||guard(altPayload.high)||guard(altRecords.low)||guard(altRecords.high))bad=1;
    return bad;
}
__attribute__((used,externally_visible)) int main(void){
    u32 saved=csr();for(N246_route=0;N246_route<2;N246_route++){FILE *f=fopen(CASE_PATH,"rb");unsigned i;if(!f)return 43;for(i=0;i<1024;i++){s32 answer;if(fread(&w,sizeof(w),1,f)!=1)return 44;prepare();answer=call_target(&owner.value);if(verify(answer)){setcsr(saved);fclose(f);return 42;}}fclose(f);}setcsr(saved);return 0;
}
'''
def main():
    where=p.O/'native-sdk32';assert not where.exists();where.mkdir();root=Path(tempfile.mkdtemp(prefix='cbfd-n246-native-'));path=root/'cases.bin';count=corpus(path);shutil.copyfile(path,where/'cases.bin');pre=prefix()
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    harness=HARNESS.replace('WIRE_ARRAYS',' '.join('u8 '+name+'['+str(n)+'];'for name,n in ARRAYS)).replace('CASE_PATH',json.dumps(str(path)))
    (where/'provider.c').write_text(pre+harness);(where/'caller.c').write_text(pre+'extern u32 N246_route;\ns32 call_target(TrailOwner151B65D4 *p){s32(*volatile fn)(TrailOwner151B65D4*)=func_151B65D4;return N246_route?fn(p):func_151B65D4(p);}\n')
    source=(p.O/'selected-source.c').read_text();a,b=p.function_span(source,p.FN);body=source[a:b];flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(where),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    def run(name,text,opt='-O2',lto=False,expected=0):
        src=where/(name+'-target.c');src.write_text(pre+text+'\n');exe=where/(name+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(src),str(where/'caller.c'),str(where/'provider.c'),str(where/'native_runtime.c'),'-o',str(exe)];q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr[-2200:]);dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);q=subprocess.run([str(dst)],capture_output=True,text=True);(where/(name+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(name,q.returncode,q.stderr);print(json.dumps(dict(profile=name,exit=q.returncode)),flush=True);return dict(profile=name,exit=q.returncode)
    profiles=[run(name,body,opt,lto)for name,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    controls=[('threshold','< 15.0f','< 14.0f'),('opacity','= 155;','= 154;'),('lifetime','13.0f - age','12.0f - age'),('wrap','-= 32768.0f','-= 16384.0f'),('ring-index','&records[owner->head]','&records[owner->head ^ 1]'),('fraction-coefficient','distance * D_800AA474','distance * D_800AA478'),('step-y','difference[1] * reciprocal','difference[0] * reciprocal'),('return','return 1;','return 0;')]
    for name,old,new in controls:assert old in body;run('wrong-'+name,body.replace(old,new,1),expected=42)
    row=dict(cases_per_profile=count*2,executions=count*8,profiles=profiles,separate_SDK32_target_provider_and_one_word_caller=True,direct_and_volatile_function_routes=True,owner156_payload44_actor64_record28_asserted=True,whole_owner_prefix_payload_actor_twelve_record_and_alternate_arenas=True,all_canaries_and_return_and_MXCSR_checked=True,all_four_rounding_modes=True,live_global_and_exposed_difference_mutations=True,cached_payload_and_record_pointers_survive_provider_redirects=True,independent_binary32_reference_wire_cases=True,strict_aliasing_trapping_UBSan_LTO_type_checks=True,helper_body_typed_opaque=True,finite_terminating_native_domain=True,capacities=[1,2,3,4,7,8,10,12],actual_constructor_capacity10_included=True,hardware_FP_or_gameplay_acceptance_claimed=False,effective_controls=len(controls),corpus_sha256=p.sha(where/'cases.bin'),owned_temp_root=str(root),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
