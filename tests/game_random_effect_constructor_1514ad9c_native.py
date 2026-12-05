"""SDK32 descriptor/source qualification with live callbacks and effective controls."""
from pathlib import Path
import json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_random_effect_constructor_1514ad9c_match as p
from tools.tests import game_random_effect_constructor_1514ad9c_execution as e
PREFIX='#include <ultra64.h>\n#include "structs.h"\n'+p.DECLS+'f32 func_150ADA68(void);\ns32 func_150ADA20(void);\nvoid *func_15149550(void*,s32,s32,s32,s32,s32);\nvoid *func_1514AD9C(struct17*,u8,s32);\n'
REGIONS=((e.POSITION-32,128),(e.OUTPUT-32,128),(e.MARK,16),*[(a,4)for a in e.COEFS],(e.SEED,8),(e.SCALE,4));SIZE=sum(n for _,n in REGIONS);assert SIZE==344
def flatten(m):return bytes(m[a+i]for a,n in REGIONS for i in range(n))
def harness():
    names=','.join('&D_'+f'{a:08X}'for a in e.COEFS)
    return PREFIX+'\nf32 '+','.join('D_'+f'{a:08X}'for a in e.COEFS)+';\nstatic f32*const coefficients[]={'+names+'};\n'+r'''
#include "native_runtime.h"
extern void *call_target(struct17*,u8,s32);
u32 N235_route;
static struct{u8 before[32];struct17 value;u8 after[84];} pos;
static u8 output[128],initial[344],expected[344],actual[344],wantedPacket[69],captured[72];static u32 marker[4],seedWords[2],scaleWord,row[8],draws[8],ordinal,floatCount,intCount;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(pos)==128&&sizeof(struct17)==12&&sizeof(RandomEffectParams1514AD9C)==72,"SDK32 record and input extents");
_Static_assert(__builtin_offsetof(RandomEffectParams1514AD9C,resource0)==0x20&&__builtin_offsetof(RandomEffectParams1514AD9C,category)==0x34&&__builtin_offsetof(RandomEffectParams1514AD9C,rate)==0x38,"descriptor offsets");
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void big(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static u32 get(const void*p){u32 v;memcpy(&v,p,4);return v;}
static void set(void*p,u32 v){memcpy(p,&v,4);}
static void decode(void){unsigned j;memcpy(&pos,initial,128);set(&pos.value.unk0,be(initial+32));set(&pos.value.unk4,be(initial+36));set(&pos.value.unk8,be(initial+40));memcpy(output,initial+128,128);for(j=0;j<4;j++)marker[j]=be(initial+256+4*j);for(j=0;j<15;j++)set(coefficients[j],be(initial+272+4*j));for(j=0;j<2;j++)seedWords[j]=be(initial+332+4*j);scaleWord=be(initial+340);}
static void encode(void){unsigned j;memcpy(actual,&pos,128);big(actual+32,get(&pos.value.unk0));big(actual+36,get(&pos.value.unk4));big(actual+40,get(&pos.value.unk8));memcpy(actual+128,output,128);for(j=0;j<4;j++)big(actual+256+4*j,marker[j]);for(j=0;j<15;j++)big(actual+272+4*j,get(coefficients[j]));for(j=0;j<2;j++)big(actual+332+4*j,seedWords[j]);big(actual+340,scaleWord);}
static void effect(unsigned kind){static const unsigned order[]={0,0,1,0,1,2};unsigned j;ordinal++;if(ordinal>6||order[ordinal-1]!=kind){fprintf(stderr,"call order %u/%u\n",ordinal,kind);exit(42);}marker[0]=ordinal;marker[1]=kind==2?0x15149550:kind?0x150ada20:0x150ada68;if(row[0]&1){pos.value.unk0=-1.5f+ordinal*.125f;pos.value.unk4=-.75f+ordinal*.125f;pos.value.unk8=ordinal*.125f;}if(row[0]&2)for(j=0;j<15;j++)*coefficients[j]=((s32)(j%5)-2)*.25f+ordinal*.125f;}
f32 func_150ADA68(void){f32 value;effect(0);set(&value,draws[floatCount++%8]);return value;}
s32 func_150ADA20(void){effect(1);return(s32)row[6+intCount++];}
void *func_15149550(void*data,s32 kind,s32 flag,s32 variant,s32 opacity,s32 group){static const unsigned words[]={0,4,8,12,16,20,24,28,48,56,60,64,68},halves[]={32,34,36,42};unsigned j,at;const u8*s=data;if(kind!=10||flag||variant||(u32)opacity!=(row[1]&255)||(u32)group!=row[2]){fprintf(stderr,"provider arguments\n");exit(42);}memcpy(captured,s,72);for(j=0;j<13;j++){at=words[j];big(captured+at,get(s+at));}for(j=0;j<4;j++){u16 value;at=halves[j];memcpy(&value,s+at,2);captured[at]=value>>8;captured[at+1]=value;}effect(2);return row[4]?output+32:0;}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 count,k,j,at,defined;if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&count,4,1,f)!=1)return 41;for(k=0;k<count;k++){if(fread(row,4,8,f)!=8||fread(draws,4,8,f)!=8||fread(initial,1,344,f)!=344||fread(expected,1,344,f)!=344||fread(wantedPacket,1,69,f)!=69)return 41;decode();ordinal=floatCount=intCount=0;N235_route=row[3];if(call_target(&pos.value,(u8)row[1],(s32)row[2])!=(row[4]?(void*)(output+32):0)||ordinal!=6||floatCount!=3||intCount!=2){fprintf(stderr,"result/counts %u\n",k);return 42;}encode();if(memcmp(actual,expected,344)){for(j=0;j<344;j++)if(actual[j]!=expected[j])break;fprintf(stderr,"public case %u at %u got %x want %x\n",k,j,actual[j],expected[j]);return 42;}defined=0;for(at=0;at<72;at++){if(at>=53&&at<56)continue;if(captured[at]!=wantedPacket[defined++]){fprintf(stderr,"descriptor case %u at %u got %x want %x\n",k,at,captured[at],wantedPacket[defined-1]);return 42;}}}if(fgetc(f)!=EOF)return 41;fclose(f);return 0;}
'''
def main():
    e.prepare();version='public';native=p.O/('native-sdk32-'+version);assert not native.exists();native.mkdir()
    for suffix in('runtime.c','runtime.h'):(native/('native_'+suffix)).write_bytes((p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)).read_bytes())
    (native/'harness.c').write_text(harness());cases=[(route,c)for route in range(2)for c in e.cases()if c.rm==0 and not c.effects&12];vectors=native/'vectors.bin'
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',len(cases)))
        for route,c in cases:
            initial=e.fixture(c);want=e.reference(initial,c);f.write(struct.pack('<8I',c.effects,e.U(c.opacity),e.U(c.group),route,c.outcome,c.seed,*c.integers));f.write(struct.pack('<8I',*c.floats));f.write(flatten(initial));f.write(flatten({**initial,**want['public']}));f.write(bytes(want['packet']))
    text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);body=text[a:b]
    caller=native/'caller.c';caller.write_text(PREFIX+'extern u32 N235_route;\nvoid*call_target(struct17*p,u8 a,s32 g){void*(*volatile fn)(struct17*,u8,s32)=func_1514AD9C;return N235_route?fn(p,a,g):func_1514AD9C(p,a,g);}\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    root=Path(tempfile.mkdtemp(prefix='cbfd-n235-native-'));shutil.copyfile(vectors,root/'vectors.bin')
    def run(label,content,opt='-O2',lto=False,expected=0):
        src=native/(label+'-target.c');src.write_text(PREFIX+content+'\n');exe=native/(label+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(src),str(caller),str(native/'harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(native/(label+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr[-2200:]);dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(root/'vectors.bin')],capture_output=True,text=True);(native/(label+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(label,q.returncode,q.stderr)
        row=dict(label=label,exit=q.returncode,executions=0 if expected else len(cases));print(json.dumps(row),flush=True);return row
    profiles=[run(label,body,opt,lto)for label,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    controls=[('wrong-first-scale','sample * D_800A57D4','sample * D_800A57D8'),('wrong-second-scale','sample * D_800A57E8','sample * D_800A57D4'),('wrong-lifetime-modulus','% 17U','% 16U'),('wrong-lifetime-bias','% 17U + 16','% 17U + 15'),('wrong-shade-modulus','% 156U','% 155U'),('wrong-rate-offset','+ 50.0f','+ 51.0f'),('wrong-resource','0x6231','0x6230'),('wrong-opacity','opacity, group','opacity ^ 1, group'),('wrong-group','opacity, group','opacity, 0'),('wrong-result','return func_15149550','func_15149550')]
    for label,old,new in controls:
        assert old in body;bad=body.replace(old,new)
        if label=='wrong-result':bad=bad.replace('    func_15149550(&params, 10, 0, 0, opacity, group);','    func_15149550(&params, 10, 0, 0, opacity, group);\n    return NULL;')
        run(label,bad,expected=42)
    early='    params.position = *position;';assert body.count(early)==1;late=body.replace(early,'').replace('    sample = func_150ADA68();','    sample = func_150ADA68();\n'+early,1);run('wrong-position-snapshot',late,expected=42)
    initial='    params.coefficient0 = D_800A57CC;';assert body.count(initial)==1;late=body.replace(initial,'').replace('    sample = func_150ADA68();','    sample = func_150ADA68();\n'+initial,1);run('wrong-coefficient-snapshot',late,expected=42)
    wrong=native/'wrong-result-declaration.c';wrong.write_text(PREFIX+'s32 func_1514AD9C(struct17*p,u8 a,s32 g){return 0;}\n');q=subprocess.run(flags+['-fsyntax-only',str(wrong)],cwd=p.R,capture_output=True,text=True);(native/'wrong-result-declaration.log').write_text(q.stdout+q.stderr);assert q.returncode and'conflicting types'in q.stderr
    row=dict(cases_per_profile=len(cases),executions=4*len(cases),profiles=profiles,SDK32_descriptor_bytes=72,initialized_descriptor_bytes_compared=69,unspecified_padding_bytes=3,public_bytes_compared=344,direct_and_volatile_three_word_interface=True,provider_in_separate_TU=True,valid_owned_provider_pointer_results=True,strict_aliasing_trapping_UBSan=True,LTO_profile=True,live_position_and_coefficient_mutations=True,effective_semantic_controls=12,wrong_result_declaration_rejected=True,random_services_are_typed_opaque_contracts_here=True,hardware_FP_traps_or_timing_not_claimed=True,owned_temp_root=str(root),vectors_sha256=p.sha(vectors),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
