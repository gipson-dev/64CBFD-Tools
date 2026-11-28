"""Exact selected C, typed aliases and a visible, narrowly demoted return warning."""
from pathlib import Path
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_packet as target_packet
import hashlib,json,re,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_actor_matrix_extents_15184150_sequenced_reference as cases
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_match as objects
from tools.tests.test_game_projected_packet_draw import native_command

def main():
 target_packet.prepare()
 source=target_packet.MANIFEST['selected_source'];a,z=objects.function_span(source,objects.FN);body=source[a:z];rows=cases.corpus()
 view=re.search(r'typedef struct \{\s*u8 retained\[0x30\];[\s\S]*?\} ExtentPosition15184150;',source).group()
 header='''#include <ultra64.h>
#include "structs.h"
'''+view+'''
typedef struct {u32 actor,model,has,gate,count,alias,mutation,pattern;u32 initial[56],expected[56];s32 dimensions[9];u32 expectedModel,expectedGate,expectedBank,calls;}Case;
extern struct127 D_800CC2D0[26];extern struct124*D_800D1C90[187];extern u8 D_800C3E90;
s32 func_1502DB20(s32);s32 func_15184150(s32,f32*,f32*,f32*);void setup(const Case*);f32*output(u32);u32 finish(void);
'''
 provider='''#include "native-gate.h"
typedef char Layout[(sizeof(void*)==4&&sizeof(struct127)==812&&sizeof(struct124)==44&&sizeof(ExtentPosition15184150)==64&&__builtin_offsetof(struct127,xz_scale)==332&&__builtin_offsetof(struct127,y_scale)==336&&__builtin_offsetof(struct127,unk1D4)==468&&__builtin_offsetof(struct124,unk1A)==26)?1:-1];
struct127 D_800CC2D0[26];struct124*D_800D1C90[187];u8 D_800C3E90;
static struct127 wantedActors[26];static ExtentPosition15184150 banks[2][8],wantedBanks[2][8];static struct124 descriptors[3],wantedDescriptors[3];
static f32 outputs[3],wantedOutputs[3];static const Case*c;static u32 calls,error;
static f32 real(u32 n){union{u32 u;f32 f;}v;v.u=n;return v.f;}static u32 word(f32 f){union{u32 u;f32 f;}v;v.f=f;return v.u;}
static const u8 aliases[12][3]={{53,54,55},{53,53,53},{53,53,54},{0,1,2},{3,4,55},{4,54,3},{5,6,7},{29,30,31},{3,3,4},{8,9,10},{53,4,55},{1,53,54}};
static f32*cell(u32 n,u32 wanted){struct127*a=(wanted?wantedActors:D_800CC2D0)+c->actor;
 if(n<5){switch(n){case 0:return&a->x_position;case 1:return&a->y_position;case 2:return&a->z_position;case 3:return&a->xz_scale;default:return&a->y_scale;}}
 if(n<53){ExtentPosition15184150*r=&(wanted?wantedBanks:banks)[(n-5)/24][((n-5)%24)/3];switch((n-5)%3){case 0:return&r->x;case 1:return&r->y;default:return&r->z;}}
 return(wanted?wantedOutputs:outputs)+n-53;}
__attribute__((noipa))f32*output(u32 i){return cell(aliases[c->alias][i],0);}
__attribute__((noipa))void setup(const Case*next){u32 i,j;c=next;calls=error=0;
 for(i=0;i<sizeof(D_800CC2D0);i++)((u8*)D_800CC2D0)[i]=(u8)(i*29+c->actor*17+0x5a);
 for(i=0;i<sizeof(banks);i++)((u8*)banks)[i]=(u8)(i*13+c->pattern*19+0xa5);
 for(i=0;i<sizeof(descriptors);i++)((u8*)descriptors)[i]=(u8)(i*7+c->model*23+0x3c);
 for(i=0;i<3;i++){descriptors[i].unk1A=(s16)c->dimensions[i*3];descriptors[i].unk1C=(s16)c->dimensions[i*3+1];descriptors[i].unk1E=(s16)c->dimensions[i*3+2];}
 for(i=0;i<187;i++)D_800D1C90[i]=descriptors+i%2;
 D_800CC2D0[c->actor].id=(u8)c->model;D_800CC2D0[c->actor].unk1D4=c->has?(struct255*)banks[0]:(struct255*)0;D_800C3E90=(u8)c->gate;
 for(i=0;i<56;i++)*cell(i,0)=real(c->initial[i]);
 for(i=0;i<sizeof(D_800CC2D0);i++)((u8*)wantedActors)[i]=((u8*)D_800CC2D0)[i];
 for(i=0;i<sizeof(banks);i++)((u8*)wantedBanks)[i]=((u8*)banks)[i];
 for(i=0;i<sizeof(descriptors);i++)((u8*)wantedDescriptors)[i]=((u8*)descriptors)[i];
 for(i=0;i<3;i++)wantedOutputs[i]=outputs[i];for(j=0;j<56;j++)*cell(j,1)=real(c->expected[j]);
 wantedActors[c->actor].id=(u8)c->expectedModel;wantedActors[c->actor].unk1D4=c->expectedBank==0xffffffffu?(struct255*)0:(struct255*)banks[c->expectedBank];}
__attribute__((noipa))s32 func_1502DB20(s32 model){if(calls++||(u32)model!=c->model)error=1;
 if(c->mutation){static const u32 changed[5]={0xc1000000,0x41800000,0xc2000000,0xbf000000,0x3fc00000};u32 i,id=(c->model+1)%187;for(i=0;i<5;i++)*cell(i,0)=real(changed[i]);D_800CC2D0[c->actor].id=(u8)id;D_800CC2D0[c->actor].unk1D4=(struct255*)banks[1];D_800D1C90[id]=descriptors+2;D_800C3E90=7;}
 return(s32)c->count;}
__attribute__((noipa))u32 finish(void){u32 i;if(error||calls!=c->calls||D_800C3E90!=(u8)c->expectedGate)return 1;
 for(i=0;i<sizeof(D_800CC2D0);i++)if(((u8*)D_800CC2D0)[i]!=((u8*)wantedActors)[i])return 2;
 for(i=0;i<sizeof(banks);i++)if(((u8*)banks)[i]!=((u8*)wantedBanks)[i])return 3;
 for(i=0;i<sizeof(descriptors);i++)if(((u8*)descriptors)[i]!=((u8*)wantedDescriptors)[i])return 4;
 for(i=0;i<3;i++)if(word(outputs[i])!=word(wantedOutputs[i]))return 5;
 for(i=0;i<187;i++)if(D_800D1C90[i]!=(c->calls&&c->mutation&&i==c->expectedModel?descriptors+2:descriptors+i%2))return 6;
 return 0;}
'''
 values=[];fmt=lambda vs:','.join(str(cases.U(v))+'u'for v in vs)
 for c in rows:
  q=cases.expected(c);prefix=(c.actor,c.model,c.has,c.gate,c.count,c.alias,c.mutation,c.pattern)
  values.append('{'+fmt(prefix)+',{'+fmt(cases.initial(c))+'},{'+fmt(q['cells'])+'},{'+','.join(map(str,cases.dimensions(c)))+'},'+fmt((q['model'],q['gate'],q['bank'],q['calls']))+'}')
 harness='#include "native-gate.h"\nstatic const Case rows[]={'+','.join(values)+'};\n'+'''
static int run(void){u32 i,mxcsr=0x1f80;__asm__ volatile("ldmxcsr %0"::"m"(mxcsr));for(i=0;i<sizeof(rows)/sizeof(rows[0]);i++){setup(rows+i);(void)func_15184150((s32)rows[i].actor,output(0),output(1),output(2));if(finish())return 42;}return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){int result=run();__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
'''
 for name,text in(('native-gate.h',header),('native-provider.c',provider),('native-harness.c',harness)):(O/name).write_text(text)
 provider_objects={};warnings=[]
 def check(command,diagnostics,allow_return=False):
  q=subprocess.run(command,cwd=R,capture_output=True,text=True);text=q.stdout+q.stderr;(O/diagnostics).write_text(text);assert q.returncode==0,(command,text)
  found=[line for line in text.splitlines()if': warning:'in line];assert len(found)==(1 if allow_return else 0),text
  if allow_return:assert 'control reaches end of non-void function [-Wreturn-type]'in found[0],text;warnings.append(dict(log=diagnostics,warning=found[0],suppressed=False))
 def run(label,text,opt,wanted):
  path=O/(label+'.c');path.write_text('#include "native-gate.h"\n'+text+'\n');target=O/(label+'.o');binary=O/label;flags=native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch']
  check(flags+['-Wno-error=return-type','-c',str(path),'-o',str(target)],label+'-diagnostics.txt',True)
  if opt not in provider_objects:
   parts=[]
   for stem in ('native-provider','native-harness'):
    obj=O/(stem+opt+'.o');check(flags+['-c',str(O/(stem+'.c')),'-o',str(obj)],stem+opt+'-diagnostics.txt');parts.append(obj)
   provider_objects[opt]=parts
  check(flags+[str(target),*map(str,provider_objects[opt]),'-o',str(binary)],label+'-link-diagnostics.txt')
  q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode==wanted,(label,q.returncode);return dict(name=label,exit=q.returncode)
 profiles=[run('native-'+opt[1:],body,opt,0)for opt in('-O0','-O2','-O3')]
 controls={
 'inclusive-count':body.replace('i < count','i <= count'),
 'missing-y-negation':body.replace('if (dy < 0.0f) dy = -dy;','if (dy < 0.0f) dy = dy;'),
 'all-zero-fallback':body.replace('*x == 0.0f || *y == 0.0f || *z == 0.0f','*x == 0.0f && *y == 0.0f && *z == 0.0f'),
 'unsigned-width':body.replace('dx = (f32)D_800D1C90[actor->id]->unk1A;','dx = (f32)(u16)D_800D1C90[actor->id]->unk1A;'),
 'wrong-y-scale':body.replace('*y = actor->y_scale * dx;','*y = actor->xz_scale * dx;'),
 'cached-actor-coordinates':body.replace('    f32 dx, dy, dz;','    f32 dx, dy, dz;\n    f32 cachedX, cachedY, cachedZ;').replace('    for (i = 0;', '    cachedX = actor->x_position; cachedY = actor->y_position; cachedZ = actor->z_position;\n    for (i = 0;').replace('dx -= actor->x_position;','dx -= cachedX;').replace('dy -= actor->y_position;','dy -= cachedY;').replace('dz -= actor->z_position;','dz -= cachedZ;')}
 negatives=[]
 for label,text in controls.items():assert text!=body;negatives.append(run('control-'+label,text,'-O2',42))
 q=dict(cases_per_profile=len(rows),profiles=profiles,effective_controls=negatives,SDK32_layout=True,actor_bytes=26*812,position_record_bytes=2*8*64,descriptor_bytes=3*44,descriptor_pointer_entries=187,complete_public_objects_and_pointer_identities_checked=True,typed_alias_modes=12,model_IDs=187,counts=[-4,0,1,2,3,8],return_value_always_discarded=True,partial_nonvoid_return_warning_visible=True,warning_demotion_target_translation_unit_only=True,warning_records=warnings,provider_and_harness_strict_Werror=True,finite_defined_float_domain=True,strict_aliasing_trapping_UBSan_LTO=True,FP_hardware_exception_flags_claimed=False,source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()