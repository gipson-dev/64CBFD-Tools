"""SDK32 separate typed caller/root, complete defined packet bytes and controls."""
from tools.tests.game_particle_request_1518ca80_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
BACKING=r'''
typedef struct {u8 before[16];EffectDescriptor1B9F30 value;u8 after[28];} NativeInput;
typedef struct {u8 before[16];u8 value[80];u8 after[32];} NativeOutput;
typedef struct {u8 before[4];void*value;u8 after[4];} NativeTexture;
typedef struct {u32 value;u8 after[12];} NativeMark;
extern NativeInput nativeInput;extern NativeOutput nativeOutput;
extern NativeTexture nativeTexture;extern NativeMark nativeMark;
#define D_8008CA4C (nativeTexture.value)
'''
HARNESS=r'''
#include "native-types-v25.h"
NativeInput nativeInput;NativeOutput nativeOutput;NativeTexture nativeTexture;NativeMark nativeMark;
typedef char layouts[sizeof(void*)==4&&sizeof(EffectDescriptor1B9F30)==52&&sizeof(EffectPacket1B9F30)==56&&sizeof(NativeInput)==96&&sizeof(NativeOutput)==128&&sizeof(NativeTexture)==12&&sizeof(NativeMark)==16&&__builtin_offsetof(EffectDescriptor1B9F30,alpha)==0x2e&&__builtin_offsetof(EffectPacket1B9F30,state)==0x34&&__builtin_offsetof(EffectPacket1B9F30,firstRGB)==0x2c&&__builtin_offsetof(EffectPacket1B9F30,secondRGB)==0x30?1:-1];
static u32 outcome,mutation,calls,args[5];static u8 packetSnapshot[56],beforePublic[252];
static void raw_copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static void put(void*p,u32 value){raw_copy(p,&value,4);}
static void read_all(void*ptr,u32 n){u8*p=ptr;s32 k;while(n){__asm__ volatile("int $0x80":"=a"(k):"0"(3),"b"(0),"c"(p),"d"(n):"memory");if(k<=0||(u32)k>n)__builtin_trap();p+=k;n-=k;}}
static void write_all(const void*ptr,u32 n){const u8*p=ptr;s32 k;while(n){__asm__ volatile("int $0x80":"=a"(k):"0"(4),"b"(1),"c"(p),"d"(n):"memory");if(k<=0||(u32)k>n)__builtin_trap();p+=k;n-=k;}}
static u32 decode(const u8*p){return ((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void encode(u8*p,u32 value){p[0]=value>>24;p[1]=value>>16;p[2]=value>>8;p[3]=value;}
static void flip(u8*p,u32 n){u32 i;for(i=0;i<n/2;i++){u8 v=p[i];p[i]=p[n-1-i];p[n-1-i]=v;}}
static void input_order(u8*p){u32 i;for(i=0;i<12;i+=4)flip(p+i,4);for(i=0xc;i<=0x10;i+=2)flip(p+i,2);for(i=0x16;i<=0x26;i+=2)flip(p+i,2);}
static void packet_order(u8*p){u32 i;for(i=0;i<12;i+=4)flip(p+i,4);for(i=0xc;i<=0x1a;i+=2)flip(p+i,2);for(i=0x20;i<=0x28;i+=2)flip(p+i,2);flip(p+0x34,2);}
static void mask_packet(u8*p){p[0x33]=p[0x36]=p[0x37]=0;}
static void snapshot(u8*p,u32 final){
 raw_copy(p,&nativeTexture,12);encode(p+4,(u32)nativeTexture.value);
 raw_copy(p+12,&nativeInput,96);input_order(p+12+16);
 raw_copy(p+108,&nativeOutput,128);if(final&&outcome){packet_order(p+108+32);mask_packet(p+108+32);}
 raw_copy(p+236,&nativeMark,16);encode(p+236,nativeMark.value);
}
__attribute__((noinline))u8*func_15167D84(void*opaque,s32 alternate,s32 extra,s8 marker,u8 mode,s32 owner){
 EffectPacket1B9F30*packet=opaque;
 calls++;args[0]=(u32)alternate;args[1]=(u32)extra;args[2]=(u32)(s32)marker;args[3]=mode;args[4]=(u32)owner;
 raw_copy(packetSnapshot,packet,56);packet_order(packetSnapshot);mask_packet(packetSnapshot);snapshot(beforePublic,0);
 nativeMark.value++;
 if(mutation&1){u32 i;nativeTexture.value=(void*)((u32)nativeTexture.value^0x11111111);nativeInput.value.position.x=9.5f;nativeInput.value.position.y=26.75f;nativeInput.value.position.z=44.0f;for(i=0;i<3;i++){nativeInput.value.firstRGB[i]^=0x55;nativeInput.value.secondRGB[i]^=0x55;}}
 if(outcome){raw_copy(nativeOutput.value+0x10,packet,56);nativeOutput.value[0x48]=(u8)marker;return nativeOutput.value;}
 return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){
 u32 c,i,h[4];u8 input[252],output[584];u8*returned;
 for(c=0;c<CASE_COUNT;c++){
  read_all(h,16);read_all(input,252);outcome=h[1];mutation=h[2];calls=0;
  if(mutation&2)__builtin_trap();
  raw_copy(&nativeTexture,input,12);nativeTexture.value=(void*)decode(input+4);
  raw_copy(&nativeInput,input+12,96);input_order((u8*)&nativeInput.value);
  raw_copy(&nativeOutput,input+108,128);raw_copy(&nativeMark,input+236,16);put(&nativeMark.value,decode(input+236));
  returned=invokeParticle(&nativeInput.value,(u8)h[0]);if(returned!=(outcome?nativeOutput.value:0))__builtin_trap();
  encode(output,calls);for(i=0;i<5;i++)encode(output+4+4*i,args[i]);
  raw_copy(output+24,packetSnapshot,56);raw_copy(output+80,beforePublic,252);snapshot(output+332,1);write_all(output,584);
 }
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");__builtin_unreachable();
}
'''
def prepare():
    cases=[c for c in corpus() if not c.stack_input and not c.invalid and not c.unmap and not c.mutation&2]
    selected=(O/'candidate-v40.c').read_text();start=selected.index('typedef EffectDescriptor1518CA80 EffectDescriptor1B9F30;')
    end=selected.index('/* Build the full copied packet',start);finish=selected.index('\nvoid func_1518CCA8',end)
    header='#include <ultra64.h>\n#include "effect_descriptor_1518ca80.h"\n'+selected[start:end].replace('extern void *D_8008CA4C;',BACKING)
    header+='u8 *func_1518CA80(EffectDescriptor1B9F30 *,u8);\nu8 *invokeParticle(EffectDescriptor1B9F30 *,u8);\n'
    root='#include "native-types-v25.h"\n'+selected[end:finish]
    caller='#include "native-types-v25.h"\n__attribute__((noinline))u8*invokeParticle(EffectDescriptor1B9F30*p,u8 mode){return func_1518CA80(p,mode);}\n'
    for name,text in {'native-types-v25.h':header,'native-root-v25.c':root,'native-caller-v25.c':caller,'native-harness-v25.c':HARNESS.replace('CASE_COUNT',str(len(cases)))}.items():
        p=O/name;assert not p.exists();p.write_text(text)
    inp=O/'native-input-v25.bin';exp=O/'native-expected-v25.bin';assert not inp.exists() and not exp.exists()
    with inp.open('wb') as f,exp.open('wb') as g:
        for c in cases:
            initial=Machine(streams()[0],c).initial;m,calls,packets,obs,value=reference(initial,c)
            assert len(public(initial,c))==252 and len(obs)==1 and len(packets[0])==56
            f.write(struct.pack('<4I',U(c.mode),int(c.outcome),c.mutation,c.seed));f.write(public(initial,c))
            payload=bytearray(packets[0])
            for i in PADDING:payload[i]=0
            final=bytearray(public(m,c))
            if c.outcome:
                for i in PADDING:final[addresses(c).index(OUTPUT+0x10+i)]=0
            g.write(struct.pack('>6I',1,*calls[0][1][1:]));g.write(payload);g.write(obs[0]);g.write(final)
    return O/'native-root-v25.c',cases
