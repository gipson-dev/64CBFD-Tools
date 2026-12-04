"""Separate native32 target/driver TUs and a memcpy-only canonical provider."""
import json,struct
from tools.experiments import game_startup_motion_1500e8c0_match as p
from tools.tests import game_startup_motion_1500e8c0_reference as r
from tools.tests.test_game_projected_packet_draw import native_command
source=p.recover();a,b=p.function_span(source,p.FN);BODY=source[a:b];DECLS=source[source.index('/* The copy provider'):a]
BASE='''#include <ultra64.h>
extern s32 D_800B0E00[2],D_800902E8,D_800BE9F0;
#define D_800B0E04 (D_800B0E00[1])
extern f32 D_80096210,D_80096214,D_80096218,D_8009621C;
void *func_15195AA8(s32,s32,s32,s32,s32,s32,s32,s32);
u16 func_1000FA64(u16,s16,s16,s16,s32,u16,s16,s32,void*,s32,s32,s32);
void func_1000EF40(void);
void func_1500E8C0(void) __attribute__((noinline,noclone));
'''+DECLS
HARNESS=r'''
struct Case {u32 seed,mode,scene,initial[4],expected[80];};
static const struct Case cases[]={CASES};
static const u32 values[]={VALUES};
static const struct Case *current;static u32 calls;static u8 observed[80];
s32 D_800B0E00[2],D_800902E8,D_800BE9F0;f32 D_80096210,D_80096214,D_80096218,D_8009621C;
static void quit(u32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void assign(f32*p,u32 bits){__builtin_memcpy(p,&bits,4);}
static void service(u32 index){u32 i;f32 *p[4]={&D_80096210,&D_80096214,&D_80096218,&D_8009621C};
 if((current->mode&1)&&index<2){D_800B0E00[1]^=0x01010101;D_800902E8^=0x13570000;for(i=0;i<4;i++)assign(p[i],values[(current->seed+index+5*i+1)%12]);}
 if((current->mode&2)&&index==2)D_800BE9F0=current->scene==6?7:6;
}
void *func_15195AA8(s32 x,s32 y,s32 z,s32 a,s32 b,s32 mode,s32 d,s32 e){u32 index=calls++;
 if(index>1||x!=D_800B0E00[index]||y!=D_800902E8||z||a!=-1||b||mode!=(s32)index||d||e!=-6)quit(2);service(index);return (void*)0xdeadbeef;
}
void func_15189900(MotionEffectDescriptor15189900 *descriptor,u8 enabled){u32 i;
 if(calls++!=2||enabled!=1||((u32)descriptor&3))quit(3);__builtin_memcpy(observed,descriptor,80);
 for(i=0;i<80;i++)if(observed[i]!=current->expected[i])quit(4);service(2);
}
void func_1000EF40(void){}
u16 func_1000FA64(u16 id,s16 pos,s16 a,s16 b,s32 gain,u16 rate,s16 range,s32 callback,void*data,s32 x,s32 y,s32 z){
 if(calls++!=3||id!=0x61f||pos!=(D_800BE9F0==6?52:7)||a||b||gain!=12000||rate!=1000||range!=400||callback!=(s32)func_1000EF40||data||x||y!=72||z)quit(5);return 0xffff;
}
static void check(const struct Case*c,u32 indirect){u32 i;f32 *p[4]={&D_80096210,&D_80096214,&D_80096218,&D_8009621C};void(*volatile callback)(void)=func_1500E8C0;
 current=c;calls=0;D_800B0E00[0]=(s32)(0x80000000u+c->seed);D_800B0E00[1]=(s32)(0xffffffffu-c->seed);D_800902E8=(s32)(0x81012340u+4*c->seed);D_800BE9F0=(s32)c->scene;
 for(i=0;i<4;i++)assign(p[i],c->initial[i]);for(i=0;i<80;i++)observed[i]=0xa5;
 if(indirect)callback();else func_1500E8C0();if(calls!=4)quit(6);
}
__attribute__((force_align_arg_pointer)) void _start(void){u32 i,j,count=0;
 if(sizeof(void*)!=4||sizeof(StartupMotionFields1500E8C0)!=80||sizeof(MotionEffectDescriptor15189900)!=80||__builtin_offsetof(StartupMotionFields1500E8C0,field28)!=40||__builtin_offsetof(StartupMotionFields1500E8C0,field4C)!=76)quit(7);
 for(j=0;j<2;j++)for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){check(&cases[i],j);count++;}
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(&count),"d"(4):"memory");quit(0);
}
'''
literal=lambda items:'{'+','.join(hex(v)+'u'for v in items)+'}'
def main():
    rows=[]
    for c in r.cases():
        m=r.fixture(c);_,_,packet=r.reference(m,c);native=bytearray(packet)
        for off in(0,2,4,6,56,58,68,70):native[off:off+2]=packet[off:off+2][::-1]
        for off in(*range(8,56,4),60,64,72,76):native[off:off+4]=packet[off:off+4][::-1]
        rows.append('{'+','.join((str(c.seed),str(c.mutation),hex(r.U(c.scene))+'u',literal(r.read(m,r.COEFFICIENT+4*i)for i in range(4)),literal(native)))+'}')
    driver=HARNESS.replace('CASES',',\n'.join(rows)).replace('VALUES',','.join(hex(v)+'u'for v in r.VALUES))
    controls={'channel-mode':BODY.replace('0, 1, 0, -6','0, 0, 0, -6'),'preset-selector':BODY.replace('field4C = 2','field4C = 3'),'provider-flag':BODY.replace(' *)&preset, 1',' *)&preset, 0'),'wrong-position':BODY.replace('soundPosition = 52','soundPosition = 53'),'numeric-coefficient':BODY.replace('preset.field28 = D_80096210','preset.field28 = (f32)(s32)D_80096210'),'early-scene':BODY.replace('    s32 soundPosition;','    s32 soundPosition;\n    s32 scene = D_800BE9F0;').replace('if (D_800BE9F0 == 6)','if (scene == 6)')}
    assert all(value!=BODY for value in controls.values());runs=[]
    for label,body,opt,valid in[(x[1:],BODY,x,True)for x in('-O0','-O2','-O3')]+[('lto',BODY,'-O2',True)]+[(name,body,'-O2',False)for name,body in controls.items()]:
        target,main,exe=[p.O/('native-'+label+suffix)for suffix in('-target.c','-driver.c','.elf')];assert not exe.exists();target.write_text(BASE+body);main.write_text(BASE+driver)
        q=p.subprocess.run(native_command(opt)+(['-flto']if label=='lto'else[])+[str(target.relative_to(p.R)),str(main.relative_to(p.R)),'-o',str(exe.relative_to(p.R))],cwd=p.R,capture_output=True,text=True);(p.O/('native-'+label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,(label,q.stderr[-2000:])
        q=p.subprocess.run([str(exe)],capture_output=True)
        if valid:assert q.returncode==0 and q.stdout==struct.pack('<I',480),(label,q.returncode,q.stdout)
        else:assert q.returncode in range(1,8)and not q.stdout,(label,q.returncode,q.stdout)
        runs.append(dict(profile=label,exit=q.returncode));print(json.dumps(runs[-1]),flush=True)
    report=dict(function=p.FN,independent_cases=240,direct_and_volatile_void_callbacks=True,separate_TUs=True,positive_profiles=4,native_calls=1920,UBSan_trapping=True,effective_controls=6,complete_descriptor_bytes_and_call_arguments=True,provider_uses_memcpy_only=True,runs=runs,source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
