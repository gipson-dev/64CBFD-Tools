"""SDK32 native updater with typed objects, live providers and independent bytes.

NaN values are compared by quiet-NaN classification; payloads, status flags,
signaling NaNs and hardware traps are outside the portable native claim.
"""
from pathlib import Path
import json,shutil,struct,subprocess,tempfile
from tools.tests import game_number_popup_update_151bf81c_execution as e
from tools.experiments import game_number_popup_update_151bf81c_match as p
STATE='typedef struct {void *model;void *digits[2];f32 height,wobble;u8 flags;} NumberPopupState151BF340;\n'
PREFIX='#include <ultra64.h>\n#include "structs.h"\n'+STATE+p.DECLS+'\nextern u8 D_800D2458;\nf32 sinf(f32);\nvoid func_151BF81C(NumberPopupOwner151BF81C*);\n'
REGIONS=((e.OWNER-16,96),*[(a-16,160)for a in e.MODELS],*[(a-16,96)for a in e.GLYPHS],(e.MARK,4),(e.BUSY,1),(e.CANCEL,1),(e.STAGE,1),(e.BARRIER,1),(e.VIEW,1),*[(e.CONSTANT+4*j,4)for j in range(6)],(e.DELTA,4),(e.FADE,4),(e.PROGRESS,4),(e.LIMIT,4),(e.TICKS,4),(e.INVERT,1))
FIELDS=[(0,30,2,0),*[(0,16+j,4,2)for j in(40,44,48)],*[(0,16+j,4,1)for j in(52,56)],*[(i,16+j,4,1)for i in(1,2)for j in(84,88)],*[(i,16+j,4,1)for i in(3,4,5)for j in(16,20)],(6,0,4,0),*[(i,0,4,1)for i in range(12,20)]]
canon=lambda x:0x7fc00000 if x&0x7f800000==0x7f800000 and x&0x7fffff else x
def canonical(m):
    out=bytearray(m[a+i]for a,n in REGIONS for i in range(n));starts=[];offset=0
    for a,n in REGIONS:starts.append(offset);offset+=n
    for i,off,n,kind in FIELDS:
        if kind==1:out[starts[i]+off:starts[i]+off+4]=canon(e.read(m,REGIONS[i][0]+off)).to_bytes(4,'big')
    return out
