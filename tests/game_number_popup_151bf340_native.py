"""SDK32 native decimal popup with independent field/byte vectors and ABI TUs.

Only defined descriptor bytes are compared. Guest frame padding, hardware FP
flags, out-of-range table indices and actual providers are separate claims.
"""
from pathlib import Path
import json,shutil,struct,subprocess,tempfile
from tools.tests import game_number_popup_151bf340_execution as e
from tools.experiments import game_number_popup_151bf340_match as p
REGIONS=((e.PARENT_NODE-16,96),(e.MODEL_NODE-16,340),(e.GLYPH_NODES[0]-16,144),(e.GLYPH_NODES[1]-16,144),(e.MARK,4),(e.VIEW,1),(e.PHASE,8),(e.VECTOR,12),(e.LUT,40))
canonical=lambda m:bytes(m[a+i]for a,n in REGIONS for i in range(n))
PREFIX='#include <ultra64.h>\n#include "structs.h"\n'+p.EARLY_DECLS+p.DECLS+'\nvoid func_151BF340(u8,s32);\n'
MODEL_WORDS=(8,12,16,20,24,28,32,36,40,60,68,72,76)
GLYPH_WORDS=(0,4,8,12,36,40,44,48,52,56,60,72,76,80,84)
def harness():
    return PREFIX+r'''
#include "native_runtime.h"
extern void call_target(u8,s32);
u32 N229_indirect;
NumberPopupDigitTable151BF340 D_800AA8B4;
struct17 D_800A5480;
f32 D_800AA910,D_800AA914;
u8 D_800D2458;
static struct {u8 before[16];struct {u8 head[40];NumberPopupState151BF340 state;} value;u8 after[16];} parent;
static union {u32 align;u8 bytes[340];} model;
static union {u32 align;u8 bytes[144];} glyphs[2];
static u32 marker,row[10],ordinal,glyph_index,observed[16][16];
static u8 packets[16][88],initial[789],expected[789],actual[789],mask[789];
static u8 *const regions[]={(u8*)&parent,model.bytes,glyphs[0].bytes,glyphs[1].bytes,(u8*)&marker,&D_800D2458,(u8*)&D_800AA910,(u8*)&D_800AA914,(u8*)&D_800A5480,(u8*)&D_800AA8B4};
static const u32 sizes[]={96,340,144,144,4,1,4,4,12,40};
static const u32 guest[]={0x2fff0,0x6fff0,0x4fff0,0x50ff0,0x60000,0x800d2458,0x800aa910,0x800aa914,0x800a5480,0x800aa8b4};
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(NumberPopupState151BF340)==24,"SDK32 state");
_Static_assert(sizeof(NumberPopupModel151BF340)==88&&sizeof(NumberPopupGlyph151BF340)==88&&sizeof(NumberPopupTransform151BF340)==20&&sizeof(NumberPopupDigitTable151BF340)==40,"descriptors");
_Static_assert(__builtin_offsetof(NumberPopupState151BF340,flags)==20&&__builtin_offsetof(NumberPopupModel151BF340,position)==68&&__builtin_offsetof(NumberPopupModel151BF340,field54)==84&&__builtin_offsetof(NumberPopupGlyph151BF340,scaleX)==72&&__builtin_offsetof(NumberPopupGlyph151BF340,field44)==68,"offsets");
static u32 be(const u8*p){return(u32)p[0]<<24|(u32)p[1]<<16|(u32)p[2]<<8|p[3];}
static u32 get(const void*p){u32 v;memcpy(&v,p,4);return v;}
static void set(void*p,u32 v){memcpy(p,&v,4);}
static void big(u8*p,u32 v){unsigned j;for(j=0;j<4;j++)p[3-j]=v>>(j*8);}
static void halfbig(u8*p,u16 v){p[0]=v>>8;p[1]=v;}
static u32 bits(f32 x){return get(&x);}
static f32 floating(u32 x){f32 v;memcpy(&v,&x,4);return v;}
static u32 locate(const void*p){u32 v=(u32)p;unsigned j;for(j=0;j<10;j++)if(v>=(u32)regions[j]&&v-(u32)regions[j]<sizes[j])return guest[j]+v-(u32)regions[j];return v;}
static const u8 model_words[]={8,12,16,20,24,28,32,36,40,60,68,72,76},model_halves[]={6,84,86},model_pad[]={5,46,47,57,58,59,66,67,80,81,82,83};
static const u8 glyph_words[]={0,4,8,12,36,40,44,48,52,56,60,72,76,80,84},glyph_halves[]={18,20,22,24},glyph_pad[]={17,66,67,69,70,71};
static void encode_descriptor(u8*out,const u8*src,u32 kind){unsigned j;const u8 *words=kind==1?model_words:glyph_words,*halves=kind==1?model_halves:glyph_halves,*padding=kind==1?model_pad:glyph_pad;unsigned nw=kind==1?13:15,nh=kind==1?3:4,np=kind==1?12:6;u16 v;
 memcpy(out,src,88);for(j=0;j<nw;j++)big(out+words[j],get(src+words[j]));for(j=0;j<nh;j++){memcpy(&v,src+halves[j],2);halfbig(out+halves[j],v);}for(j=0;j<np;j++)out[padding[j]]=0;
}
static void decode(void){unsigned j,k,at=0;for(j=0;j<10;j++){memcpy(regions[j],initial+at,sizes[j]);at+=sizes[j];}
 marker=be((u8*)&marker);set(&D_800AA910,be((u8*)&D_800AA910));set(&D_800AA914,be((u8*)&D_800AA914));for(k=0;k<3;k++)set((u8*)&D_800A5480+4*k,be((u8*)&D_800A5480+4*k));for(k=0;k<10;k++)set(&D_800AA8B4.digits[k],be((u8*)&D_800AA8B4.digits[k]));
}
static void encode(void){unsigned j,k,at=0;u8 *dst,*src;for(j=0;j<10;j++){memcpy(actual+at,regions[j],sizes[j]);at+=sizes[j];}
 if(row[3]){halfbig(actual+16+14,300);src=(u8*)&parent.value.state;dst=actual+56;for(j=0;j<3;j++)big(dst+4*j,locate((void*)get(src+4*j)));big(dst+12,get(src+12));big(dst+16,get(src+16));}
 if(row[3]&&row[4]){encode_descriptor(actual+96+32,model.bytes+32,1);for(j=0;j<5;j++)big(actual+96+16+288+4*j,get(model.bytes+16+288+4*j));}
 for(k=0;k<2;k++)if(row[3]&&(row[5]>>k&1)&&k<glyph_index)encode_descriptor(actual+436+144*k+32,glyphs[k].bytes+32,2);
 big(actual+724,marker);big(actual+729,bits(D_800AA910));big(actual+733,bits(D_800AA914));for(j=0;j<3;j++)big(actual+737+4*j,get((u8*)&D_800A5480+4*j));for(j=0;j<10;j++)big(actual+749+4*j,(u32)D_800AA8B4.digits[j]);
}
static u32 rounding(void){u32 v;static const u32 inv[]={0,3,2,1};__asm__ volatile("stmxcsr %0":"=m"(v));return inv[(v>>13)&3];}
static void setround(u32 r){u32 v;static const u32 map[]={0,3,2,1};__asm__ volatile("stmxcsr %0":"=m"(v));v=(v&~0x6000u)|(map[r&3]<<13);__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
static void record(u32 target,const u32*args,unsigned n,const u8*packet,unsigned bytes,unsigned kind){u32 *out;unsigned j;if(ordinal==16)exit(43);out=observed[ordinal];memset(out,0,64);memset(packets[ordinal],0,88);out[0]=target;for(j=0;j<n;j++)out[j+1]=args[j];out[10]=rounding();if(packet){if(kind)encode_descriptor(packets[ordinal],packet,kind);else{memcpy(packets[ordinal],packet,bytes);if(bytes==24){for(j=0;j<5;j++)big(packets[ordinal]+4*j,get(packet+4*j));memset(packets[ordinal]+21,0,3);}else for(j=0;j<5;j++)big(packets[ordinal]+4*j,get(packet+4*j));}}ordinal++;}
static void effects(u32 target,u8*packet,unsigned index){unsigned j;u8 raw[24];marker^=target^(index*0x11111111u);
 if((row[6]&1)&&(target==0x15157010||target==0x1515548c)){D_800D2458+=127;D_800AA914=floating(0xbf000001);D_800AA910=floating(0x7fc04321);for(j=0;j<3;j++)set((u8*)&D_800A5480+4*j,0x40000000+j);for(j=0;j<10;j++)D_800AA8B4.digits[j]=0xabc0+j+(target==0x1515548c?17:0);}
 if((row[6]&2)&&packet){set(packet,0xdead0000u+index);set(packet+40,0xbad00000u+index);}
 if((row[6]&4)&&(target==0x15157010||target==0x1515548c)){for(j=0;j<24;j++)raw[j]=j*7+index*13+42;memcpy(&parent.value.state,raw,24);for(j=0;j<5;j++)set((u8*)&parent.value.state+j*4,be(raw+j*4));}
 if(row[6]&8)setround(rounding()+ordinal);
}
void func_151494E0(s32 a,u8 b){u32 args[]={(u32)a,b};record(0x151494e0,args,2,0,0,0);effects(0x151494e0,0,0);}
s32 func_150859AC(s16 a,s16 b){u32 args[]={(u32)(s32)a,(u32)(s32)b};record(0x150859ac,args,2,0,0,0);effects(0x150859ac,0,0);return(s32)row[0];}
f32 sinf(f32 a){static const u32 vals[]={0,0x80000000,1,0x80000001,0x3e9a1cad,0xbf000000,0x7f800000,0x7fc12345};u32 args[]={bits(a)};record(0x15047d60,args,1,0,0,0);effects(0x15047d60,0,0);return floating(vals[(row[7]+3)%8]);}
u8*func_15149130(s16 a,s8 b,s8 c,s8 d,u8 f,u8 g,s32 n,u8 slot,s32 owner){u32 args[]={(u32)(s32)a,(u32)(s32)b,(u32)(s32)c,(u32)(s32)d,f,g,(u32)n,slot,(u32)owner};u16 half=300;record(0x15149130,args,9,0,0,0);effects(0x15149130,0,0);if(!row[3])return 0;memcpy(parent.value.head+14,&half,2);parent.value.head[13]=0;parent.value.head[16]=255;parent.value.head[17]=96;parent.value.head[18]=255;parent.value.head[19]=73;memset(parent.value.head+20,0,16);return(u8*)&parent.value;}
s32 func_15157010(s32 descriptor,s32 a,f32 scale,s32 b,s32 c,s32 n,u8 slot,s32 owner){u8*packet=(u8*)(u32)descriptor;u32 args[]={0,(u32)a,bits(scale),(u32)b,(u32)c,(u32)n,slot,(u32)owner};record(0x15157010,args,8,packet,88,1);if(row[4])memcpy(model.bytes+32,packet,88);effects(0x15157010,packet,0);return row[4]?(s32)(model.bytes+16):0;}
void*func_1515548C(u8*packet,s32 a,s32*pair,s32 count,s32 extra,u8 slot,s32 owner){unsigned index=glyph_index++;u32 args[]={0,(u32)a,locate(pair),(u32)count,(u32)extra,slot,(u32)owner};record(0x1515548c,args,7,packet,88,2);if(row[5]>>index&1)memcpy(glyphs[index].bytes+32,packet,88);effects(0x1515548c,packet,index);return row[5]>>index&1?glyphs[index].bytes+16:0;}
void N229_zero(void*dst,int bytes){u32 args[]={0,(u32)bytes};record(0x100226f0,args,2,0,0,0);memset(dst,0,bytes);}
void*N229_copy(void*dst,const void*src,unsigned bytes){u32 args[]={locate(dst),0,bytes};record(0x10022ec0,args,3,src,bytes,0);return memcpy(dst,src,bytes);}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 count,index,n,j,k,wanted[16],last;u8 packet[88];if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&count,4,1,f)!=1)return 41;
 for(index=0;index<count;index++){if(fread(row,4,10,f)!=10||fread(initial,1,789,f)!=789||fread(expected,1,789,f)!=789||fread(mask,1,789,f)!=789||fread(&n,4,1,f)!=1)return 41;decode();ordinal=glyph_index=0;N229_indirect=row[9];setround(row[8]);call_target(row[1],(s32)row[2]);encode();
  if(ordinal!=n){fprintf(stderr,"case %u calls %u expected %u\n",index,ordinal,n);return 42;}for(j=0;j<789;j++)if(mask[j]&&actual[j]!=expected[j]){fprintf(stderr,"case %u public byte %u got %x expected %x\n",index,j,actual[j],expected[j]);return 42;}
  for(j=0;j<n;j++){if(fread(wanted,4,16,f)!=16||fread(packet,1,88,f)!=88)return 41;if(memcmp(wanted,observed[j],64)||memcmp(packet,packets[j],88)){for(k=0;k<16;k++)if(wanted[k]!=observed[j][k])break;fprintf(stderr,"case %u call %u lane %u got %x expected %x packet %u\n",index,j,k,k<16?observed[j][k]:0,k<16?wanted[k]:0,memcmp(packet,packets[j],88)!=0);return 42;}}
  if(fread(&last,4,1,f)!=1)return 41;if(rounding()!=last)return 42;
 }if(fgetc(f)!=EOF)return 41;fclose(f);return 0;}
'''

