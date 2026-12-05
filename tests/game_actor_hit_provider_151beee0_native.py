"""SDK32 mixed-argument ABI and descriptor bytes with effective C controls."""
from pathlib import Path
import json,shutil,struct,subprocess,tempfile
from tools.experiments import game_actor_hit_provider_151beee0_match as p
from tools.tests import game_actor_hit_provider_151beee0_execution as e
PREFIX='#include <ultra64.h>\n#include "structs.h"\n'+p.DECLS+'\nvoid *func_151BEEE0(f32,struct17*,s32,u8,u8,u8,s32,u8,s32);\n'
REGIONS=((e.OUTPUT-16,448),(e.POSITION-16,48),(e.MARK,4),(e.KINDS,4),(e.SHAPE,4),(e.SCENE,4))
def flatten(m):return bytes(m[a+i]for a,n in REGIONS for i in range(n))

def harness():
    return PREFIX+r'''
#include "native_runtime.h"
extern void*call_target(f32,struct17*,s32,u8,u8,u8,s32,u8,s32);
u32 N231_indirect;
ActorHitKinds151BEEE0 D_8008FBC0;f32 D_800AA8E4;s32 D_800BE9F0;
static union {u32 align;u8 bytes[448];} output;
static struct {u8 before[16];struct17 value;u8 after[20];} position;
static u32 row[13],ordinal,factoryCalls,marker;static u8 expectedPacket[124],initial[512],expected[512],actual[512];
static const u32 floats[]={FLOATS};
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(ActorHitDescriptor151BEEE0)==124&&sizeof(ActorHitKinds151BEEE0)==3,"SDK32 descriptor");
_Static_assert(__builtin_offsetof(ActorHitDescriptor151BEEE0,flags)==0x50&&__builtin_offsetof(ActorHitDescriptor151BEEE0,retained78)==0x78&&__builtin_offsetof(ActorHitDescriptor151BEEE0,position)==0x28,"field layout");
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void big(u8*p,u32 v,unsigned n){unsigned j;for(j=0;j<n;j++)p[n-1-j]=v>>(8*j);}
static u32 get(const void*p,unsigned n){u32 v=0;if(n==2){u16 h;memcpy(&h,p,2);v=h;}else memcpy(&v,p,4);return v;}
static void set(void*p,u32 v){memcpy(p,&v,4);}
static int padding(unsigned i){return(i>=0x59&&i<0x5c)||i==0x69||i==0x6b||i==0x71||i>=0x76;}
static void decode(void){unsigned j;memcpy(output.bytes,initial,448);memcpy(&position,initial+448,48);for(j=0;j<3;j++)set((u8*)&position.value+4*j,be(initial+464+4*j));marker=be(initial+496);memcpy(&D_8008FBC0,initial+500,3);set(&D_800AA8E4,be(initial+504));D_800BE9F0=(s32)be(initial+508);}
static void encode(void){unsigned j;memcpy(actual,output.bytes,448);memcpy(actual+448,&position,48);for(j=0;j<3;j++)big(actual+464+4*j,get((u8*)&position.value+4*j,4),4);big(actual+496,marker,4);memcpy(actual+500,&D_8008FBC0,3);actual[503]=initial[503];big(actual+504,get(&D_800AA8E4,4),4);big(actual+508,(u32)D_800BE9F0,4);}
void*func_15132A4C(void*raw,s32 resource,s32 priority,s32 extra,u8 slot,s32 context){
 unsigned j;u8 packet[124];ActorHitDescriptor151BEEE0*d=raw;factoryCalls++;
 if(resource!=(s32)row[1]||priority!=(row[2]&255)||extra||slot!=(row[6]&255)||context!=(s32)row[7])exit(42);
 memcpy(packet,d,124);
 for(j=0;j<=0x54;j+=4)big(packet+j,get((u8*)d+j,4),4);
 big(packet+0x54,get(&d->lifetime,2),2);big(packet+0x56,get(&d->type,2),2);big(packet+0x5c,get(&d->value,4),4);big(packet+0x6c,get(&d->field6C,4),4);big(packet+0x72,get(&d->field72,2),2);big(packet+0x74,get(&d->field74,2),2);
 for(j=0;j<124;j++)if(!padding(j)&&packet[j]!=expectedPacket[j]){fprintf(stderr,"packet byte %u got %x want %x\n",j,packet[j],expectedPacket[j]);exit(42);}
 marker=0x13579bdf;
 if(row[9])memcpy(output.bytes+32,packet,124);
 if(row[10]&1){for(j=0;j<3;j++)set((u8*)&position.value+4*j,floats[(row[11]+j+4)%12]);D_8008FBC0.entries[0]^=0x91;set(&D_800AA8E4,0x7fcabcdefu);D_800BE9F0=9;}
 return row[9]?output.bytes+16:0;
}
s32 func_15133760(u8*matrix,u8*actor){unsigned j;u8*base=output.bytes+16;if(actor!=base||ordinal>=2||matrix!=base+0x90+64*ordinal)exit(42);for(j=0;j<64;j++)matrix[j]=(j*13+ordinal*37+row[11])&255;
 if(row[10]&2){static const unsigned off[]={0x18,0x1c,0x20,0x24,0x28,0x38,0x3c,0x40};for(j=0;j<8;j++)big(base+off[j],floats[(j+ordinal+row[11])%12],4);}
 ordinal++;return ordinal==1?0:(s32)0xdeadbeef;
}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 count,index,j,wantCalls;void*answer;f32 value;if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&count,4,1,f)!=1)return 41;
 for(index=0;index<count;index++){if(fread(row,4,13,f)!=13||fread(initial,1,512,f)!=512||fread(expected,1,512,f)!=512||fread(expectedPacket,1,124,f)!=124)return 41;decode();ordinal=factoryCalls=0;N231_indirect=row[12];set(&value,row[0]);
 answer=call_target(value,(row[3]&255)<3?&position.value:0,(s32)row[1],row[2],row[3],row[4],(s32)row[5],row[6],(s32)row[7]);
 wantCalls=(row[3]&255)<3;if(factoryCalls!=wantCalls||ordinal!=(wantCalls&&row[9]?2:0)||answer!=(wantCalls&&row[9]?output.bytes+16:0)){fprintf(stderr,"case %u result/calls\n",index);return 42;}
 encode();if(wantCalls&&row[9])for(j=0;j<124;j++)if(padding(j))actual[32+j]=expected[32+j];
 if(memcmp(actual,expected,512)){for(j=0;j<512;j++)if(actual[j]!=expected[j])break;fprintf(stderr,"case %u public byte %u got %x want %x\n",index,j,actual[j],expected[j]);return 42;}
 }if(fgetc(f)!=EOF)return 41;fclose(f);return 0;}
'''.replace('{FLOATS}','{'+','.join(hex(v)for v in e.FLOATS)+'}')

