"""SDK32 typed callback, exact four provider signatures and full defined public state."""
from tools.tests.game_sprite_draw_15169a48_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
PUBLIC=4380
BACKING=r'''
typedef struct {u32 value[512];} NativeModes;
typedef struct {u8 before[4];u32 value;u8 after[4];} NativeGlobal;
typedef struct {u8 before[16];SpriteDraw15169A48 value;u8 after[36];} NativeInput;
typedef struct {u8 before[16];Gfx value[254];} NativeOutput;
typedef struct {u32 value[4];u8 after[16];} NativeMark;
typedef struct {u8 before[16];structC1D70Source first;u8 gap[52];structC1D70Source second;u8 after[20];} NativeSources;
extern NativeModes nativeModes;extern NativeGlobal nativeGlobal;extern NativeInput nativeInput;
extern NativeOutput nativeOutput;extern NativeMark nativeMark;extern NativeSources nativeSources;
#define D_800D2C9C (nativeGlobal.value)
#define D_800A4AC8 (nativeModes.value)
'''
HARNESS=r'''
#include "native-types-v23.h"
NativeModes nativeModes;NativeGlobal nativeGlobal;NativeInput nativeInput;
NativeOutput nativeOutput;NativeMark nativeMark;NativeSources nativeSources;
typedef char layouts[sizeof(void*)==4&&sizeof(structC1D70Source)==12&&sizeof(SpriteDraw15169A48)==76&&
 sizeof(NativeInput)==128&&sizeof(NativeOutput)==2048&&sizeof(NativeSources)==112&&
 __builtin_offsetof(SpriteDraw15169A48,scaleX)==0x38&&__builtin_offsetof(SpriteDraw15169A48,red)==0x42&&
 __builtin_offsetof(SpriteDraw15169A48,flags)==0x49?1:-1];
static u32 seed,mutation,phase,calls,targets[4],args[4][12],dirtyValues[4];
static u8 observations[4][4380],written[254];static Gfx*lastCursor;static u8*sameDirty;
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static void zero(void*p,u32 n){u8*a=p;u32 i;for(i=0;i<n;i++)a[i]=0;}
static void read_all(void*ptr,u32 n){u8*p=ptr;s32 k;while(n){__asm__ volatile("int $0x80":"=a"(k):"0"(3),"b"(0),"c"(p),"d"(n):"memory");if(k<=0||(u32)k>n)__builtin_trap();p+=k;n-=k;}}
static void write_all(const void*ptr,u32 n){const u8*p=ptr;s32 k;while(n){__asm__ volatile("int $0x80":"=a"(k):"0"(4),"b"(1),"c"(p),"d"(n):"memory");if(k<=0||(u32)k>n)__builtin_trap();p+=k;n-=k;}}
static u32 decode(const u8*p){return (u32)p[0]<<24|(u32)p[1]<<16|(u32)p[2]<<8|p[3];}
static void encode(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static void flip(u8*p,u32 n){u32 i;for(i=0;i<n/2;i++){u8 v=p[i];p[i]=p[n-1-i];p[n-1-i]=v;}}
static void record_order(u8*p){u32 i;flip(p+0x10,4);flip(p+0x14,4);flip(p+0x26,2);flip(p+0x2c,4);flip(p+0x30,4);for(i=0x34;i<=0x3e;i+=2)flip(p+i,2);}
static void source_order(u8*p){flip(p,4);flip(p+6,2);flip(p+8,2);}
static u32 cursor_address(Gfx*p){u32 at=(u8*)p-(u8*)nativeOutput.value;if(at>sizeof(nativeOutput.value)||at%8)__builtin_trap();return 0x81200040+at;}
static u32 texture_address(structC1D70Source*p){if(p==&nativeSources.first)return 0x81400040;if(p==&nativeSources.second)return 0x81400080;__builtin_trap();}
static structC1D70Source*texture_pointer(u32 a){if(a==0x81400040)return &nativeSources.first;if(a==0x81400080)return &nativeSources.second;__builtin_trap();}
static u32 float_bits(f32 value){u32 bits;copy(&bits,&value,4);return bits;}
static void snapshot(u8*p){
 u32 i;copy(p,&nativeModes,2048);for(i=0;i<512;i++)flip(p+i*4,4);p+=2048;
 copy(p,&nativeGlobal,12);encode(p+4,nativeGlobal.value);p+=12;
 copy(p,&nativeInput,128);record_order(p+16);encode(p+16+0x10,texture_address(nativeInput.value.texture));encode(p+16+0x14,texture_address(nativeInput.value.source));p+=128;
 copy(p,&nativeOutput,2048);for(i=0;i<254;i++)if(written[i]){flip(p+16+i*8,4);flip(p+20+i*8,4);}p+=2048;
 copy(p,&nativeMark,32);for(i=0;i<4;i++)encode(p+i*4,nativeMark.value[i]);p+=32;
 copy(p,&nativeSources,112);source_order(p+16);source_order(p+80);
}
static void observe(u32 target,Gfx*cursor,u8*dirty){
 u32 i,at=(u8*)lastCursor-(u8*)nativeOutput.value,end=(u8*)cursor-(u8*)nativeOutput.value;
 cursor_address(cursor);if(end<at||end-at>16||(end-at)%8)__builtin_trap();for(i=at;i<end;i+=8)written[i/8]=1;
 if(calls>=4)__builtin_trap();targets[calls]=target;
 if(dirty){if(sameDirty&&sameDirty!=dirty)__builtin_trap();sameDirty=dirty;dirtyValues[calls]=*dirty;}else dirtyValues[calls]=0xffffffff;
 snapshot(observations[calls]);calls++;
}
static Gfx*effect(u32 target,Gfx*cursor,u8*dirty){
 u32 i,count=1+(seed+calls)%3,at=((u8*)cursor-(u8*)nativeOutput.value)/8;
 if(at+count>254)__builtin_trap();nativeMark.value[calls-1]=target^calls^seed;
 for(i=0;i<count;i++){cursor[i].words.w0=0xa1000000|(calls<<16)|i;cursor[i].words.w1=target+seed+i;written[at+i]=1;}
 if(dirty)*dirty=(u8[]){0,1,255}[(seed+calls)%3];
 if((mutation&1)&&target==0x1513f4e4){nativeInput.value.red^=0x55;nativeInput.value.green^=0x55;nativeInput.value.blue^=0x55;nativeInput.value.alpha^=0x55;nativeInput.value.flags^=0x21;}
 if((mutation&2)&&target==0x15094f70){nativeInput.value.flags^=0x3c;nativeInput.value.depthMode=2;nativeInput.value.renderMode+=3;nativeGlobal.value^=0xdead2ca0;}
 if((mutation&4)&&target==0x15142fbc){nativeInput.value.texture=&nativeSources.second;nativeInput.value.scaleX=-17;nativeInput.value.scaleY=23;
  nativeInput.value.x=-12.25f;nativeInput.value.y=-0.0f;nativeInput.value.phase=(s16)0x8001;nativeInput.value.textureOffsetX=-2;
  nativeInput.value.textureOffsetY=32767;nativeInput.value.sourceWidth=65535;nativeInput.value.sourceHeight=32768;}
 lastCursor=cursor+count;return lastCursor;
}
Gfx*func_1513F4E4(Gfx*cursor,u8 combiner,u8*dirty){
 u32 n=calls;args[n][0]=cursor_address(cursor);args[n][1]=combiner;args[n][2]=0x40000+phase-9;
 observe(0x1513f4e4,cursor,dirty);return effect(0x1513f4e4,cursor,dirty);
}
s32 func_15094F70(s32 output,structC1D70Source*source,s32 a,u8*b,s32 c,s32 d,s32 e,s32 f,s32 g){
 Gfx*cursor=(Gfx*)output;u32 n=calls;args[n][0]=cursor_address(cursor);args[n][1]=texture_address(source);args[n][2]=a;args[n][3]=(u32)b;
 args[n][4]=c;args[n][5]=d;args[n][6]=e;args[n][7]=f;args[n][8]=g;
 observe(0x15094f70,cursor,0);return (s32)effect(0x15094f70,cursor,0);
}
Gfx*func_15142FBC(Gfx*cursor,u32 mode,u32 blend,u8*dirty){
 u32 n=calls;args[n][0]=cursor_address(cursor);args[n][1]=mode;args[n][2]=blend;args[n][3]=0x40000+phase-9;
 observe(0x15142fbc,cursor,dirty);return effect(0x15142fbc,cursor,dirty);
}
Gfx*func_1509629C(Gfx*cursor,structC1D70Source*texture,f32 width,f32 height,f32 x,f32 y,s32 u,s32 v,s32 flags,s32 a,s32 b,s32 frame){
 u32 n=calls;args[n][0]=cursor_address(cursor);args[n][1]=texture_address(texture);args[n][2]=float_bits(width);args[n][3]=float_bits(height);
 args[n][4]=float_bits(x);args[n][5]=float_bits(y);args[n][6]=u;args[n][7]=v;args[n][8]=flags;args[n][9]=a;args[n][10]=b;args[n][11]=frame;
 observe(0x1509629c,cursor,0);return effect(0x1509629c,cursor,0);
}
__attribute__((force_align_arg_pointer))void _start(void){
 u32 k,i,j,h[4];u8 input[4380],output[22148];Gfx*returned;
 for(k=0;k<CASE_COUNT;k++){
  read_all(h,16);read_all(input,4380);seed=h[0];mutation=h[1];phase=h[2];calls=0;sameDirty=0;
  if(mutation&8)__builtin_trap();zero(args,sizeof(args));zero(written,sizeof(written));
  copy(&nativeModes,input,2048);for(i=0;i<512;i++)flip((u8*)&nativeModes+i*4,4);
  copy(&nativeGlobal,input+2048,12);nativeGlobal.value=decode(input+2052);
  copy(&nativeInput,input+2060,128);record_order((u8*)&nativeInput.value);
  nativeInput.value.texture=texture_pointer(decode(input+2060+16+0x10));nativeInput.value.source=texture_pointer(decode(input+2060+16+0x14));
  if(nativeInput.value.renderMode>=28)__builtin_trap();
  copy(&nativeOutput,input+2188,2048);copy(&nativeMark,input+4236,32);for(i=0;i<4;i++)nativeMark.value[i]=decode(input+4236+i*4);
  copy(&nativeSources,input+4268,112);source_order((u8*)&nativeSources.first);source_order((u8*)&nativeSources.second);
  lastCursor=nativeOutput.value;returned=invokeSprite(nativeOutput.value,&nativeInput.value,(s16)h[3]);
  if(returned!=lastCursor)__builtin_trap();encode(output,calls);encode(output+4,cursor_address(returned));j=8;
  for(i=0;i<calls;i++){u32 n;encode(output+j,targets[i]);j+=4;for(n=0;n<12;n++){encode(output+j,args[i][n]);j+=4;}
   encode(output+j,dirtyValues[i]);j+=4;copy(output+j,observations[i],4380);j+=4380;}
  snapshot(output+j);j+=4380;write_all(output,j);
 }
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");__builtin_unreachable();
}
'''
def prepare():
    cases=[replace(c,index=c.seed%25) for c in corpus() if not(c.stack_input or c.unmap or c.mutation&8)]
    cases += [Case(7,63,0,0,0,i) for i in (25,26,27)]
    selected=(O/'candidate-v21.c').read_text();start=selected.index('typedef struct {\n    u32 unk0;')
    end=selected.index('/* Set sprite render state',start)
    declaration = 'extern u32 D_800D2C9C, D_800A4AC8[];'
    backing = BACKING
    if 'D_800A4AC8[][2];' in selected[start:end]:
        declaration = 'extern u32 D_800D2C9C, D_800A4AC8[][2];'
        backing = BACKING.replace('value[512]', 'value[256][2]')
    assert selected[start:end].count(declaration) == 1
    header='#include <ultra64.h>\n'+selected[start:end].replace(declaration,backing)
    header+='Gfx *func_15169A48(Gfx *,void *,s16);\nGfx *invokeSprite(Gfx *,void *,s16);\n'
    root='#include "native-types-v23.h"\n'+selected[end:]
    caller='#include "native-types-v23.h"\n__attribute__((noinline))Gfx*invokeSprite(Gfx*p,void*r,s16 v){Gfx*(*callback)(Gfx*,void*,s16)=func_15169A48;return callback(p,r,v);}\n'
    for name,text in {'native-types-v23.h':header,'native-root-v23.c':root,'native-caller-v23.c':caller,'native-harness-v23.c':HARNESS.replace('CASE_COUNT',str(len(cases)))}.items():
        p=O/name;assert not p.exists();p.write_text(text)
    inp=O/'native-input-v23.bin';exp=O/'native-expected-v23.bin';assert not inp.exists() and not exp.exists()
    with inp.open('wb') as f,exp.open('wb') as g:
        for c in cases:
            initial=fixture(c);m,calls,obs,value=reference(initial,c)
            assert len(public(initial,c))==PUBLIC and len(obs)==len(calls)
            f.write(struct.pack('<4I',c.seed,c.mutation,c.phase,U(c.view)));f.write(public(initial,c))
            g.write(struct.pack('>2I',len(calls),value))
            for (target,args),(target2,before,dirty) in zip(calls,obs):
                assert target==target2 and len(args)<=12
                g.write(struct.pack('>14I',target,*args,*([0]*(12-len(args))),0xffffffff if dirty is None else dirty));g.write(before)
            g.write(public(m,c))
    return O/'native-root-v23.c',cases
