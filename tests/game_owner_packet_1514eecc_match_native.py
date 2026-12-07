"""Exact root C, typed separate caller, overlapping image and original C helpers."""
from tools.experiments.game_owner_packet_1514eecc_match import *
import re
def function_span(source,name):
    rows=list(re.finditer(r'^[A-Za-z_]\w*(?:\s*\*+\s*|\s+)'+re.escape(name)+r'\s*\([^;{}]*\)\s*\{',source,re.M));assert len(rows)==1,(name,len(rows))
    begin=rows[0].start();opening=source.index('{',begin);depth=0
    for token in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|[{}]',source[opening:]):
        if token[0]=='{':depth+=1
        elif token[0]=='}':
            depth-=1
            if not depth:return begin,opening+token.end()
    raise AssertionError(name)
from tools.tests.test_game_projected_packet_draw import native_command
HEADER=r'''#include <ultra64.h>
#include <string.h>
typedef struct Opaque225 struct225;
typedef struct { f32 x,y,z; } GameEffectVector;
TYPES
void func_1514EECC(u8 *) __attribute__((noipa));
void typedCaller1514EECC(u8 *) __attribute__((noipa));
struct225 *func_15160A58(u8*,u8,void*,u8,s16,s32,s32,s32,s32,s32,s32,s8,s32,u8,u8,s32) __attribute__((noipa));
s32 func_1514EC1C(s32,s32,s16) __attribute__((noipa));
u8 *func_15189FF0(u8*,u8*,const void*,u8,u8,u8,u8) __attribute__((noipa));
u8 *real15189FF0(u8*,u8*,const void*,u8,u8,u8,u8) __attribute__((noipa));
u8 *func_151407D0(void*,s32,u8*,u8,u8,u8,u8,s8,u8,s32) __attribute__((noipa));
void *func_1513D524(void*,u8,u8,u8,u8,u8,s32,u8,s32) __attribute__((noipa));
void *func_1513D2F0(void*,s32,u8,u8,u8,u8,u8,s32,s32,s32,u8,s32) __attribute__((noipa));
extern u32 D_800DC9F0,D_800A4AA0;
typedef char SDKLayout[sizeof(void*)==4&&sizeof(s32)==4&&sizeof(f32)==4&&sizeof(GameEffectVector)==12&&sizeof(PacketRuntime1514EECC)==32&&sizeof(PacketDescriptor1514EECC)==88&&sizeof(PacketSource1514)==92&&sizeof(PacketDefinition1514EECC)==180&&sizeof(ExtendedPacket1514EECC)==212&&__builtin_offsetof(PacketDefinition1514EECC,desc)==92?1:-1];
'''
HARNESS=r'''
GameEffectVector D_800A5934,D_800A5940,D_800A594C;
f32 D_800A5E48,D_800A5E4C,D_800A5E50,D_800A5E54;
u32 D_800DC9F0,D_800A4AA0;
static u8 owner[1024];static u32 initialObject;
typedef struct {u8 prefix[0x154];u32 zero154;u8 tail[512-0x158];} NativeOutput;
static NativeOutput resultObject;
static u8 expectedOutput[512],expectedDesc[88],expectedSource[128],expectedRuntime[32];
static u8 *savedD,*savedS,*savedR;
static u32 bad,ordinal,copies,createdOK,success,mutations,seed,cases,identity,counterBefore;
static const u32 patterns[14]={0,0x80000000,1,0x7fffff,0x800000,0x3f800000,0xbf800000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc01234,0x7f801234,0xffffffff};
static u32 get(const void*p,u32 n){const u8*b=p;u32 i,v=0;for(i=0;i<n;i++)v|=(u32)b[i]<<(8*i);return v;}
static void put(void*p,u32 v,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(v>>(8*i));}
static void copyPlain(u8*d,const u8*s,u32 n){u32 i;for(i=0;i<n;i++)d[i]=s[i];}
static u32 equal(const void*a,const void*b,u32 n){const u8*x=a,*y=b;u32 i;for(i=0;i<n;i++)if(x[i]!=y[i])return 0;return 1;}
static u32 csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v)::"memory");return v;}
static void setCSR(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
static void report(u32 a,u32 b,u32 c,u32 d){u32 v[4]={a,b,c,d};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(v),"d"(sizeof(v)):"memory");}
static void expect(const u8*p,u32 off,u32 value,u32 n,u8*mask){u32 i;if(get(p+off,n)!=value)bad|=1;for(i=0;i<n;i++)mask[off+i]=1;}
static void effect(u32 stage){u32 i,j;f32*gs[4]={&D_800A5E48,&D_800A5E4C,&D_800A5E50,&D_800A5E54};GameEffectVector*vs[3]={&D_800A5934,&D_800A5940,&D_800A594C};
 if(!(mutations&(1u<<stage)))return;owner[59]^=(u8)(0x55+stage);
 for(i=0;i<4;i++)put(gs[i],get(gs[i],4)^(0x01234567+stage*0x11111111+i),4);
 for(j=0;j<3;j++)for(i=0;i<3;i++)put((u8*)vs[j]+4*i,get((u8*)vs[j]+4*i,4)^(0x089abcde + stage*0x1111+j*7+i),4);
 if(stage==2)for(i=0;i<88;i++)savedD[i]=(u8)(i*17+seed*13+91);
}
struct225 *func_15160A58(u8*a,u8 b,void*c,u8 d,s16 e,s32 f,s32 g,s32 h,s32 i,s32 j,s32 k,s8 l,s32 m,u8 n,u8 p,s32 q){
 if(ordinal||a!=owner||b!=1||c!=&D_800A5934||d!=2||e!=300||f!=2||g!=255||h||i||j!=255||k||l!=3||m||n||p!=255||q!=1)bad|=2;
 effect(0);ordinal=1;return createdOK?(struct225*)&initialObject:0;
}
s32 func_1514EC1C(s32 object,s32 own,s16 key){
 if(ordinal!=1||(u32)object!=(createdOK?(u32)&initialObject:0)||(u32)own!=(u32)owner||key!=25)bad|=4;
 effect(1);ordinal=2;return (s32)0x81234567;
}
u8 *func_15189FF0(u8*d,u8*s,const void*runtime,u8 kind,u8 mode,u8 first,u8 variant){
 u8 dm[88]={0},sm[92]={0},rm[32]={0};u8*r=(u8*)runtime;u32 i;u8*answer;
 if(ordinal!=2||kind!=2||mode||first||variant||(u32)d-(u32)s!=92||(u32)s-(u32)r!=32){bad|=8;ordinal=4;return 0;}
 expect(d,0,105,1,dm);expect(d,1,3,1,dm);expect(d,2,0x4403,2,dm);expect(d,4,300,2,dm);expect(d,8,0,4,dm);expect(d,12,0,4,dm);
 expect(d,16,0xff0000ff,4,dm);expect(d,20,0x42c80000,4,dm);expect(d,24,0x42c80000,4,dm);
 for(i=0;i<6;i++)expect(d,28+4*i,0,4,dm);for(i=0;i<3;i++)expect(d,52+4*i,0x3f800000,4,dm);
 expect(d,64,0x04ed200a,4,dm);expect(d,68,255,1,dm);expect(d,69,255,1,dm);expect(d,70,0,1,dm);expect(d,71,6,1,dm);expect(d,72,0,4,dm);expect(d,76,255,1,dm);expect(d,80,0,4,dm);expect(d,84,1,2,dm);expect(d,86,255,2,dm);
 expect(s,0,0x42be0000,4,sm);expect(s,4,0x42be0000,4,sm);expect(s,8,0x42820000,4,sm);expect(s,12,0x42820000,4,sm);
 expect(s,16,get(&D_800A5E48,4),4,sm);expect(s,20,get(&D_800A5E48,4),4,sm);expect(s,24,get(&D_800A5E4C,4),4,sm);expect(s,28,get(&D_800A5E50,4),4,sm);expect(s,32,get(&D_800A5E54,4),4,sm);expect(s,72,0x3f800000,4,sm);expect(s,84,0,4,sm);
 for(i=0;i<3;i++){expect(r,4*i,get((u8*)&D_800A5940+4*i,4),4,rm);expect(r,12+4*i,get((u8*)&D_800A594C+4*i,4),4,rm);}
 expect(r,24,(u32)owner,4,rm);expect(r,28,1,1,rm);expect(r,29,owner[59],1,rm);expect(r,30,3,1,rm);
 /* Only the provider fixture initializes previously uninitialized bytes.
    The exact root body is unchanged; its defined fields were checked above. */
 for(i=0;i<88;i++)if(!dm[i])d[i]=(u8)(i*17+seed*11+1);
 for(i=0;i<92;i++)if(!sm[i])s[i]=(u8)(i*23+seed*13+3);
 for(i=0;i<32;i++)if(!rm[i])r[i]=(u8)(i*29+seed*19+5);
 savedD=d;savedS=s;savedR=r;copyPlain(expectedDesc,d,88);copyPlain(expectedSource,s,128);copyPlain(expectedRuntime,r,32);
 answer=real15189FF0(d,s,r,kind,mode,first,variant);
 if(answer!=(success?(u8*)&resultObject:0)||ordinal!=3||copies!=(success?2u:0u))bad|=16;
 ordinal=4;return answer;
}
void *func_1513D2F0(void*descriptor,s32 table,u8 kind,u8 mode,u8 first,u8 setup,u8 variant,s32 resource,s32 extra,s32 size,u8 channel,s32 context){
 u8*d=descriptor;
 if(ordinal!=2||d!=savedD||(u32)table!=(u32)&D_800A4AA0||kind!=2||mode||first||setup!=1||variant||resource||extra||size!=128||channel!=255||context!=1)bad|=32;
 expectedSource[88]=11;put(expectedDesc+64,get(expectedDesc+64,4)|0x40400000,4);expectedDesc[1]=3;
 if(!equal(d,expectedDesc,88)||savedS[88]!=11)bad|=64;
 effect(2);
 if(mutations&4)for(u32 i=0;i<88;i++)expectedDesc[i]=(u8)(i*17+seed*13+91);
 copyPlain(expectedSource+92,expectedDesc,36);ordinal=3;
 if(success){copyPlain((u8*)&resultObject+24,d,88);copyPlain(expectedOutput+24,expectedDesc,88);return &resultObject;}return 0;
}
void *memcpy(void*dst,const void*src,size_t n){
 if(n==128){if(copies||dst!=(u8*)&resultObject+272||src!=savedS||!equal(src,expectedSource,128))bad|=128;copyPlain(expectedOutput+272,expectedSource,128);put(expectedOutput+340,0,4);expectedOutput[361]=255;}
 else if(n==32){if(copies!=1||dst!=(u8*)&resultObject+368||src!=savedR||!equal(src,expectedRuntime,32))bad|=256;copyPlain(expectedOutput+368,expectedRuntime,32);}
 else{bad|=512;return dst;}
 copies++;copyPlain(dst,src,n);return dst;
}
static s32 run(void){u32 cr,ok,mut,pat,i,j,before;GameEffectVector*vs[3]={&D_800A5934,&D_800A5940,&D_800A594C};f32*gs[4]={&D_800A5E48,&D_800A5E4C,&D_800A5E50,&D_800A5E54};
 for(identity=0;identity<256;identity++)for(cr=0;cr<2;cr++)for(ok=0;ok<2;ok++)for(mut=0;mut<8;mut++)for(pat=0;pat<4;pat++){
  createdOK=cr;success=ok;mutations=mut;seed=(identity+3*pat)%14;bad=ordinal=copies=0;
  for(i=0;i<1024;i++)owner[i]=(u8)(i*13+identity);owner[59]=(u8)identity;
  for(i=0;i<512;i++)((u8*)&resultObject)[i]=expectedOutput[i]=(u8)(i*29+seed*11+90);
  for(j=0;j<3;j++)for(i=0;i<3;i++)put((u8*)vs[j]+4*i,patterns[(seed+j*3+i)%14],4);
  for(i=0;i<4;i++)put(gs[i],patterns[(seed+i*3)%14],4);
  counterBefore=cases*0x10203u;D_800DC9F0=counterBefore;before=0x1f80u|((cases&3)<<13)|(cases&32?1u:0u);setCSR(before);
  typedCaller1514EECC(owner);
  if(bad||ordinal!=4||!equal(&resultObject,expectedOutput,512)||D_800DC9F0!=counterBefore+success||csr()!=before){report(cases,bad,ordinal,csr()^before);return 42;}cases++;
 }
 report(cases,0,0,0);return 0;
}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){s32 v=run();__asm__ volatile("int $0x80"::"a"(1),"b"(v):"memory");__builtin_unreachable();}
'''
def main():
    p=O/'native-v31.json';assert not p.exists();source=(O/'selected-source-v24.c').read_text();a,b=function_span(source,FN);body=source[a:b]
    common=source[source.index('typedef struct { f32 v[6];'):source.index('extern f32 D_800A5E08')];new=source[source.index('/* Extended descriptor fields'):a];header=HEADER.replace('TYPES',common+new)
    shared=O/'native-shared-v31.h';shared.write_text(header);fixture=O/'native-fixture-v31.c';fixture.write_text('#include "native-shared-v31.h"\n'+HARNESS)
    helpers=[]
    for file,name in(('conker/src/game/generated_1B74A0.c','func_15189FF0'),('conker/src/game_16DC80.c','func_151407D0'),('conker/src/game_169510.c','func_1513D524')):
        text=(B/file).read_text();lo,hi=function_span(text,name);value=text[lo:hi]
        if name=='func_15189FF0':value=value.replace(name,'real15189FF0',1)
        helpers.append(value)
    provider=O/'native-helpers-v31.c';provider.write_text('#include "native-shared-v31.h"\n'+'\n'.join(helpers)+'\n')
    caller=O/'native-caller-v31.c';caller.write_text('#include "native-shared-v31.h"\nvoid typedCaller1514EECC(u8 *owner) { func_1514EECC(owner); }\n')
    flags=native_command('-O0')+['-fno-builtin']+['-fstrict-aliasing','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-flto','-Werror=lto-type-mismatch','-frounding-math','-ftrapping-math','-fno-fast-math']
    def run(label,text,opt,wanted):
        path=O/(label+'.c');assert not path.exists();path.write_text('#include "native-shared-v31.h"\n'+text+'\n');exe=path.with_suffix('');q=subprocess.run([*flags,opt,str(path),str(fixture),str(provider),str(caller),'-o',str(exe)],cwd=R,capture_output=True,text=True);(O/(label+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr[-4000:])
        q=subprocess.run([str(exe)],capture_output=True,timeout=60);(O/(label+'-run.bin')).write_bytes(q.stdout);values=list(struct.unpack('<4I',q.stdout))if len(q.stdout)==16 else q.stdout.hex();row=dict(label=label,optimization=opt,exit=q.returncode,diagnostic=values)
        assert q.returncode==wanted and len(q.stdout)==16,row
        if not wanted:assert values==[32768,0,0,0],row
        print(json.dumps(row),flush=True);return row
    profiles=[run('native-v31-'+opt[1:],body,opt,0)for opt in('-O0','-O2','-O3')]
    controls={
        'type':('packet.definition.desc.type = 105','packet.definition.desc.type = 104'),
        'flags':('0x04ED200A','0x04ED200B'),
        'dimensions':('packet.definition.source.size[1] = 95.0f','packet.definition.source.size[1] = 94.0f'),
        'coefficient':('packet.definition.source.half18 = D_800A5E4C','packet.definition.source.half18 = D_800A5E50'),
        'second-preset':('packet.runtime.second = D_800A594C','packet.runtime.second = D_800A5940'),
        'runtime-kind':('packet.runtime.kind = 1','packet.runtime.kind = 2'),
        'definition-origin':('(u8 *)&packet.definition,','(u8 *)&packet.definition.desc,'),
        'skip-null-attach':('func_1514EC1C((s32)created, (s32)owner, 0x19);','if (created) func_1514EC1C((s32)created, (s32)owner, 0x19);'),
    }
    negatives=[]
    for label,(old,new)in controls.items():assert body.count(old)==1,label;negatives.append(run('native-v31-negative-'+label,body.replace(old,new,1),'-O2',42))
    result=dict(passed=True,cases_per_profile=32768,native_executions=98304,exact_root_source_body=True,actual_SDK32_headers_and_static_layouts=True,separate_typed_caller_TU=True,
                original_C_final_provider_factory_and_forwarder_bodies_replayed_with_observation_wrapper=True,source128_and_runtime32_copies_observed_in_order=True,
                initialized_fields_independently_checked_before_fixture_fills_only_unknown_bytes=True,full512_byte_output_counter_and_CSR_checked=True,
                strict_aliasing_trapping_UBSan_LTO_types=True,all_identity_bytes_and14_float_bit_patterns=True,effective_controls=negatives,profiles=profiles,
                initial_constructor_attach_and_base_engine_typed_opaque=True,guest_home_alias_extensions_not_claimed_native=True,source_installed=False,matching_credit=0)
    p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('profiles','effective_controls')}),flush=True)
if __name__=='__main__':main()