def main():
    e.prepare();native=p.O/'native-sdk32';assert not native.exists();native.mkdir()
    for suffix in('runtime.c','runtime.h'):(native/('native_'+suffix)).write_bytes((p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)).read_bytes())
    (native/'harness.c').write_text(harness());corpus=[c for c in e.cases()if not c.connected and not c.effects&4]
    vectors=native/'vectors.bin'
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',2*len(corpus)))
        for indirect in(0,1):
            for c in corpus:
                initial=e.fixture(c);want=e.reference(initial,c);f.write(struct.pack('<13I',c.value,c.resource,c.priority,c.mode,c.flag,c.field60,c.slot,c.context,e.U(c.scene),c.outcome,c.effects,c.seed,indirect));f.write(flatten(initial));f.write(flatten({**initial,**want['public']}));f.write(want['packets'][0]if want['packets']else bytes(124))
    text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);body=text[a:b];caller=native/'caller.c'
    caller.write_text(PREFIX+'extern u32 N231_indirect;\nvoid*call_target(f32 a,struct17*b,s32 c,u8 d,u8 e,u8 f,s32 g,u8 h,s32 i){void*(*volatile callback)(f32,struct17*,s32,u8,u8,u8,s32,u8,s32)=func_151BEEE0;if(N231_indirect)return callback(a,b,c,d,e,f,g,h,i);return func_151BEEE0(a,b,c,d,e,f,g,h,i);}\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    root=Path(tempfile.mkdtemp(prefix='cbfd-n231-native-'));shutil.copyfile(vectors,root/'vectors.bin')
    def run(label,content,opt='-O2',lto=False,expected=0):
        src=native/(label+'-target.c');src.write_text(PREFIX+content+'\n');exe=native/(label+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(src),str(caller),str(native/'harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(native/(label+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr[-2200:])
        dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(root/'vectors.bin')],capture_output=True,text=True);(native/(label+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(label,q.returncode,q.stderr)
        row=dict(label=label,exit=q.returncode,executions=0 if expected else 2*len(corpus));print(json.dumps(row),flush=True);return row
    profiles=[run(label,body,opt,lto)for label,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    controls=[('mode','mode >= 3','mode >= 2'),('position','descriptor.position = *position','descriptor.position.unk0 = position->unk4; descriptor.position.unk4 = position->unk0; descriptor.position.unk8 = position->unk8'),('flags','flag ? 0x4000','flag ? 0x2000'),('kind','kinds.entries[mode]','kinds.entries[0]'),('scene','D_800BE9F0 == 7','D_800BE9F0 == 6'),('matrix-stride','matrix += 0x40','matrix += 0x20'),('matrix-count','offset != 0x80','offset != 0x40'),('result','return created;','return NULL;')]
    for label,old,new in controls:assert old in body;run(label,body.replace(old,new),expected=42)
    bad=native/'wrong-result.c';bad.write_text(PREFIX+'s32 func_151BEEE0(f32 a,struct17*b,s32 c,u8 d,u8 e,u8 f,s32 g,u8 h,s32 i){return 0;}\n');q=subprocess.run(flags+['-fsyntax-only',str(bad)],cwd=p.R,capture_output=True,text=True);(native/'wrong-result.log').write_text(q.stdout+q.stderr);assert q.returncode and 'conflicting types'in q.stderr
    report=dict(cases_per_profile=2*len(corpus),executions=8*len(corpus),profiles=profiles,public_bytes_compared=512,only_copied_indeterminate_descriptor_padding_masked=12,descriptor_bytes=124,nine_mixed_float_pointer_word_byte_arguments_direct_and_volatile_separate_TU=True,SDK32_layout_assertions=True,strict_aliasing_trapping_UBSan=True,LTO_profile=True,effective_semantic_controls=len(controls),wrong_result_type_rejected=True,quiet_NaN_infinity_subnormal_signed_zero_bit_carriers=True,FP_exception_timing_signaling_NaN_and_hardware_not_claimed=True,providers_are_typed_contract_stubs=True,owned_temp_root=str(root),vectors_sha256=p.sha(vectors),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='profiles'}),flush=True)

if __name__=='__main__':main()
