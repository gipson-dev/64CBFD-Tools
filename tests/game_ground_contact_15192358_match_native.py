"""Streamed SDK32 native recovery check with a separate typed caller and LTO."""
from tools.tests.game_ground_contact_15192358_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
HARNESS=r'''
#include "native-types-v17.h"
typedef struct {u8 before[16];GroundContactEffect1BF090 effect;u8 after[16];} Storage;
Storage storage __attribute__((section(".public_effect"),aligned(4),used));
CONSTANT_STORAGE
typedef char abi[sizeof(void*)==4&&sizeof(f32)==4&&sizeof(s16)==2&&sizeof(struct17)==12&&sizeof(vertex)==12?1:-1];
typedef char layout[sizeof(GroundContactMotion1BF090)==0x28&&sizeof(GroundContactEffect1BF090)==0xd0&&sizeof(Storage)==0xf0&&__builtin_offsetof(GroundContactEffect1BF090,position)==0x40&&__builtin_offsetof(GroundContactEffect1BF090,motion)==0xa8&&__builtin_offsetof(GroundContactMotion1BF090,groundHeight)==0x10&&__builtin_offsetof(GroundContactMotion1BF090,preset)==0x26?1:-1];
void*memcpy(void*d,const void*s,__SIZE_TYPE__ n){u8*a=d;const u8*b=s;__SIZE_TYPE__ j;for(j=0;j<n;j++)a[j]=b[j];return d;}
static void read_all(void*ptr,u32 n){u8*p=ptr;s32 got;while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(3),"b"(0),"c"(p),"d"(n):"memory");if(got<=0||(u32)got>n)__builtin_trap();p+=got;n-=got;}}
static void write_all(const void*ptr,u32 n){const u8*p=ptr;s32 got;while(n){__asm__ volatile("int $0x80":"=a"(got):"0"(4),"b"(1),"c"(p),"d"(n):"memory");if(got<=0||(u32)got>n)__builtin_trap();p+=got;n-=got;}}
static u32 get(const void*p){u32 v;memcpy(&v,p,4);return v;}static void put(void*p,u32 v){memcpy(p,&v,4);}
static const u32 floats[]={FLOATS_TABLE},integers[]={INTEGER_TABLE};
static f32*const constants[]={CONSTANT_POINTERS};static const u32 offsets[]={0x40,0x44,0x48,0xa8,0xb8};
static u32 seed,mutation,ordinal,fc,ic;static u8 scratch[0xf0];
static void encode(u8*p,u32 v){u32 j;for(j=0;j<4;j++)p[j]=(u8)(v>>(24-8*j));}
static u32 decode(u8*p){return ((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void snapshot(void){u32 i;memcpy(scratch,&storage,sizeof(storage));for(i=0;i<5;i++)encode(scratch+16+offsets[i],get((u8*)&storage.effect+offsets[i]));for(i=0;i<8;i++){u8 t[4];encode(t,get(constants[i]));write_all(t,4);}write_all(scratch,sizeof(scratch));}
static void observe(u32 target,const u32*args,u32 n,const void*position,const void*velocity){u32 h[20],d[8]={0};u32 i;h[0]=target;h[1]=n;for(i=0;i<n;i++)h[2+i]=args[i];write_all(h,(n+2)*4);snapshot();
 if(position){d[0]=3;memcpy(d+1,position,12);}if(velocity){d[4]=3;memcpy(d+5,velocity,12);}write_all(d,sizeof(d));ordinal++;}
static void effect(void){u32 i;u8*p=(u8*)&storage.effect;if(mutation&1){static const u32 byteOff[]={1,12,43,206},k[]={1,3,5,7};for(i=0;i<4;i++)p[byteOff[i]]=(u8)(seed*17+k[i]*41+ordinal*13);for(i=0;i<5;i++)put(p+offsets[i],floats[(seed+ordinal+i)%11]);}
 if(mutation&2)for(i=0;i<8;i++)if(i!=3&&i!=4&&i!=5)put(constants[i],floats[(seed+ordinal+i)%11]);}
__attribute__((noinline))void func_151D9B8C(u8 preset,f32 scale,u8 mode,s32 input,struct17*position,s16 duration,u8 a,u8 b,u8 c,u8 channel,s32 context){u32 args[]={preset,get(&scale),mode,(u32)input,0xfeed007c,(u32)duration,a,b,c,channel,(u32)context};observe(0x151d9b8c,args,11,position,0);effect();}
__attribute__((noinline))f32 func_150ADA68(void){f32 v;u32 w=floats[(seed+fc++)%11];observe(0x150ada68,0,0,0,0);effect();put(&v,w);return v;}
__attribute__((noinline))s32 func_150ADA20(void){u32 v=integers[(seed+ic++)%11];observe(0x150ada20,0,0,0,0);effect();return (s32)v;}
__attribute__((noinline))void func_151436B4(f32 a,f32 b,f32 c,vertex*out){u32 i,args[]={get(&a),get(&b),get(&c),0xfeed0070};observe(0x151436b4,args,4,0,0);for(i=0;i<3;i++)put((u8*)out+4*i,floats[(seed+i+4)%11]);effect();}
__attribute__((noinline))u8*func_151DA6F8(void*position,void*velocity,f32 scale,s16 duration,u8 mode,f32 time,s32 selector,u8 opaque,f32 first,f32 second,u8 fade,u8 preset,s32 extra,s16 a,s16 b,s32 value,u8 channel,s32 context){u32 args[]={0xfeed007c,0xfeed0070,get(&scale),(u32)duration,mode,get(&time),(u32)selector,opaque,get(&first),get(&second),fade,preset,(u32)extra,(u32)a,(u32)b,(u32)value,channel,(u32)context};observe(0x151da6f8,args,18,position,velocity);effect();return (u8*)0xdeadbeef;}
__attribute__((force_align_arg_pointer))void _start(void){u32 c,i,h[2];for(c=0;c<CASE_COUNT;c++){read_all(h,8);seed=h[0];mutation=h[1];ordinal=fc=ic=0;
 for(i=0;i<8;i++){u8 t[4];read_all(t,4);put(constants[i],decode(t));}read_all(&storage,sizeof(storage));for(i=0;i<5;i++){u8*p=(u8*)&storage.effect+offsets[i];put(p,decode(p));}
 h[1]=(u32)invokeContact(&storage.effect,0xabcd1234);h[0]=0;write_all(h,8);snapshot();}
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");__builtin_unreachable();}
'''
def native_public(m,c):
    e=effect_address(c);return b''.join(bytes(m[SYMBOLS[n]+i] for i in range(4)) for n in CONSTANT_NAMES)+bytes(m[e+i] for i in range(-16,0xe0))