def compile_run(opt,label,root):
    exe=O/label;assert not exe.exists()
    cmd=native_command(opt)+['-flto','-fstrict-aliasing','-Wstrict-aliasing=2','-Werror=lto-type-mismatch',str(root),str(O/'native-harness-v23.c'),str(O/'native-caller-v23.c'),'-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0,q.stderr
    output=O/(label+'-output.bin');assert not output.exists()
    with (O/'native-input-v23.bin').open('rb') as f,output.open('wb') as g:
        q=subprocess.run([str(exe)],cwd=R,stdin=f,stdout=g,stderr=subprocess.PIPE,timeout=30)
    (O/(label+'-stderr.log')).write_bytes(q.stderr)
    return q.returncode,output.read_bytes()==(O/'native-expected-v23.bin').read_bytes(),cmd
def main():
    dest=O/'native-v23.json';assert not dest.exists();root,cases=prepare();commands=[]
    for opt in ('-O0','-O2','-O3'):
        rc,equal,cmd=compile_run(opt,'native-v23-'+opt[1:],root);assert rc==0 and equal,(opt,rc,equal)
        commands.append(cmd);print(json.dumps(dict(profile=opt,cases=len(cases),passed=True)),flush=True)
    text=root.read_text();controls=[]
    changes={
        'scale-gate':('state->scaleX == 0','state->scaleX != 0'),
        'primitive-color':('commands++, 1, 0,','commands++, 2, 0,'),
        'texture-offset':('>> 5 : 0','>> 6 : 0'),
        'draw-flags':('state->flags & 0x10','state->flags & 0x20'),
        'render-state':('0x2CA0','0x2CA1'),
        'unsigned-coordinate':('state->sourceWidth, state->sourceHeight','(s16)state->sourceWidth, state->sourceHeight'),
        'signed-phase':('state->phase >> 8','(u16)state->phase >> 8'),
        'full-return':('return func_1509629C(','return (Gfx *)(u32)(u8)(u32)func_1509629C(')}
    for label,(a,b) in changes.items():
        assert a in text;p=O/('native-negative-v23-'+label+'.c');assert not p.exists();p.write_text(text.replace(a,b))
        rc,equal,_=compile_run('-O2','native-negative-v23-'+label,p);assert rc!=0 or not equal,(label,rc,equal);controls.append(label)
    result=dict(passed=True,cases_per_profile=len(cases),executions=len(cases)*3,profiles=['O0','O2','O3'],
        effective_compiled_controls=controls,actual_SDK32_record76_source12_Gfx8_objects_qualified=True,
        exact_four_provider_signatures_and_separate_compatible_s16_callback_qualified=True,
        LTO_strict_aliasing_trapping_UBSan_and_type_mismatch_errors_enabled=True,
        complete_public_bytes_full_arguments_dirty_identity_and_full_cursor_equal=True,
        native_selected_table_indices_confined_to_initial_28_record_domain=True,
        all_float_payloads_copied_without_conversion_and_signed16_float_conversions_defined=True,
        guest_stack_input_unmapped_holes_and_incoming_home_mutations_excluded=True,
        numeric_private_dirty_address_canonicalized_after_pointer_identity_check=True,
        commands=commands,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='commands'}),flush=True)
if __name__=='__main__':main()