def mask_for(c):
    mask=bytearray([1]*789)
    if c.parent:
        if not c.effects&4:
            for j in range(21,24):mask[56+j]=0
        if c.model:
            for j in e.MODEL_PAD:mask[96+32+j]=0
        value=e.S(c.value);value=e.S(value-1)if value else 0;value=min(value,99);count=1 if value//10==0 else 2
        for i in range(count):
            if c.glyphs>>i&1:
                for j in e.GLYPH_PAD:mask[436+144*i+32+j]=0
    return mask
def packet(target,args,value):
    out=bytearray(88);out[:len(value)]=value
    if target==e.COPY and args[2]==24:out[21:24]=bytes(3)
    if target in(e.MODEL,e.GLYPH):
        for j in e.MODEL_PAD if target==e.MODEL else e.GLYPH_PAD:out[j]=0
    return out
def main():
    e.prepare();native=p.O/'native-sdk32-v4';assert not native.exists();native.mkdir()
    for suffix in('runtime.c','runtime.h'):(native/('native_'+suffix)).write_bytes((p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)).read_bytes())
    (native/'harness.c').write_bytes(harness().encode())
    corpus=[c for c in e.cases()if not c.connected and e.S(c.value)>=0];vectors=native/'vectors.bin'
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',2*len(corpus)))
        for indirect in(0,1):
            for c in corpus:
                initial=e.fixture(c);want=e.reference(initial,c);f.write(struct.pack('<10I',e.U(c.value),c.selector&255,e.U(c.owner),c.parent,c.model,c.glyphs,c.effects,c.pattern,c.fcsr,indirect));f.write(canonical(initial));f.write(canonical({**initial,**want['public']}));f.write(mask_for(c));f.write(struct.pack('<I',len(want['calls'])))
                for(target,args),(csr,snap)in zip(want['calls'],want['observations']):
                    if target in(e.ZERO,e.MODEL,e.GLYPH):args=(0,*args[1:])
                    elif target==e.COPY:args=(args[0],0,args[2])
                    values=[0]*16;values[0]=target;values[1:len(args)+1]=args;values[10]=csr&3;f.write(struct.pack('<16I',*values));f.write(packet(target,args,snap))
                f.write(struct.pack('<I',want['fcsr']&3))
    text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);body=text[a:b]
    caller=native/'caller.c';caller.write_bytes(b'#include <ultra64.h>\nextern u32 N229_indirect;\nvoid func_151BF340(u8,s32);\nvoid call_target(u8 slot,s32 owner){void(*volatile callback)(u8,s32)=func_151BF340;if(N229_indirect)callback(slot,owner);else func_151BF340(slot,owner);}\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n229-native-'));shutil.copyfile(vectors,runroot/'vectors.bin');assert p.sha(vectors)==p.sha(runroot/'vectors.bin')
    source_prefix=PREFIX+'\nvoid*N229_copy(void*,const void*,unsigned);\nvoid N229_zero(void*,int);\n#define memcpy N229_copy\n#define bzero N229_zero\n'
    def run(label,content,opt='-O2',lto=False,expected=0):
        src=native/(label+'-target.c');src.write_bytes((source_prefix+content+'\n').encode());exe=native/(label+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(src),str(caller),str(native/'harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(native/(label+'-build.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,(label,q.stderr[-3000:])
        dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(runroot/'vectors.bin')],capture_output=True,text=True);(native/(label+'-run.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        record=dict(label=label,exit=q.returncode,command=cmd,executions=2*len(corpus)if not expected else 0);print(json.dumps({k:v for k,v in record.items()if k!='command'}),flush=True);return record
    rows=[run(label,body,opt,lto)for label,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    controls=[('wrong-clamp','value >= 100','value >= 90'),('wrong-decrement','(u32)value - 1','(u32)value - 0'),('wrong-model-resource','model.resource = 0xA3','model.resource = 0xA4'),('wrong-model-height','32.0f : 79.0f','31.0f : 79.0f'),('stale-viewport','glyph.y = D_800D2458','glyph.y = initialViewport'),('live-LUT','table.digits[digits[index]]','D_800AA8B4.digits[digits[index]]'),('wrong-transform-length','&transform, 20','&transform, 16'),('one-digit-only','index < 2','index < 1')]
    negatives=[]
    for label,old,new in controls:
        assert old in body;content=body.replace(old,new)
        if label=='stale-viewport':content=content.replace('NumberPopupState151BF340 initial;','NumberPopupState151BF340 initial;\n    u8 initialViewport = D_800D2458;')
        negatives.append(run(label,content,expected=42))
    bad=native/'bad-result.c';bad.write_bytes((PREFIX+'s32 func_151BF340(u8 slot,s32 owner){return 0;}\n').encode());q=subprocess.run(flags+['-fsyntax-only',str(bad)],cwd=p.R,capture_output=True,text=True);(native/'bad-result.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode and'conflicting types'in q.stderr
    report=dict(cases_per_profile=2*len(corpus),executions=8*len(corpus),profiles=rows,public_bytes=789,only_uninitialized_copied_padding_masked=True,max_masked_bytes=27,typed_layout_bytes=[24,88,88,40,20],direct_and_volatile_void_u8_s32_callback_separate_TU=True,strict_aliasing_trapping_UBSan=True,LTO_profile=True,rounding_modes=4,effective_semantic_controls=len(negatives),wrong_result_type_rejected=True,callback_live_descriptor_state_viewport_and_LUT_mutations=True,native_negative_table_indices_FP_flags_and_hardware_traps_not_claimed=True,providers_are_typed_contract_stubs_not_reconstructed_implementations=True,vectors_sha256=p.sha(vectors),owned_temp_root=str(runroot),source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in report.items()if k!='profiles'}),flush=True)
if __name__=='__main__':main()
