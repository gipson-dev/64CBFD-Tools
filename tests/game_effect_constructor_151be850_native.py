"""SDK32 typed seven-argument interface, packet layout and live overlap checks."""
from dataclasses import replace
from pathlib import Path
import json,shutil,struct,subprocess,tempfile
from tools.experiments import game_effect_constructor_151be850_match as p
from tools.tests import game_effect_constructor_151be850_execution as e
PREFIX=''
def prefix():
    text=(p.O/'selected-source.c').read_text();start=text.index('typedef struct { u8 entries[3]; } EffectKinds151BE850;')
    return '#include <ultra64.h>\n#include "structs.h"\n'+text[start:text.index('/* Select the surface effect',start)]+'\nvoid *func_151BE850(struct17*,f32,u8,u8,u8,u8,u8);\n'
REGIONS=((e.POSITION-16,48),(e.STATE,64),(e.OUTPUT-16,0x160),(e.MARK,16),(e.KINDS,4),(e.SCALE,4),(e.STATEPTR,4),(e.SCENE,4))
SIZE=sum(n for _,n in REGIONS)
def flatten(m):return bytes(m[a+i]for a,n in REGIONS for i in range(n))

def harness():
    return PREFIX+r'''
#include "native_runtime.h"
extern void *call_target(struct17*,f32,u8,u8,u8,u8,u8);
u32 N233_indirect;
EffectKinds151BE850 D_800AA8B0;f32 D_800AA8DC;u8 *D_800D2E4C;s32 D_800BE9F0;
static struct {u8 before[16];struct17 value;u8 after[20];} position;
static u8 state[64];static union{u32 align;u8 bytes[352];} output;static u32 marker[4];static u8 surface;
static u32 row[17],stage;static u8 initial[496],expected[496],actual[496],wanted[88],wantedCopy[24];
static const u32 finite[]={FINITE};
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(struct17)==12&&sizeof(EffectKinds151BE850)==3&&sizeof(EffectResourceDescriptor151BE850)==88&&sizeof(EffectConstruction151BE850)==108,"SDK32 complete extents");
_Static_assert(__builtin_offsetof(EffectConstruction151BE850,descriptor)==20&&__builtin_offsetof(EffectConstruction151BE850,field10)==16&&__builtin_offsetof(EffectResourceDescriptor151BE850,position)==0x44&&__builtin_offsetof(EffectResourceDescriptor151BE850,surface)==0x50&&__builtin_offsetof(EffectResourceDescriptor151BE850,retained54)==0x54,"overlap and descriptor fields");
static u32 be(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void big(u8*p,u32 v,unsigned n){unsigned j;for(j=0;j<n;j++)p[n-1-j]=v>>(8*j);}
static u32 get(const void*p,unsigned n){u32 v=0;if(n==2){u16 h;memcpy(&h,p,2);v=h;}else memcpy(&v,p,4);return v;}
static void set(void*p,u32 v){memcpy(p,&v,4);}
static int padding(unsigned i){return i==5||i==0x2e||i==0x2f||(i>=0x39&&i<=0x3b)||i==0x42||i==0x43||i>=0x54;}
static void die(const char*why,unsigned at){fprintf(stderr,"%s byte/stage %u\n",why,at);exit(42);}
static void decode(void){unsigned j;memcpy(&position,initial,48);for(j=0;j<3;j++)set((u8*)&position.value+4*j,be(initial+16+4*j));memcpy(state,initial+48,64);memcpy(output.bytes,initial+112,352);for(j=0;j<4;j++)marker[j]=be(initial+464+4*j);memcpy(&D_800AA8B0,initial+480,3);set(&D_800AA8DC,be(initial+484));D_800D2E4C=state;D_800BE9F0=(s32)be(initial+492);}
static void encode(void){unsigned j;memcpy(actual,&position,48);for(j=0;j<3;j++)big(actual+16+4*j,get((u8*)&position.value+4*j,4),4);memcpy(actual+48,state,64);memcpy(actual+112,output.bytes,352);if(row[15]==1&&row[6])for(j=0;j<4;j++)big(actual+112+16+0x120+4*j,get(output.bytes+16+0x120+4*j,4),4);for(j=0;j<4;j++)big(actual+464+4*j,marker[j],4);memcpy(actual+480,&D_800AA8B0,3);actual[483]=initial[483];big(actual+484,get(&D_800AA8DC,4),4);big(actual+488,0x31000,4);big(actual+492,(u32)D_800BE9F0,4);}
static void effect(unsigned ordinal){unsigned j,enabled=(row[7]&(ordinal==0?1:ordinal==1?2:ordinal==2?4:ordinal==3?16:32));marker[ordinal%4]=0x13579bdf+ordinal;if(enabled&&ordinal<3){for(j=0;j<3;j++)set((u8*)&position.value+4*j,finite[(row[8]+j+ordinal+2)%6]);if(ordinal){for(j=0;j<3;j++)D_800AA8B0.entries[j]=5+j+ordinal;set(&D_800AA8DC,0x3f800001);D_800BE9F0=row[5]==7?0:7;}}}
void func_1510F800(s32 context){if(stage++!=0||context)die("context",stage);effect(0);}
u8 *func_1510FD20(s32 x,s32 z){if(stage++!=1||(u32)x!=row[12]||(u32)z!=row[13])die("query",stage);effect(1);return row[10]?&surface:0;}
void func_151436B4(f32 yaw,f32 pitch,f32 radius,struct17*out){unsigned j;if(stage++!=2||get(&yaw,4)!=row[14]||get(&pitch,4)||get(&radius,4)!=0x421c0000)die("polar",stage);effect(2);for(j=0;j<3;j++)set((u8*)out+4*j,finite[(row[8]+j+3)%6]);}
s32 func_15157010(s32 desc,s32 selector,f32 scale,s32 count,s32 field118,s32 extra,u8 mode,s32 owner){unsigned j;u8 bytes[88];EffectResourceDescriptor151BE850*d=(void*)desc;const unsigned words[]={8,12,16,20,24,28,32,36,40,60,68,72,76};
 if(stage++!=3||selector||get(&scale,4)!=0x3f800000||count!=3||field118!=255||extra!=24||mode!=255||owner!=1)die("factory ABI",stage);
 memcpy(bytes,d,88);for(j=0;j<13;j++)big(bytes+words[j],get((u8*)d+words[j],4),4);big(bytes+6,get((u8*)d+6,2),2);if(d->surface!=(row[10]?&surface:0))die("surface",80);big(bytes+80,row[10]?0x60000:0,4);
 for(j=0;j<88;j++)if(!padding(j)&&bytes[j]!=wanted[j])die("descriptor",j);
 effect(3);if(row[7]&16){u8*c=(u8*)d-20;for(j=0;j<108;j++){unsigned canonical=j<16?(j&~3)+(3-(j&3)):j;c[j]^=(canonical*7+0x55)&255;}}
 return row[6]?(s32)(output.bytes+16):0;
}
void *func_151BEEE0(f32 angle,struct17*pos,s32 resource,u8 priority,u8 mode,u8 flag,s32 surf,u8 slot,s32 owner){if(stage++!=2||get(&angle,4)!=row[3]||pos!=&position.value||resource!=3||priority!=255||mode!=(u8)row[0]||flag!=(u8)row[1]||(u8*)surf!=(row[10]?&surface:0)||slot!=255||owner!=1)die("fallback ABI",stage);effect(3);return row[6]?output.bytes+16:0;}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 count,k,j;f32 angle;void*result;if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&count,4,1,f)!=1)return 41;
 for(k=0;k<count;k++){if(fread(row,4,17,f)!=17||fread(initial,1,496,f)!=496||fread(expected,1,496,f)!=496||fread(wanted,1,88,f)!=88||fread(wantedCopy,1,24,f)!=24)return 41;decode();stage=0;N233_indirect=row[9];set(&angle,row[3]);result=call_target(&position.value,angle,row[2],row[1],row[0],255,1);if(result!=(row[11]?(void*)(output.bytes+16):0)||stage!=row[16])die("return/calls",stage);
 if(row[15]==1&&row[6]){u8*payload=output.bytes+16+0x120;u8 bytes[24];memcpy(bytes,payload,24);for(j=0;j<4;j++)big(bytes+4*j,get(payload+4*j,4),4);for(j=0;j<24;j++)if(!(j>=17&&j<=19)&&bytes[j]!=wantedCopy[j])die("overlapping payload",j);}
 encode();for(j=0;j<496;j++){unsigned payload=j-(112+16+0x120);if(row[15]==1&&row[6]&&payload>=17&&payload<=19)continue;if(actual[j]!=expected[j]){fprintf(stderr,"case %u public %u got %x want %x\n",k,j,actual[j],expected[j]);return 42;}}
 }if(fgetc(f)!=EOF)return 41;fclose(f);return 0;}
'''.replace('{FINITE}','{'+','.join(hex(v)for v in e.FINITE)+'}')

