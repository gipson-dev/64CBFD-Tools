"""Separate SDK32 units, typed records, all native public bytes and guest words.

The scan reads opcode bytes in object order. Fixtures therefore initialize the
Gfx command bytes in N64 order, then check the resulting words.w0 numerically
in native order and every other byte literally. This is an endian-aware C
qualification, not a claim of literal cross-endian memory or host-port parity.
"""
from pathlib import Path
from tools.experiments import game_state_command_update_150f5a54_packet as target_packet
from dataclasses import replace
import hashlib,json,math,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;from tools.tests import game_state_command_update_150f5a54_reference as g
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command
HARNESS=r'''
typedef struct {u8 retained00[0x24];u8 *container;u8 retained28[0x10];s32 state;u8 retained3C[0x20];} Node;
typedef struct {u8 retained00[0x84];u16 kind;u8 retained86[0x2D0-0x86];u8 *source;u8 retained2D4[0x32C-0x2D4];} Actor;
typedef struct {u8 retained00[8];f32 value;u8 retained0C[4];} Source;
typedef struct {Gfx *commands;u8 retained04[4];} Container;
typedef char layout[(sizeof(void*)==4&&sizeof(f32)==4&&sizeof(s32)==4&&sizeof(Gfx)==8&&sizeof(Node)==92&&sizeof(Actor)==812&&sizeof(Source)==16&&sizeof(Container)==8&&__builtin_offsetof(Node,state)==56&&__builtin_offsetof(Node,container)==36&&__builtin_offsetof(Actor,source)==720&&__builtin_offsetof(Actor,kind)==132)?1:-1];
static Node node;static Actor actor;static Source source;static Container container;static Gfx commands[32];
static u8 expected[1184];static const u32 lengths[5]={92,812,16,8,256};
static s32 (*callback)(u8 *,u8 *)=func_150F5A54;
static u8 *region(u32 i){switch(i){case 0:return(u8*)&node;case 1:return(u8*)&actor;case 2:return(u8*)&source;case 3:return(u8*)&container;default:return(u8*)commands;}}
static void putBig(u8 *p,u32 word){u32 j;for(j=0;j<4;j++)p[j]=(u8)(word>>(24-8*j));}
static int run(void){
 u32 k,i,j,n;static const u8 opcodes[6]={0,0x7F,0x80,0xF1,0xF3,0xFF};
 for(k=0;k<sizeof(rows)/sizeof(rows[0]);k++){
  const Row *r=&rows[k];u32 rm=r->rm==0?0:r->rm==1?3:r->rm==2?2:1;u32 mxcsr=0x1F80|(rm<<13);
  __asm__ volatile("ldmxcsr %0"::"m"(mxcsr):"memory");
  for(i=0;i<5;i++)for(j=0;j<lengths[i];j++)region(i)[j]=(u8)(j*29+r->seed*11+90);
  node.container=(u8*)&container;node.state=(s32)r->state;actor.kind=(u16)r->kind;actor.source=r->present?(u8*)&source:0;
  __builtin_memcpy(&source.value,&r->value,4);container.commands=commands;
  for(i=0;i<32;i++){putBig((u8*)&commands[i],((u32)opcodes[i%6]<<24)|0x00123400|i);putBig((u8*)&commands[i]+4,0xABCD0000|i);}
  putBig((u8*)&commands[r->first],0xF2123400|r->first);putBig((u8*)&commands[30],0xF2123400|30);
  n=0;for(i=0;i<5;i++)for(j=0;j<lengths[i];j++)expected[n++]=region(i)[j];
  {s32 state=(s32)r->afterState;__builtin_memcpy(expected+56,&state,4);}
  if(r->present)__builtin_memcpy(expected+928+8*r->first,&r->word,4);
  if(callback(r->present?(u8*)&node:0,(u8*)&actor)!=0)return 42;
  n=0;for(i=0;i<5;i++)for(j=0;j<lengths[i];j++)if(region(i)[j]!=expected[n++])return 42;
 }
 return 0;
}
void _start(void){int code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
def vectors():
 rows=[c for c in g.cases()if c.alias==0 and c.state in(0,1,2)and math.isfinite(g.floating(c.value))]
 # Include every unsigned halfword class and both signed zeros on the fixed path.
 rows += [g.Case(state=s,kind=k,value=v,first=k%24,seed=k,fcsr=rm)for s in(0,1,2)for k in(0,1,4,5,6,0xff,0x7fff,0x8000,0xfffe,0xffff)for v in(0,0x80000000)for rm in range(4)]
 truth=list(__import__('struct').unpack('>109I',(O/'original-function.bin').read_bytes()));values=[]
 for c in rows:
  initial=g.fixture(c);expected,calls,fcsr,trace=g.reference(initial,c);m=g.Oracle(truth,c,memory=initial).run();assert g.public(m.memory)==expected and m.fcsr==fcsr and not m.calls
  state=g.read(expected,g.NODE+56);word=g.read(expected,g.COMMANDS+8*c.first);values.append((c.state,c.kind,c.value,int(c.present),c.first,c.seed,c.fcsr&3,state,word))
 text='typedef struct {u32 state,kind,value,present,first,seed,rm,afterState,word;} Row;\nstatic const Row rows[]={'+','.join('{'+','.join(f'0x{g.U(v):X}u'for v in row)+'}'for row in values)+'};\n'
 (O/'native-vectors.h').write_text(text);return len(rows)
def command(opt):
 # GCC diagnoses the retained undefined factor outside states 0/1/2. These
 # native fixtures test only those defined states; keep the production body
 # intact and scope this diagnostic setting to the native test compilation.
 return native_command(opt)+['-fstrict-aliasing','-fno-inline','-flto','-Werror=lto-type-mismatch','-frounding-math','-Wno-maybe-uninitialized']
def main():
 target_packet.prepare()
 count=vectors();source=(O/'selected-source.c').read_text();a,z=function_span(source,'func_150F5A54');body=source[a:z]
 header='#include <ultra64.h>\ns32 func_150F5A54(u8 *, u8 *);\n';(O/'native-types.h').write_text(header);(O/'native-harness.c').write_text('#include "native-types.h"\n#include "native-vectors.h"\n'+HARNESS)
 controls={'wrong-source-gate':body.replace('source == NULL','source != NULL'),'wrong-initial-state':body.replace('*(s32 *)(node + 0x38) = 1','*(s32 *)(node + 0x38) = 2'),'wrong-complete-state':body.replace('*(s32 *)(node + 0x38) = 2','*(s32 *)(node + 0x38) = 1'),'wrong-type':body.replace('== 5','== 4'),'wrong-threshold':body.replace('84.0f','83.0f'),'wrong-direction':body.replace('factor = 1.0f - factor','factor = factor - 1.0f'),'wrong-coordinate-scale':body.replace('58.0f * factor','57.0f * factor'),'wrong-fixed-coordinate':body.replace('coordinate = 2','coordinate = 3'),'second-opcode':body.replace('remaining = 1','remaining = 2'),'wrong-mask':body.replace('coordinate & 0xFFF','coordinate & 0xF')}
 profiles=[];negative=[]
 for label,text,opt in [('O0',body,'-O0'),('O2',body,'-O2'),('O3',body,'-O3')]+[(k,v,'-O2')for k,v in controls.items()]:
  if label in controls:assert text!=body,label
  path=O/('native-'+label+'.c');path.write_text('#include "native-types.h"\n'+text+'\n');exe=O/('native-'+label)
  q=subprocess.run(command(opt)+[str(path),str(O/'native-harness.c'),'-o',str(exe)],capture_output=True,text=True,cwd=R);(O/('native-'+label+'-build.txt')).write_text(q.stdout+q.stderr)
  assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr)
  q=subprocess.run([str(exe)],capture_output=True,timeout=30);assert q.returncode==(42 if label in controls else 0),(label,q.returncode)
  (negative if label in controls else profiles).append(dict(label=label,exit=q.returncode));print(json.dumps(dict(profile=label,exit=q.returncode)),flush=True)
 report=dict(cases_per_profile=count,profiles=profiles,effective_controls=negative,SDK32_layout=True,real_typed_record_subobjects=True,record_bytes=92,actor_bytes=812,separate_translation_units=True,strict_aliasing_trapping_UBSan_LTO_types=True,original_guest_checked_vectors=True,complete_native_public_bytes_per_case=1184,all_native_public_bytes_compared_without_hashing=True,native_opcode_bytes_in_object_order_and_final_word_in_host_order=True,literal_cross_endian_memory_parity_claimed=False,all_four_SSE_rounding_modes=True,native_state_domain=[0,1,2],native_nonfinite_and_partial_aliases_excluded=True,uninitialized_factor_diagnostic_disabled_only_in_native_fixture=True,production_profile_unchanged=True,source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