def prepare():
    cases=[c for c in corpus() if not c.alias and not c.mutation&4]
    if os.environ.get('CBFD_GROUND_CONTACT_LIVE') == '1':
        header='#include "game/ground_contact_effect.h"\ns32 invokeContact(GroundContactEffect1BF090 *,s32);\n'
        root=(R/'conker/src/game/ground_contact_effect.c').read_text()
    else:
        source=(O/'candidate-v10.c').read_text();start=source.index('typedef struct {\n    f32 scale;');end=source.index('/* End the effect')
        header='#include <ultra64.h>\n#include "structs.h"\n'+source[start:end]+'\ns32 func_15192358(GroundContactEffect1BF090 *,s32);\ns32 invokeContact(GroundContactEffect1BF090 *,s32);\n'
        root='#include "native-types-v17.h"\n'+source[end:source.index('\ns32 func_1519257C')]
    harness=HARNESS.replace('CONSTANT_STORAGE','\n'.join(f'f32 {n} __attribute__((section(".public_{n}"),aligned(4),used));' for n in CONSTANT_NAMES)).replace('CONSTANT_POINTERS',','.join('&'+n for n in CONSTANT_NAMES)).replace('FLOATS_TABLE',','.join(hex(v)+'U' for v in FLOATS)).replace('INTEGER_TABLE',','.join(hex(v)+'U' for v in INTEGERS)).replace('CASE_COUNT',str(len(cases)))
    files={'native-types-v17.h':header,'native-root-v17.c':root,'native-harness-v17.c':harness,'native-caller-v17.c':'#include "native-types-v17.h"\n__attribute__((noinline))s32 invokeContact(GroundContactEffect1BF090*p,s32 n){return func_15192358(p,n);}\n'}
    for n,s in files.items():p=O/n;assert not p.exists();p.write_text(s)
    inp=O/'native-input-v17.bin';exp=O/'native-expected-v17.bin';assert not inp.exists() and not exp.exists()
    with inp.open('wb') as f,exp.open('wb') as g:
        for c in cases:
            initial=fixture(c);m,calls,obs,value=reference(initial,c);f.write(struct.pack('<2I',c.seed,c.mutation));f.write(native_public(initial,c))
            for (t,args),(snapshot,pos,vel) in zip(calls,obs):
                g.write(struct.pack('<'+str(2+len(args))+'I',t,len(args),*args));view=dict(zip(addresses(c),snapshot));g.write(native_public(view,c))
                g.write(struct.pack('<8I',len(pos),*(pos or (0,0,0)),len(vel),*(vel or (0,0,0))))
            g.write(struct.pack('<2I',0,value));g.write(native_public(m,c))
    return O/'native-root-v17.c',cases
