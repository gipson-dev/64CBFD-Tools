"""Exhaustive type-byte source behavior, actual SDK32 layout and wrong-code controls."""
from pathlib import Path
from tools.experiments import game_type_parameter_defaults_151216f8_packet as target_packet
import json,sys,subprocess,hashlib,itertools
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command
def main():
 target_packet.prepare()
 return check_source(target_packet.MANIFEST['selected_source'],O,target_packet.installed())

def check_source(source,O,installed):
 a,z=function_span(source,'func_151216F8');body='extern s32 D_800BE9F0;\n'+source[a:z]
 header='''#include <ultra64.h>
typedef struct{u32 type,global,flags,seed;}Case;
void func_151216F8(u8*);void setup(const Case*);u8*argument(void);u32 finish(void);
'''
 provider='''#include "native-type-defaults.h"
typedef struct{u8 p0[0x84];u32 flags;u8 p88[0x108];f32 value190;u8 p194[0xaa];u8 type;u8 p23f[0x545];f32 value784;u8 p788[0x214];f32 value99c;}Actor;
typedef char Layout[(sizeof(Actor)==0x9a0&&__builtin_offsetof(Actor,type)==0x23e&&__builtin_offsetof(Actor,value784)==0x784&&__builtin_offsetof(Actor,value99c)==0x99c)?1:-1];
s32 D_800BE9F0;static Actor actor,expected;static u32 oldGlobal;
__attribute__((noipa))void setup(const Case*c){u32 i;for(i=0;i<sizeof(actor);i++)((u8*)&actor)[i]=(u8)(i*29+c->seed*13+0x5a);
 actor.type=(u8)c->type;actor.flags=c->flags;D_800BE9F0=(s32)c->global;oldGlobal=c->global;
 for(i=0;i<sizeof(actor);i++)((u8*)&expected)[i]=((u8*)&actor)[i];
 switch(c->type){
 case 0:expected.value784=90.;expected.value190=25.;expected.value99c=0.;break;
 case 0x34:expected.value190=80.;expected.value784=350.;break;
 case 0x3b:if(c->global==0x41||c->global==0x3c){expected.value190=-12.;expected.value99c=-28.;expected.value784=106.;break;}goto other;
 case 2:case 0xa:case 0x13:expected.flags|=0x80;expected.value190=10.;expected.value784=135.;expected.value99c=0.;break;
 case 0x12:if(c->global==0x3c){expected.value190=10.;expected.value784=180.;expected.value99c=0.;break;}goto other;
 case 0xf:expected.value190=10.;expected.value784=480.;expected.value99c=0.;break;
 case 0x38:expected.value784=110.;expected.value190=5.;expected.value99c=0.;break;
 case 0x15:expected.value784=110.;expected.value190=25.;expected.value99c=0.;break;
 default:other:expected.value190=5.;expected.value784=75.;expected.value99c=0.;break;}}
__attribute__((noipa))u8*argument(void){return(u8*)&actor;}
__attribute__((noipa))u32 finish(void){u32 i;for(i=0;i<sizeof(actor);i++)if(((u8*)&actor)[i]!=((u8*)&expected)[i])return i+1;return(u32)D_800BE9F0!=oldGlobal;}
'''
 cases=[(t,g,f,(t*7+g+f)&255)for t,g,f in itertools.product(range(256),(0,0x3b,0x3c,0x3d,0x40,0x41,0x42,0x80000000,0xffffffff),(0,0x80,0x12345678,0xffffffff))]
 harness='#include "native-type-defaults.h"\nstatic const Case cases[]={'+','.join('{'+','.join(str(v)+'u'for v in row)+'}'for row in cases)+'};\n'+'''
static int run(void){u32 i;for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){setup(cases+i);func_151216F8(argument());if(finish())return 42;}return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){int result=run();__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
'''
 (O/'native-type-defaults.h').write_text(header);(O/'native-provider.c').write_text(provider);(O/'native-harness.c').write_text(harness)
 def run(label,text,opt,wanted):
  p=O/(label+'.c');p.write_text('#include "native-type-defaults.h"\n'+text+'\n');binary=O/label
  q=subprocess.run(native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(p),str(O/'native-provider.c'),str(O/'native-harness.c'),'-o',str(binary)],cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr
  q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode==wanted,(label,q.returncode);return dict(name=label,exit=q.returncode)
 profiles=[run('native-'+v[1:],body,v,0)for v in('-O0','-O2','-O3')]
 controls={'wrong-zero-type':body.replace('type != 0','type != 1'),'wrong-global':body.replace('D_800BE9F0 == 0x41','D_800BE9F0 == 0x40'),'wrong-flag':body.replace('|= 0x80','|= 0x40'),'wrong-value':body.replace('350.0f','349.0f'),'wrong-store-offset':body.replace('actor + 0x99C','actor + 0x998'),'wrong-type-width':body.replace('actor[0x23E]','*(u16 *)(actor + 0x23E)')}
 negatives=[]
 for label,text in controls.items():assert text!=body;negatives.append(run('control-'+label,text,'-O2',42))
 q=dict(cases_per_profile=len(cases),profiles=profiles,effective_controls=negatives,all_type_bytes=True,global_boundaries=9,flag_patterns=4,all2464_bytes_checked=True,global_unchanged=True,SDK32_layout=True,strict_aliasing_trapping_UBSan_LTO_types=True,source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=installed,matching_credit=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