def compile_run(opt,label,root):
    exe=O/label;assert not exe.exists()
    cmd=native_command(opt)+['-flto','-fstrict-aliasing','-Wstrict-aliasing=2',str(root),str(O/'native-harness-v25.c'),str(O/'native-caller-v25.c'),'-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    output=O/(label+'-output.bin');assert not output.exists()
    with (O/'native-input-v25.bin').open('rb') as f,output.open('wb') as g:
        q=subprocess.run([str(exe)],cwd=R,stdin=f,stdout=g,stderr=subprocess.PIPE,timeout=30)
    (O/(label+'-stderr.log')).write_bytes(q.stderr)
    return q.returncode,output.read_bytes()==(O/'native-expected-v25.bin').read_bytes(),cmd
def main():
    dest=O/'native-v25.json';assert not dest.exists();root,cases=prepare();commands=[]
    for opt in ('-O0','-O2','-O3'):
        rc,equal,cmd=compile_run(opt,'native-v25-'+opt[1:],root)
        assert rc==0 and equal,(opt,rc,equal);commands.append(cmd);print(json.dumps(dict(profile=opt,cases=len(cases),passed=True)),flush=True)
    text=root.read_text();controls=[]
    changes={
        'float-selector':('useFloatPosition == 1','useFloatPosition == 2'),
        'color-scale':('>> 8','>> 7'),
        'fraction-Y-Z':('packet.fractionY =','packet.fractionZ ='),
        'packed-carry':('packet.packed + (s32)input->value1C','packet.packed | (s32)input->value1C'),
        'state':('packet.state = 1;','packet.state = 2;'),
        'factory-mode':('0, 0, -1, 255, 1','0, 0, -1, 254, 1'),
        'copied-value26':('packet.value28 = input->value26','packet.value28 = input->value24'),
        'full-return':('return func_15167D84(&packet,','return (u8 *)(u32)(u8)(u32)func_15167D84(&packet,')}
    for label,(a,b) in changes.items():
        assert a in text;changed=text.replace(a,b)
        if label=='fraction-Y-Z':
            changed=text.replace('packet.fractionY =','packet.fractionSwap =').replace('packet.fractionZ =','packet.fractionY =').replace('packet.fractionSwap =','packet.fractionZ =')
        p=O/('native-negative-v25-'+label+'.c');assert not p.exists();p.write_text(changed)
        rc,equal,_=compile_run('-O2','native-negative-v25-'+label,p);assert rc!=0 or not equal,(label,rc,equal);controls.append(label)
    result=dict(passed=True,cases_per_profile=len(cases),executions=len(cases)*3,profiles=['O0','O2','O3'],
        effective_compiled_controls=controls,actual_SDK32_input52_packet56_extents_and_offsets_qualified=True,
        separate_typed_root_and_caller_LTO_strict_aliasing_trapping_UBSan=True,
        all_defined_packet_bytes_all_public_bytes_and_observations_equal=True,
        only_packet_padding_33_36_37_masked_after_copy=True,uninitialized_padding_never_assigned_portable_values=True,
        finite_float_to_s32_domain_and_unsigned_wrap_packing_qualified=True,
        guest_only_invalid_unmapped_stack_input_and_incoming_home_mutations_excluded=True,
        full_nullable_pointer_return_compared_before_normalization=True,commands=commands,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='commands'}),flush=True)
if __name__=='__main__':main()