def compile_run(opt,label,root):
    exe=O/label;assert not exe.exists();cmd=native_command(opt)+['-flto','-fstrict-aliasing','-Wstrict-aliasing=2',str(root),str(O/'native-harness-v17.c'),str(O/'native-caller-v17.c'),f'-Wl,--section-start=.public_effect={EFFECT-16:#x}']+[f'-Wl,--section-start=.public_{n}={SYMBOLS[n]:#x}' for n in CONSTANT_NAMES]+['-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    out=O/(label+'-output.bin');assert not out.exists()
    with (O/'native-input-v17.bin').open('rb') as f,out.open('wb') as g:q=subprocess.run([str(exe)],cwd=R,stdin=f,stdout=g,stderr=subprocess.PIPE,timeout=30)
    (O/(label+'-stderr.log')).write_bytes(q.stderr)
    with out.open('rb') as a,(O/'native-expected-v17.bin').open('rb') as b:
        equal=True
        while True:
            x=a.read(65536);y=b.read(65536)
            if x!=y:equal=False;break
            if not x:break
    return q.returncode,equal,cmd
def main():
    dest=O/'native-v17.json';assert not dest.exists();root,cases=prepare();commands=[]
    for opt in('-O0','-O2','-O3'):
        rc,equal,cmd=compile_run(opt,'native-v17-'+opt[1:],root);assert rc==0 and equal,(opt,rc,equal);commands.append(cmd);print(json.dumps(dict(profile=opt,cases=len(cases),passed=True)),flush=True)
    text=root.read_text();controls=[]
    changes={'gate':(' < motion->groundHeight',' <= motion->groundHeight'),'unsigned-duration':('durationSample % 21U','durationSample % 20U'),'selector':('selectorSample % 7U + 5U','selectorSample % 6U + 5U'),
        'snapshot-height':('motion->groundHeight + 2.0f','motion->groundHeight + 1.0f'),'mode-field':('effect->mode','effect->channel'),'full-result':('return keep;','return keep + 0x100;')}
    for label,(a,b) in changes.items():
        assert a in text;p=O/('native-negative-v17-'+label+'.c');assert not p.exists();p.write_text(text.replace(a,b));rc,equal,_=compile_run('-O2','native-negative-v17-'+label,p);assert rc==0 and not equal,(label,rc,equal);controls.append(label)
    report=dict(passed=True,cases_per_profile=len(cases),native_executions=len(cases)*3,profiles=['O0','O2','O3'],effective_compiled_controls=controls,
        SDK32_separate_typed_caller_LTO_strict_aliasing_trapping_UBSan=True,actual_sdk_record_offsets_widths_and_pointers_checked=True,
        public_guard_bytes_provider_words_and_record_snapshots_equal=True,caller_home_alias_and_mutation_guest_only=True,
        comparison_streamed_in_64KiB_blocks=True,source_installed=os.environ.get("CBFD_GROUND_CONTACT_LIVE") == "1",matching_credit=0,commands=commands)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='commands'}),flush=True)
if __name__=='__main__':main()
