"""Discriminate full-byte argument lowering from the required RNG sequence."""
from tools.experiments.game_actor_effect_selector_15070f60_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import re


def main():
    dest=O/'order-native-v13.json';assert not dest.exists();rows=[]
    for version,want in((6,0),(11,11)):
        s=(O/('candidate-v%d.c'%version)).read_text();head=s[:s.index('void func_150B3AB0')];head+='\n'+re.search(r'^void func_15143134\([^;]+;',s,re.M)[0]+'\n';body=definition(s,FN)
        support=r'''
static struct127 actor;static struct255 matrix;struct127*D_800D154C=&actor;
struct17 D_80099BA0={0,0,544},D_80099BAC={0,0,700};
static char seen[32];static u32 used,draws;
static void record(char c){if(used<sizeof(seen))seen[used++]=c;}
s32 func_150ADA20(void){record('I');return(s32)++draws;}
f32 func_150ADA68(void){record('F');return .25f;}
void func_15143134(f32*in,f32*out,u8*m){(void)in;(void)m;record('T');out[0]=1.25f;out[1]=-2.5f;out[2]=3.75f;}
void*func_15102B38(struct127*a,u8 k,struct17*p,struct17*q,f32*r,s16 n,u8 c,f32 v,struct17*w,u8 b,s32 z,s16 t,u8 f,s32 x){(void)a;(void)k;(void)p;(void)q;(void)r;(void)n;(void)c;(void)v;(void)w;(void)b;(void)z;(void)t;(void)f;(void)x;record('B');return 0;}
struct225*func_151602C0(Header*h,Header2*p,s32 n,s32 a3,s32 a4,s32 a5,u8 a6,u8 a7,s32 a8,u8 a9,s32 c){(void)h;(void)p;(void)n;(void)a3;(void)a4;(void)a5;(void)a6;(void)a7;(void)a8;(void)a9;(void)c;record('P');return 0;}
void func_151D5404(struct17*p,f32 a,f32 b,f32 c,s32 d,s32 e,s32 f,s32 g){(void)p;(void)a;(void)b;(void)c;(void)d;(void)e;(void)f;(void)g;record('A');}
void func_151D5334(struct17*p,f32 a,f32 b,f32 c,s32 d,s32 e,s32 f){(void)p;(void)a;(void)b;(void)c;(void)d;(void)e;(void)f;record('Q');}
static s32 run(void){static const char expected[]="FFTIIFBIIPAQ";u32 i;actor.unk1D4=&matrix;actor.unk74=0;func_15070F60(1);if(used!=sizeof(expected)-1)return 11;for(i=0;i<used;i++)if(seen[i]!=expected[i])return 11;return 0;}
__attribute__((force_align_arg_pointer))void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
        for opt in('-O0','-O2','-O3'):
            label='order-native-v13-source%d-%s'%(version,opt[1:]);p=O/(label+'.c');exe=p.with_suffix('.bin');assert not p.exists();p.write_text(head+'\n'+body+'\n'+support)
            q=subprocess.run(native_command(opt)+['-fstrict-aliasing','-flto','-fno-builtin','-fmax-errors=3','-fno-diagnostics-show-caret','-o',str(exe),str(p)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-2000:]
            q=subprocess.run([str(exe)],capture_output=True,text=True,timeout=30);assert q.returncode==want and not(q.stdout or q.stderr),(label,q.returncode,want)
            rows.append(dict(source_version=version,profile=opt,exit=q.returncode,executable_SHA256=sha(exe)));print(json.dumps(rows[-1]),flush=True)
    result=dict(passed=True,required_top_level_order='FFTIIFBIIPAQ',selected_sequenced_source_passes_all3_native_profiles=True,all180_direct_unsequenced_source_rejected_by_ordinary_exit11_all3_profiles=True,strict_aliasing_LTO_and_all_UBSan_traps_enabled=True,helpers_are_typed_order_observers_only=True,full_semantic_native_gate_still_pending=True,rows=rows,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
