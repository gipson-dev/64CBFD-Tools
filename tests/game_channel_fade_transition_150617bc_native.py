"""Actual C/native32 byte reference, callback mutation lifetime and controls."""
from pathlib import Path
from tools.experiments import game_channel_fade_transition_150617bc_packet as target_packet
import hashlib,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command
HEAD=r'''
#include <ultra64.h>
#include "structs.h"
#include "actor_commands.h"
extern s32 D_80082FA0;
void func_150617BC(struct127*);
void func_15060F28(struct127*,s32);
typedef struct {u32 active,mask,level,current,target,step,mode,gate,mutation;s32 count;} Case;
void setup(struct127*,u8*,const Case*);
void reference(u8*,const Case*);
u32 provider_error(void);
typedef char ABI[(sizeof(void*)==4&&sizeof(struct127)==0x32C&&
 __builtin_offsetof(struct127,interaction_state)==0&&__builtin_offsetof(struct127,unk7)==7&&
 __builtin_offsetof(struct127,unk8)==8&&__builtin_offsetof(struct127,unk9)==9&&
 __builtin_offsetof(struct127,unkA)==10&&__builtin_offsetof(struct127,unkB)==11&&
 __builtin_offsetof(struct127,unkE)==14&&sizeof(ActorCommandGates)==4)?1:-1];
'''
PROVIDER=r'''
#include "native-fades.h"
s32 D_80082FA0;ActorCommandGates D_800DBFF4;
static struct127 *owner;static const Case *current;static u8 *wanted;
static u32 error,calls,expected_call;
__attribute__((noipa)) void reference(u8*b,const Case*c){s32 i,v;u32 cur,target,step;
 if(!c->active)return;
 for(i=0;i<=c->count;i++){
  v=b[11+(u32)i];
  if(c->mask&(1u<<(u32)i)){if(v){v=c->gate?0:(v<50?0:v-50);b[11+(u32)i]=(u8)v;}}
  else if(v<255){v=c->gate?255:(v>205?255:v+50);b[11+(u32)i]=(u8)v;}
 }
 if(b[10]){
  cur=b[7];target=b[8];step=b[9];
  if(cur<target)b[7]=(u8)(step>target-cur?target:cur+step);
  else if(cur>target)b[7]=(u8)(step>cur-target?target:cur-step);
  if(b[7]==b[8]){
   if(b[10]==6)expected_call=1;else if(b[10]==5)expected_call=2;else b[10]=0;
  }
 }
}
__attribute__((noipa)) void setup(struct127*p,u8*expected,const Case*c){u32 i;
 owner=p;current=c;wanted=expected;error=calls=expected_call=0;D_80082FA0=c->count;
 for(i=0;i<4;i++)D_800DBFF4.bytes[i]=(u8)c->gate;
}
__attribute__((noipa)) void func_15060F28(struct127*p,s32 mode){u32 i;
 if(p!=owner||mode!=(s32)expected_call||calls++)error=1;
 for(i=0;i<sizeof(struct127);i++)if(((u8*)p)[i]!=wanted[i])error=1;
 if(current->mutation&1){p->unk7=0xA3;p->unk8=0x51;p->unkA=0xC7;wanted[7]=0xA3;wanted[8]=0x51;wanted[10]=0xC7;}
 if(current->mutation&2){p->interaction_state=0;p->unkB^=0x5A;((s32*)(void*)wanted)[0]=0;wanted[11]^=0x5A;D_80082FA0=-1;D_800DBFF4.word=0xA5B6C7D8;}
}
__attribute__((noipa)) u32 provider_error(void){u32 i,changed=calls&&(current->mutation&2);
 if(D_80082FA0!=(changed?-1:current->count))error=1;
 if(changed){if(D_800DBFF4.word!=0xA5B6C7D8u)error=1;}
 else for(i=0;i<4;i++)if(D_800DBFF4.bytes[i]!=(u8)current->gate)error=1;
 return error||calls!=(expected_call!=0);}
'''
HARNESS=r'''
#include "native-fades.h"
static struct127 actor;static union{u32 align;u8 bytes[sizeof(struct127)];} expected;
static u32 ordinal;
static void report(u32 a,u32 b,u32 c,u32 d){u32 x[4]={a,b,c,d};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(x),"d"(16):"memory");}
static u32 check(Case*c){u32 i;u8 *b=(u8*)&actor;
 for(i=0;i<sizeof(actor);i++)b[i]=(u8)(i*17+c->level*7+c->mode);
 actor.interaction_state=(s32)c->active;actor.unk7=(u8)c->current;actor.unk8=(u8)c->target;actor.unk9=(u8)c->step;actor.unkA=(u8)c->mode;
 for(i=0;i<4;i++)b[11+i]=(u8)(c->level+i*53);actor.unkE.ub[1]=(u8)c->mask;
 for(i=0;i<sizeof(actor);i++)expected.bytes[i]=b[i];
 setup(&actor,expected.bytes,c);reference(expected.bytes,c);func_150617BC(&actor);ordinal++;
 if(provider_error()){report(ordinal,1,c->current,c->target);return 42;}
 for(i=0;i<sizeof(actor);i++)if(b[i]!=expected.bytes[i]){report(ordinal,2,i,b[i]);return 42;}
 return 0;}
static s32 run(void){Case c;u32 i,j,k,m,g,a,code;static const u32 edge[9]={0,1,7,8,49,50,205,254,255};
 for(i=0;i<sizeof(c);i++)((u8*)&c)[i]=0;c.active=1;c.count=3;c.mode=0;c.mask=0;
 for(i=0;i<(FULL_CORPUS?256u:8u);i++)for(j=0;j<(FULL_CORPUS?256u:8u);j++)for(m=0;m<2;m++){
  c.level=FULL_CORPUS?i:edge[i];c.gate=FULL_CORPUS?j:(j?255u:0u);c.mask=m?255:0;code=check(&c);if(code)return(s32)code;}
 c.gate=0;c.level=49;c.count=-1;
 for(i=0;i<(FULL_CORPUS?256u:9u);i++)for(j=0;j<(FULL_CORPUS?256u:9u);j++)for(k=0;k<4;k++){
  c.current=FULL_CORPUS?i:edge[i];c.target=FULL_CORPUS?j:edge[j];c.step=(u32[]){0,1,32,255}[k];c.mode=(u32[]){1,2,5,6}[k];c.mutation=k&3;code=check(&c);if(code)return(s32)code;}
 for(i=0;i<9;i++)for(j=0;j<9;j++)for(k=0;k<(FULL_CORPUS?256u:9u);k++)for(m=0;m<6;m++){
  c.current=edge[i];c.target=edge[j];c.step=FULL_CORPUS?k:edge[k];c.mode=(u32[]){0,1,4,5,6,255}[m];c.mutation=3;code=check(&c);if(code)return(s32)code;}
 for(i=0;i<256;i++)for(j=0;j<2;j++)for(k=0;k<5;k++)for(a=0;a<2;a++){
  c.active=a?0x80000000u:0;c.mask=i;c.gate=j?255:0;c.mode=i;c.level=i;c.current=i;c.target=255-i;c.step=i;c.count=(s32)k-1;c.mutation=3;code=check(&c);if(code)return(s32)code;}
 for(g=0;g<2;g++){c.active=1;c.count=g?(s32)0x80000000u:-1;c.current=0;c.target=255;c.step=255;c.mode=6;c.mutation=3;code=check(&c);if(code)return(s32)code;}
 report(ordinal,0,0,0);return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''

def main():
 target_packet.prepare()
 source=(O/'selected-source.c').read_text();a,z=function_span(source,'func_150617BC');body=source[a:z]
 (O/'native-fades.h').write_text(HEAD);(O/'native-provider.c').write_text(PROVIDER);(O/'native-harness.c').write_text(HARNESS)
 def run(label,text,opt,full,want):
  p=O/(label+'.c');p.write_text('#include "native-fades.h"\n'+text+'\n');binary=O/label
  cmd=native_command(opt)+['-fstrict-aliasing','-fno-ipa-icf','-flto','-Werror=lto-type-mismatch','-DFULL_CORPUS='+str(full),str(p),str(O/'native-provider.c'),str(O/'native-harness.c'),'-o',str(binary)]
  q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
  q=subprocess.run([str(binary)],capture_output=True,timeout=120);assert q.returncode==want,(label,q.returncode,q.stdout.hex(),q.stderr)
  values=[struct.unpack_from('<4I',q.stdout,i)for i in range(0,len(q.stdout),16)];assert values
  result=dict(name=label,exit=q.returncode,reports=values,negative_control=bool(want));print(json.dumps(result),flush=True);return result
 profiles=[run('native-'+opt[1:],body,opt,1,0)for opt in('-O0','-O2','-O3')]
 controls={'wrong-decrease':body.replace('level - 50','level - 51'), 'wrong-increase':body.replace('level + 50','level + 49'),
  'ignore-instant-gates':body.replace('D_800DBFF4.bytes[slot] == 0','1'), 'skip-last-slot':body.replace('slot <= D_80082FA0','slot < D_80082FA0'),
  'wrong-mask-stride':body.replace('mask <<= 1','mask <<= 2'), 'ignore-active':body.replace('actor->interaction_state != 0','1'),
  'wrong-completion-mode':body.replace('func_15060F28(actor, 1)','func_15060F28(actor, 2)'),
  'clear-after-helper':body.replace('func_15060F28(actor, 1);','{ func_15060F28(actor, 1); actor->unkA = 0; }'),
  'wrong-transition-step':body.replace('actor->unk9','actor->unk8'),
  'skip-lowest-channel':body.replace('if (level > 0)','if (level > 1)')}
 negatives=[]
 for name,text in controls.items():assert text!=body;negatives.append(run('control-'+name,text,'-O2',0,42))
 cases=profiles[0]['reports'][-1][0];assert all(p['reports']==profiles[0]['reports']for p in profiles)
 result=dict(cases_per_profile=cases,profiles=profiles,effective_controls=negatives,actual_SDK_layout_and_typed_void_callback=True,all_channel_and_gate_bytes=True,all_current_target_byte_pairs=True,all_transition_step_bytes_on_boundary_grid=True,all256_mode_and_mask_bytes=True,valid_gate_count_domain_only=True,negative_and_INT_MIN_count=True,callback_argument_order_and_post_call_mutations=True,separate_translation_units=True,strict_aliasing_trapping_UBSan_LTO_types=True,source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('profiles','effective_controls')}),flush=True);return result
if __name__=='__main__':main()