def harness():
    return PREFIX+r'''
#include "native_runtime.h"
extern void call_target(NumberPopupOwner151BF81C*);
u32 N230_indirect;
u8 D_800BEAC0,D_800BEAC1,D_800C35EA,D_800BE9B4,D_800D2458;
f32 D_800AA918,D_800AA91C,D_800AA920,D_800AA924,D_800AA928,D_800AA92C,D_800BE9A4;
static struct {u8 pre[16];NumberPopupOwner151BF81C value;u8 post[16];} owner;
static struct {u8 pre[16];NumberPopupModelObject151BF81C value;u8 post[52];} models[2];
static struct {u8 pre[16];NumberPopupGlyphObject151BF81C value;u8 post[56];} glyphs[3];
static u32 marker;static f32 fade;static u8 progress[4],limit[4],ticks[4],invert;
static u32 row[8],ordinal,observed[4][4];static u8 initial[758],expected[758],actual[758];
static u8*const regions[]={(u8*)&owner,(u8*)&models[0],(u8*)&models[1],(u8*)&glyphs[0],(u8*)&glyphs[1],(u8*)&glyphs[2],(u8*)&marker,&D_800BEAC0,&D_800BEAC1,&D_800C35EA,&D_800BE9B4,&D_800D2458,(u8*)&D_800AA918,(u8*)&D_800AA91C,(u8*)&D_800AA920,(u8*)&D_800AA924,(u8*)&D_800AA928,(u8*)&D_800AA92C,(u8*)&D_800BE9A4,(u8*)&fade,progress,limit,ticks,&invert};
static f32*const coefficients[]={&D_800AA918,&D_800AA91C,&D_800AA920,&D_800AA924,&D_800AA928,&D_800AA92C};
static const u32 sizes[]={96,160,160,96,96,96,4,1,1,1,1,1,4,4,4,4,4,4,4,4,4,4,4,1};
static const u32 guest[]={0x2fff0,0x6fff0,0x70ff0,0x4fff0,0x50ff0,0x51ff0,0x60000,0x800beac0,0x800beac1,0x800c35ea,0x800be9b4,0x800d2458,0x800aa918,0x800aa91c,0x800aa920,0x800aa924,0x800aa928,0x800aa92c,0x800be9a4,0x800dddc8,0x800dddc0,0x800dde28,0x800dddb0,0x800dddac};
static const u32 fields[][4]={FIELDS};
static const u32 floats[]={FLOATS};
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(NumberPopupOwner151BF81C)==64&&sizeof(NumberPopupState151BF340)==24,"SDK32 owner");
_Static_assert(sizeof(NumberPopupModelObject151BF81C)==92&&sizeof(NumberPopupGlyphObject151BF81C)==24&&sizeof(owner)==96&&sizeof(models[0])==160&&sizeof(glyphs[0])==96,"object layouts");
_Static_assert(__builtin_offsetof(NumberPopupOwner151BF81C,flags)==13&&__builtin_offsetof(NumberPopupOwner151BF81C,lifetime)==14&&__builtin_offsetof(NumberPopupOwner151BF81C,popup)==40&&__builtin_offsetof(NumberPopupModelObject151BF81C,x)==84&&__builtin_offsetof(NumberPopupGlyphObject151BF81C,x)==16,"field offsets");
static u32 be(const u8*p,unsigned n){u32 v=0;unsigned j;for(j=0;j<n;j++)v=(v<<8)|p[j];return v;}
static void big(u8*p,u32 v,unsigned n){unsigned j;for(j=0;j<n;j++)p[n-1-j]=v>>(8*j);}
static u32 get(const void*p,unsigned n){u32 v=0;if(n==2){u16 h;memcpy(&h,p,2);v=h;}else memcpy(&v,p,4);return v;}
static void set(void*p,u32 v,unsigned n){if(n==2){u16 h=v;memcpy(p,&h,2);}else memcpy(p,&v,4);}
static u32 nan(u32 v){return(v&0x7f800000u)==0x7f800000u&&(v&0x7fffff)?0x7fc00000u:v;}
static f32 floating(u32 v){f32 f;memcpy(&f,&v,4);return f;}
static u32 bits(f32 f){return get(&f,4);}
static u32 locate(const void*p){u32 v=(u32)p;unsigned j;for(j=0;j<24;j++)if(v>=(u32)regions[j]&&v-(u32)regions[j]<sizes[j])return guest[j]+v-(u32)regions[j];return v;}
static void*resolve(u32 v){unsigned j;for(j=0;j<24;j++)if(v>=guest[j]&&v-guest[j]<sizes[j])return regions[j]+v-guest[j];return(void*)v;}
static void decode(void){unsigned j,k,at=0,starts[24];for(j=0;j<24;j++){starts[j]=at;memcpy(regions[j],initial+at,sizes[j]);at+=sizes[j];}for(j=0;j<sizeof(fields)/sizeof(fields[0]);j++){const u32*f=fields[j];u32 v=be(initial+starts[f[0]]+f[1],f[2]);if(f[3]==2)v=(u32)resolve(v);set(regions[f[0]]+f[1],v,f[2]);}}
static void encode(void){unsigned j,at=0,starts[24];for(j=0;j<24;j++){starts[j]=at;memcpy(actual+at,regions[j],sizes[j]);at+=sizes[j];}for(j=0;j<sizeof(fields)/sizeof(fields[0]);j++){const u32*f=fields[j];u32 v=get(regions[f[0]]+f[1],f[2]);if(f[3]==2)v=locate((void*)v);if(f[3]==1)v=nan(v);big(actual+starts[f[0]]+f[1],v,f[2]);}}
static u32 rounding(void){u32 v;static const u32 inv[]={0,3,2,1};__asm__ volatile("stmxcsr %0":"=m"(v));return inv[(v>>13)&3];}
static void setround(u32 r){u32 v;static const u32 map[]={0,3,2,1};__asm__ volatile("stmxcsr %0":"=m"(v));v=(v&~0x6000u)|(map[r&3]<<13);__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
static void record(u32 target,u32 arg){if(ordinal==4)exit(43);observed[ordinal][0]=target;observed[ordinal][1]=target==0x15047d60?nan(arg):arg;observed[ordinal][2]=rounding();observed[ordinal][3]=0;ordinal++;}
static void effects(u32 target){unsigned j;NumberPopupOwner151BF81C*o=&owner.value;marker^=target;
 if(row[2]&1){D_800D2458+=127;D_800C35EA=1;D_800BE9B4=target==0x15181cc8;}
 if(row[2]&2){o->popup.model=row[7]&1?&models[1].value:0;o->popup.digits[0]=row[7]&2?&glyphs[2].value:0;o->popup.digits[1]=row[7]&4?&glyphs[2].value:0;set(&o->popup.height,floats[(row[3]+(target==0x15047d60?3:5))%22],4);set(&o->popup.wobble,floats[(row[3]+5)%22],4);o->flags^=0x40;o->lifetime=(s16)0x8123;o->popup.flags^=0x80;}
 if(row[2]&4){set(&D_800BE9A4,floats[(row[3]+4)%22],4);for(j=0;j<6;j++)set(coefficients[j],floats[(row[3]+j)%22],4);}
 if(row[2]&8)setround(rounding()+ordinal);
}
s32 func_15181CC8(s32 a){record(0x15181cc8,(u32)a);effects(0x15181cc8);return(s32)row[0];}
s32 func_1517EF00(s32 a){record(0x1517ef00,(u32)a);effects(0x1517ef00);return(s32)row[1];}
f32 sinf(f32 a){record(0x15047d60,bits(a));effects(0x15047d60);return floating(row[4]);}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 count,index,n,j,k,wanted[4],last;if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&count,4,1,f)!=1)return 41;
 for(index=0;index<count;index++){if(fread(row,4,8,f)!=8||fread(initial,1,758,f)!=758||fread(expected,1,758,f)!=758||fread(&n,4,1,f)!=1)return 41;decode();ordinal=0;N230_indirect=row[6];setround(row[5]);call_target(&owner.value);encode();if(ordinal!=n){fprintf(stderr,"case %u calls %u expected %u\n",index,ordinal,n);return 42;}if(memcmp(actual,expected,758)){for(j=0;j<758;j++)if(actual[j]!=expected[j])break;fprintf(stderr,"case %u public byte %u got %x expected %x\n",index,j,actual[j],expected[j]);return 42;}
  for(j=0;j<n;j++){if(fread(wanted,4,4,f)!=4)return 41;if(memcmp(wanted,observed[j],16)){for(k=0;k<4;k++)if(wanted[k]!=observed[j][k])break;fprintf(stderr,"case %u call %u lane %u got %x expected %x\n",index,j,k,observed[j][k],wanted[k]);return 42;}}if(fread(&last,4,1,f)!=1||rounding()!=last)return 42;
 }if(fgetc(f)!=EOF)return 41;fclose(f);return 0;}
'''.replace('{FIELDS}','{'+','.join('{'+','.join(map(str,row))+'}'for row in FIELDS)+'}').replace('{FLOATS}','{'+','.join(hex(x)for x in e.FLOATS)+'}')
def main():
    e.prepare();native=p.O/'native-sdk32';assert not native.exists();native.mkdir()
    for suffix in('runtime.c','runtime.h'):(native/('native_'+suffix)).write_bytes((p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)).read_bytes())
    (native/'harness.c').write_bytes(harness().encode());corpus=[c for c in e.cases()if not c.connected and c.alias in(0,1)];vectors=native/'vectors.bin'
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',2*len(corpus)))
        for indirect in(0,1):
            for c in corpus:
                initial=e.fixture(c);want=e.reference(initial,c);f.write(struct.pack('<8I',e.U(c.check),e.U(c.prior),c.effects,c.pattern,c.wave,c.fcsr,indirect,c.mask));f.write(canonical(initial));f.write(canonical({**initial,**want['public']}));f.write(struct.pack('<I',len(want['calls'])))
                for(t,args),csr in zip(want['calls'],want['observations']):f.write(struct.pack('<4I',t,canon(args[0])if t==e.SIN else args[0],csr&3,0))
                f.write(struct.pack('<I',want['fcsr']&3))
    text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);body=text[a:b];caller=native/'caller.c';caller.write_bytes((PREFIX+'extern u32 N230_indirect;\nvoid call_target(NumberPopupOwner151BF81C*o){void(*volatile callback)(NumberPopupOwner151BF81C*)=func_151BF81C;if(N230_indirect)callback(o);else func_151BF81C(o);}\n').encode())
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n230-native-'));shutil.copyfile(vectors,runroot/'vectors.bin');assert p.sha(vectors)==p.sha(runroot/'vectors.bin')
    def run(label,content,opt='-O2',lto=False,expected=0):
        src=native/(label+'-target.c');src.write_bytes((PREFIX+content+'\n').encode());exe=native/(label+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(src),str(caller),str(native/'harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(native/(label+'-build.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,(label,q.stderr[-2600:])
        dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(runroot/'vectors.bin')],capture_output=True,text=True);(native/(label+'-run.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        row=dict(label=label,exit=q.returncode,command=cmd,executions=2*len(corpus)if not expected else 0);print(json.dumps({k:v for k,v in row.items()if k!='command'}),flush=True);return row
    rows=[run(label,body,opt,lto)for label,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    controls=[('disable-gate','D_800BEAC1 || D_800BEAC0','D_800BEAC1 && D_800BEAC0'),('stage-byte','D_800C35EA == 1','D_800C35EA != 0'),('expire-flag','owner->flags |= 1','owner->flags |= 2'),('sine-time','110.0f - state->height','109.0f - state->height'),('normalization','/ 1.0f','/ 2.0f'),('digit-side','+ 48.0f) - 12.0f','+ 48.0f) + 12.0f'),('stale-height','state->height -= D_800BE9A4','state->height = initialHeight - D_800BE9A4'),('stale-viewport','D_800D2458 ?','initialViewport ?')]
    negatives=[]
    for label,old,new in controls:
        assert old in body;content=body.replace(old,new)
        if label=='stale-height':content=content.replace('    f32 wave;','    f32 wave;\n    f32 initialHeight = state->height;')
        if label=='stale-viewport':content=content.replace('    f32 wave;','    f32 wave;\n    u8 initialViewport = D_800D2458;')
        negatives.append(run(label,content,expected=42))
    bad=native/'bad-result.c';bad.write_bytes((PREFIX+'s32 func_151BF81C(NumberPopupOwner151BF81C*o){return 0;}\n').encode());q=subprocess.run(flags+['-fsyntax-only',str(bad)],cwd=p.R,capture_output=True,text=True);(native/'bad-result.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode and'conflicting types'in q.stderr
    report=dict(cases_per_profile=2*len(corpus),executions=8*len(corpus),profiles=rows,public_bytes_compared=758,all_public_bytes_compared_no_padding_masks=True,NaN_values_compared_by_classification_payloads_not_claimed=True,typed_owner_model_glyph_layouts=[64,92,24],direct_and_volatile_void_pointer_callback_separate_TU=True,strict_aliasing_trapping_UBSan=True,LTO_profile=True,rounding_modes=4,effective_semantic_controls=len(negatives),wrong_result_type_rejected=True,shared_glyph_alias_and_callback_live_mutations=True,native_FP_status_signaling_NaN_and_hardware_traps_not_claimed=True,providers_are_typed_contract_stubs_not_reconstructed_implementations=True,vectors_sha256=p.sha(vectors),owned_temp_root=str(runroot),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in report.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
