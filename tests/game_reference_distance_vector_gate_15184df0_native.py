"""SDK32 native finite conversion/FP checks with independent Python byte patches."""
from pathlib import Path
from tools.experiments import game_reference_distance_vector_gate_15184df0_packet as target_packet
import hashlib,json,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_reference_distance_vector_gate_15184df0_reference as cases
from tools.experiments import game_reference_distance_vector_gate_15184df0_match as objects
from tools.tests.test_game_projected_packet_draw import native_command
def main():
 target_packet.prepare()
 source=target_packet.MANIFEST['selected_source'];a,z=objects.function_span(source,objects.FN);body=source[a:z];rows=cases.corpus()
 header='''#include <ultra64.h>
#include "structs.h"
typedef struct{u32 actor,record,alias,mutation,distance;u32 initial[12],vector[3],expected[12],arguments[3],answer,calls;}Case;
extern struct127 D_800CC2D0[26];extern struct108*D_800DBFF0;extern f32 D_800A7378,D_800D3688,D_800D368C;
s32 func_150AD9A0(s32,s32,s32);s32 func_15184150(s32,f32*,f32*,f32*);
s32 func_15184DF0(s32,s32,f32*,f32*,f32*);void setup(const Case*);f32*output(u32);u32 finish(s32);
'''
 provider='''#include "native-gate.h"
typedef char Layout[(sizeof(void*)==4&&sizeof(struct127)==0x32c&&sizeof(struct108)==0x9a0&&__builtin_offsetof(struct127,x_position)==0x14&&__builtin_offsetof(struct108,unk2F8)==0x2f8)?1:-1];
struct127 D_800CC2D0[26];static struct127 wantedActors[26];static struct108 records[3],wantedRecords[3];struct108*D_800DBFF0;
f32 D_800A7378,D_800D3688,D_800D368C;static f32 outputs[3],wantedOutputs[3],wantedScale,wantedNear,wantedFar;
static const Case*c;static u32 calls,error;
static f32 real(u32 v){union{u32 u;f32 f;}b;b.u=v;return b.f;}
static u32 word(f32 v){union{u32 u;f32 f;}b;b.f=v;return b.u;}
static f32*cell(u32 i,u32 expected){struct127*a=expected?wantedActors:D_800CC2D0;struct108*r=expected?wantedRecords:records;
 switch(i){case 0:return &a[c->actor].x_position;case 1:return &a[c->actor].y_position;case 2:return &a[c->actor].z_position;
 case 3:return &r[c->record].unk2F8;case 4:return &r[c->record].unk2FC;case 5:return &r[c->record].unk300;
 case 9:return expected?&wantedScale:&D_800A7378;case 10:return expected?&wantedNear:&D_800D3688;case 11:return expected?&wantedFar:&D_800D368C;default:return(expected?wantedOutputs:outputs)+i-6;}}
static const u8 aliases[10][3]={{6,7,8},{6,6,6},{6,6,7},{9,7,8},{10,11,8},{0,1,2},{3,4,5},{6,9,10},{11,11,10},{3,3,9}};
__attribute__((noipa))f32*output(u32 i){return cell(aliases[c->alias][i],0);}
__attribute__((noipa))void setup(const Case*next){u32 i;u8*a=(u8*)D_800CC2D0,*r=(u8*)records;c=next;calls=error=0;D_800DBFF0=records;
 for(i=0;i<sizeof(D_800CC2D0);i++)a[i]=(u8)(i*29+c->actor*17+0x5a);for(i=0;i<sizeof(records);i++)r[i]=(u8)(i*13+c->record*19+0xa5);
 for(i=0;i<12;i++)*cell(i,0)=real(c->initial[i]);for(i=0;i<sizeof(D_800CC2D0);i++)((u8*)wantedActors)[i]=a[i];for(i=0;i<sizeof(records);i++)((u8*)wantedRecords)[i]=r[i];
 for(i=0;i<12;i++)*cell(i,1)=real(c->expected[i]);}
__attribute__((noipa))s32 func_150AD9A0(s32 x,s32 y,s32 z){u32 i;if(calls++||(u32)x!=c->arguments[0]||(u32)y!=c->arguments[1]||(u32)z!=c->arguments[2])error=1;
 if(c->mutation){static const u32 values[9]={0x42000000,0xc2800000,0x43000000,0xc1000000,0x41800000,0xc2000000,0x3fc00000,0x40500000,0xc1880000};
 for(i=0;i<6;i++)*cell(i,0)=real(values[i]);for(i=0;i<3;i++)*cell(9+i,0)=real(values[6+i]);D_800DBFF0=records+1;}return(s32)c->distance;}
__attribute__((noipa))s32 func_15184150(s32 actor,f32*x,f32*y,f32*z){if(calls++!=1||actor!=(s32)c->actor||x!=output(0)||y!=output(1)||z!=output(2))error=2;
 if(c->mutation){D_800A7378=-.5f;D_800D3688=11.25f;D_800D368C=-9.5f;}*x=real(c->vector[0]);*y=real(c->vector[1]);*z=real(c->vector[2]);return(s32)0x87654321u;}
__attribute__((noipa))u32 finish(s32 result){u32 i;if(error||calls!=c->calls||(u32)result!=c->answer||D_800DBFF0!=records+(c->mutation?1:0))return 1;
 for(i=0;i<sizeof(D_800CC2D0);i++)if(((u8*)D_800CC2D0)[i]!=((u8*)wantedActors)[i])return 2;for(i=0;i<sizeof(records);i++)if(((u8*)records)[i]!=((u8*)wantedRecords)[i])return 3;
 for(i=0;i<3;i++)if(word(outputs[i])!=word(wantedOutputs[i]))return 4;if(word(D_800A7378)!=word(wantedScale)||word(D_800D3688)!=word(wantedNear)||word(D_800D368C)!=word(wantedFar))return 5;return 0;}
'''
 values=[]
 for c in rows:
  patch,args,answer,count=cases.expected(c);nums=(c.actor,c.record,c.alias,c.mutation,c.distance);fmt=lambda vs:','.join(str(v&0xffffffff)+'u'for v in vs)
  values.append('{'+fmt(nums)+',{'+fmt(cases.initial(c))+'},{'+fmt(cases.OUTPUTS[c.vector])+'},{'+fmt(patch)+'},{'+fmt(args)+'},'+fmt((answer,count))+'}')
 harness='#include "native-gate.h"\nstatic const Case cases[]={'+','.join(values)+'};\n'+'''
static int run(void){u32 i,mxcsr=0x1f80;__asm__ volatile("ldmxcsr %0"::"m"(mxcsr));for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){setup(cases+i);if(finish(func_15184DF0((s32)cases[i].actor,(s32)cases[i].record,output(0),output(1),output(2))))return 42;}return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){int result=run();__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
'''
 for name,text in(('native-gate.h',header),('native-provider.c',provider),('native-harness.c',harness)):(O/name).write_text(text)
 def run(label,text,opt,wanted):
  path=O/(label+'.c');path.write_text('#include "native-gate.h"\n'+text+'\n');binary=O/label;q=subprocess.run(native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(path),str(O/'native-provider.c'),str(O/'native-harness.c'),'-o',str(binary)],cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr
  q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode==wanted,(label,q.returncode);return dict(name=label,exit=q.returncode)
 profiles=[run('native-'+opt[1:],body,opt,0)for opt in('-O0','-O2','-O3')]
 controls={'cutoff-equality':body.replace('distance >= 2001','distance >= 2000'),'uncached-coefficient':body.replace('*y *= scale;','*y *= D_800A7378;'),'cast-before-subtract':body.replace('(s32)(actorX - D_800DBFF0[recordIndex].unk2F8)','(s32)actorX - (s32)D_800DBFF0[recordIndex].unk2F8'),'wrong-record-field':body.replace('.unk2F8','.unk2FC'),'all-zero-only':body.replace(' || ',' && '),'lost-distance':body.replace('return distance;','return 1;')};negatives=[]
 for label,text in controls.items():assert text!=body;negatives.append(run('control-'+label,text,'-O2',42))
 q=dict(cases_per_profile=len(rows),profiles=profiles,effective_controls=negatives,SDK32_layout=True,actor_bytes=26*812,record_bytes=3*2464,complete_public_bytes_checked=True,typed_float_alias_modes=10,provider_mutations=2,coefficient_cached_across_aliasing_stores=True,signed_cutoff_boundaries=list(cases.DISTANCES),finite_defined_conversion_domain=True,round_to_nearest_masked_SSE_exceptions=True,strict_aliasing_trapping_UBSan_LTO_types=True,FP_hardware_exception_flags_claimed=False,source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0);(O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
