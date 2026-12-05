"""SDK32 two-packet layout, live position/constants, and typed void callbacks."""
from pathlib import Path
import json,shutil,struct,subprocess,tempfile
from tools.experiments import game_position_effect_provider_151bf0c8_match as p
from tools.tests import game_position_effect_provider_151bf0c8_execution as e
PREFIX='#include <ultra64.h>\n#include "structs.h"\n'+p.DECLS+'\nvoid func_151BF0C8(struct17 *);\n'
REGIONS=((e.POSITION-16,48),(e.OTHER-16,48),(e.MARK,8),(e.CONSTANT,40))
def flatten(m):return bytes(m[a+i]for a,n in REGIONS for i in range(n))
def harness():
    return PREFIX+r'''
#include "native_runtime.h"
extern void call_target(struct17*);
u32 N232_indirect;
f32 D_800AA8E8,D_800AA8EC,D_800AA8F0,D_800AA8F4,D_800AA8F8,D_800AA8FC,D_800AA900,D_800AA904,D_800AA908,D_800AA90C;
static f32*const constants[]={&D_800AA8E8,&D_800AA8EC,&D_800AA8F0,&D_800AA8F4,&D_800AA8F8,&D_800AA8FC,&D_800AA900,&D_800AA904,&D_800AA908,&D_800AA90C};
static const u32 floats[]={FLOATS};
static struct {u8 before[16];struct17 value;u8 after[20];} positions[2];
static u32 marker[2],row[4],ordinal;static u8 initial[144],expected[144],actual[144],wanted[176];static u8*escaped;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(struct17)==12&&sizeof(PositionPointEffect151BF0C8)==68&&sizeof(PositionEmission151BF0C8)==108,"SDK32 descriptor extents");
_Static_assert(__builtin_offsetof(PositionPointEffect151BF0C8,position)==8&&__builtin_offsetof(PositionPointEffect151BF0C8,mode)==0x3c&&__builtin_offsetof(PositionEmission151BF0C8,position)==0x38&&__builtin_offsetof(PositionEmission151BF0C8,payloadValue)==0x68,"descriptor fields");
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void big(u8*p,u32 v,unsigned n){unsigned j;for(j=0;j<n;j++)p[n-1-j]=v>>(8*j);}
static u32 get(const void*p,unsigned n){u32 v=0;if(n==2){u16 h;memcpy(&h,p,2);v=h;}else memcpy(&v,p,4);return v;}
static void set(void*p,u32 v){memcpy(p,&v,4);}
static int padding(unsigned which,unsigned i){return which?(i==5||(i>=0x65&&i<=0x67)):(i==0x3d||i==0x42||i==0x43);}
static void decode(void){unsigned i,j;for(i=0;i<2;i++){memcpy(&positions[i],initial+48*i,48);for(j=0;j<3;j++)set((u8*)&positions[i].value+4*j,be(initial+48*i+16+4*j));}for(i=0;i<2;i++)marker[i]=be(initial+96+4*i);for(j=0;j<10;j++)set(constants[j],be(initial+104+4*j));}
static void encode(void){unsigned i,j;for(i=0;i<2;i++){memcpy(actual+48*i,&positions[i],48);for(j=0;j<3;j++)big(actual+48*i+16+4*j,get((u8*)&positions[i].value+4*j,4),4);}for(i=0;i<2;i++)big(actual+96+4*i,marker[i],4);for(j=0;j<10;j++)big(actual+104+4*j,get(constants[j],4),4);}
static void effects(unsigned n){unsigned i,j;marker[n]=n?0x2468ace0:0x13579bdf;if(row[0]&1){for(i=0;i<2;i++)for(j=0;j<3;j++)set((u8*)&positions[i].value+4*j,floats[(row[1]+j+n+4)%12]);for(j=0;j<10;j++)set(constants[j],floats[(row[1]+j+n+3)%12]);}if(row[0]&4)for(j=0;j<68;j++)escaped[j]^=(0x55+n)&255;}
static void observe(const void*raw,u32 first,u32 second,s32 context,unsigned which){unsigned i,j,n=which?108:68;u8 bytes[108];const u8*d=raw;
 static const unsigned firstWords[]={0,4,8,12,16,20,24,36,40,44,48,52,56};
 static const unsigned firstHalves[]={28,30,32,34,62,64};
 static const unsigned secondWords[]={8,12,20,24,44,48,52,56,60,64,76,80,84,88,92,104};
 static const unsigned secondHalves[]={0,2,6,16,18,38,40,42,68,70,72,74};
 const unsigned*w=which?secondWords:firstWords,*h=which?secondHalves:firstHalves;unsigned nw=which?16:13,nh=which?12:6;
 if(ordinal!=which||first!=(which?255:1)||second!=255||context!=1)exit(42);memcpy(bytes,d,n);for(j=0;j<nw;j++)big(bytes+w[j],get(d+w[j],4),4);for(j=0;j<nh;j++)big(bytes+h[j],get(d+h[j],2),2);
 for(i=0;i<n;i++)if(!padding(which,i)&&bytes[i]!=wanted[(which?68:0)+i]){fprintf(stderr,"packet %u byte %u got %x want %x\n",which,i,bytes[i],wanted[(which?68:0)+i]);exit(42);}
 if(!which)escaped=(u8*)raw;effects(which);ordinal++;
}
void func_15150F90(PositionPointEffect151BF0C8*d,u8 a,u8 b,s32 c){observe(d,a,b,c,0);}
void func_15153634(PositionEmission151BF0C8*d,u8 a,u8 b,s32 c){observe(d,a,b,c,1);}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 count,k,j;if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&count,4,1,f)!=1)return 41;
 for(k=0;k<count;k++){if(fread(row,4,4,f)!=4||fread(initial,1,144,f)!=144||fread(expected,1,144,f)!=144||fread(wanted,1,176,f)!=176)return 41;decode();ordinal=0;escaped=0;N232_indirect=row[3];call_target(&positions[row[2]].value);if(ordinal!=2)return 42;encode();if(memcmp(actual,expected,144)){for(j=0;j<144;j++)if(actual[j]!=expected[j])break;fprintf(stderr,"case %u public byte %u got %x want %x\n",k,j,actual[j],expected[j]);return 42;}
 }if(fgetc(f)!=EOF)return 41;fclose(f);return 0;}
'''.replace('{FLOATS}','{'+','.join(hex(v)for v in e.FLOATS)+'}')
def main():
    e.prepare();native=p.O/'native-sdk32';assert not native.exists();native.mkdir()
    for suffix in('runtime.c','runtime.h'):(native/('native_'+suffix)).write_bytes((p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)).read_bytes())
    (native/'harness.c').write_text(harness());corpus=[c for c in e.cases()if c.position in(e.POSITION,e.OTHER)and not c.effects&10];vectors=native/'vectors.bin'
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',2*len(corpus)))
        for indirect in(0,1):
            for c in corpus:
                initial=e.fixture(c);want=e.reference(initial,c);f.write(struct.pack('<4I',c.effects,c.seed,int(c.position==e.OTHER),indirect));f.write(flatten(initial));f.write(flatten({**initial,**want['public']}));f.write(b''.join(want['packets']))
    source=(p.O/'selected-source.c').read_text();a,b=p.function_span(source,p.FN);body=source[a:b];caller=native/'caller.c';caller.write_text(PREFIX+'extern u32 N232_indirect;\nvoid call_target(struct17*p){void(*volatile callback)(struct17*)=func_151BF0C8;if(N232_indirect)callback(p);else func_151BF0C8(p);}\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    root=Path(tempfile.mkdtemp(prefix='cbfd-n232-native-'));shutil.copyfile(vectors,root/'vectors.bin')
    def run(label,content,opt='-O2',lto=False,expected=0):
        src=native/(label+'-target.c');src.write_text(PREFIX+content+'\n');exe=native/(label+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(src),str(caller),str(native/'harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(native/(label+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr[-2200:])
        dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(root/'vectors.bin')],capture_output=True,text=True);(native/(label+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(label,q.returncode,q.stderr)
        row=dict(label=label,exit=q.returncode,executions=0 if expected else 2*len(corpus));print(json.dumps(row),flush=True);return row
    profiles=[run(label,body,opt,lto)for label,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    controls=[('point-count','point.countBase = 24','point.countBase = 23'),('first-constant','point.field14 = D_800AA8E8','point.field14 = D_800AA8EC'),('first-byte','&point, 1, 255, 1','&point, 0, 255, 1'),('emission-kind','emission.kind = 108','emission.kind = 109'),('flags','emission.flags = 0x840E07','emission.flags = 0x840E06'),('signed-field','emission.field46 = -51','emission.field46 = -50'),('stale-position','emission.position = *position','emission.position = initialPosition'),('stale-constant','emission.field2C = D_800AA900','emission.field2C = initialConstant')]
    for label,old,new in controls:
        assert old in body;content=body.replace(old,new)
        if label=='stale-position':content=content.replace('    PositionPointEffect151BF0C8 point;','    struct17 initialPosition = *position;\n    PositionPointEffect151BF0C8 point;')
        if label=='stale-constant':content=content.replace('    PositionPointEffect151BF0C8 point;','    f32 initialConstant = D_800AA900;\n    PositionPointEffect151BF0C8 point;')
        run(label,content,expected=42)
    bad=native/'wrong-result.c';bad.write_text(PREFIX+'s32 func_151BF0C8(struct17*p){return 0;}\n');q=subprocess.run(flags+['-fsyntax-only',str(bad)],cwd=p.R,capture_output=True,text=True);(native/'wrong-result.log').write_text(q.stdout+q.stderr);assert q.returncode and 'conflicting types'in q.stderr
    row=dict(cases_per_profile=2*len(corpus),executions=8*len(corpus),profiles=profiles,public_bytes_compared=144,packet_bytes_compared=176,only_indeterminate_packet_padding_masked=[3,4],SDK32_sizes=[68,108],direct_and_volatile_void_callback_separate_TU=True,strict_aliasing_trapping_UBSan=True,LTO_profile=True,effective_semantic_controls=8,wrong_result_type_rejected=True,live_position_and_second_constants_and_escaped_first_packet=True,FP_bit_carriers_not_exception_timing_or_hardware_claim=True,providers_are_typed_void_contract_stubs=True,owned_temp_root=str(root),vectors_sha256=p.sha(vectors),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