def main():
    global PREFIX
    PREFIX=prefix()
    e.prepare();native=p.O/'native-sdk32';assert not native.exists();native.mkdir()
    for suffix in('runtime.c','runtime.h'):(native/('native_'+suffix)).write_bytes((p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)).read_bytes())
    (native/'harness.c').write_text(harness());corpus=[replace(c,connected=False,finite=True,fcsr=0)for c in e.cases()if not c.effects&8];vectors=native/'vectors.bin'
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',2*len(corpus)))
        for indirect in(0,1):
            for c in corpus:
                m=e.fixture(c);h=e.STACK+c.phase
                for j,v in enumerate(e.args(c)[4:],4):e.put(m,h+4*j,v)
                want=e.reference(m,c);query=next(a for t,a in want['calls']if t==e.QUERY);polar=next((a for t,a in want['calls']if t==e.POLAR),None)
                path=1 if polar else 2 if any(t==e.FALLBACK for t,a in want['calls'])else 0
                # memcpy is the real runtime helper, not an opaque callback.
                # INIT's marker remains because the real byte-copy helper has
                # no artificial opaque-callback marker side effect.
                if want['copies']:e.put(want['public'],e.MARK,0x13579bdf)
                f.write(struct.pack('<17I',*map(e.U,(c.mode,c.flag,c.field64,c.angle,c.state,c.scene,c.outcome,c.effects,c.seed,indirect,bool(c.surface),bool(want['result']),*query,polar[0]if polar else 0,path,4 if path==1 else 3 if path==2 else 2))))
                f.write(flatten(m));f.write(flatten({**m,**want['public']}));f.write(want['packets'][0]if want['packets']else bytes(88));f.write(want['copies'][0]if want['copies']else bytes(24))
    selected=(p.O/'selected-source.c').read_text();a,b=p.function_span(selected,p.FN);body=selected[a:b]
    caller=native/'caller.c';caller.write_text(PREFIX+'extern u32 N233_indirect;\nvoid *call_target(struct17*p,f32 a,u8 b,u8 c,u8 d,u8 e,u8 f){void*(*volatile callback)(struct17*,f32,u8,u8,u8,u8,u8)=func_151BE850;if(N233_indirect)return callback(p,a,b,c,d,e,f);return func_151BE850(p,a,b,c,d,e,f);}\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    root=Path(tempfile.mkdtemp(prefix='cbfd-n233-native-'));shutil.copyfile(vectors,root/'vectors.bin')
    def run(label,content,opt='-O2',lto=False,expected=0):
        src=native/(label+'-target.c');src.write_text(PREFIX+content+'\n');exe=native/(label+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(src),str(caller),str(native/'harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(native/(label+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr[-2200:])
        dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(root/'vectors.bin')],capture_output=True,text=True);(native/(label+'-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(label,q.returncode,q.stderr)
        row=dict(label=label,exit=q.returncode,executions=0 if expected else 2*len(corpus));print(json.dumps(row),flush=True);return row
    profiles=[run(label,body,opt,lto)for label,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    controls=[('deny-mode-two','mode >= 3','mode >= 2'),('wrong-resource','descriptor.resource = 162','descriptor.resource = 163'),('wrong-field64','context.field10 = field64','context.field10 = 0'),('wrong-flags','0x10 : 0) | 0xE','0x10 : 0) | 0xF'),('wrong-height','- 40.0f','+ 40.0f'),('wrong-kind','kinds.entries[mode]','kinds.entries[(mode + 1) % 3]'),('lost-overlap-header','memcpy(created + 0x120, &context, 24)','memcpy(created + 0x120, &context, 20)'),('wrong-copy-result','if (created != NULL) memcpy(created + 0x120, &context, 24);','if (created != NULL) return memcpy(created + 0x120, &context, 24);')]
    for label,old,new in controls:assert old in body;run(label,body.replace(old,new),expected=42)
    bad=native/'wrong-result.c';bad.write_text(PREFIX+'s32 func_151BE850(struct17*p,f32 a,u8 b,u8 c,u8 d,u8 e,u8 f){return 0;}\n');q=subprocess.run(flags+['-fsyntax-only',str(bad)],cwd=p.R,capture_output=True,text=True);(native/'wrong-result.log').write_text(q.stdout+q.stderr);assert q.returncode and 'conflicting types'in q.stderr
    row=dict(cases_per_profile=2*len(corpus),executions=8*len(corpus),profiles=profiles,public_bytes_compared=496,descriptor_bytes_compared=88,payload_bytes_compared=24,only_indeterminate_descriptor_and_payload_bytes_masked=[12,3],SDK32_sizes=[88,108],direct_and_volatile_pointer_result_seven_argument_callback_separate_TU=True,strict_aliasing_trapping_UBSan=True,LTO_profile=True,effective_semantic_controls=8,wrong_result_type_rejected=True,live_position_after_three_callbacks_and_descriptor_header_overlap=True,valid_finite_position_to_s32_domain=True,opaque_helpers_are_typed_contracts=True,FP_traps_or_hardware_acceptance_not_claimed=True,owned_temp_root=str(root),vectors_sha256=p.sha(vectors),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
