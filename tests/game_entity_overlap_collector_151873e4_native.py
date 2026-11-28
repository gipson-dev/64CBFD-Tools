"""Actual SDK32 C, pointer arguments, full public objects and Python expectations."""
from pathlib import Path
from tools.experiments import game_entity_overlap_collector_151873e4_packet as target_packet
import hashlib,json,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_entity_overlap_collector_151873e4_reference as cases
from tools.experiments import game_entity_overlap_collector_151873e4_match as objects
from tools.tests.test_game_projected_packet_draw import native_command

def main():
 target_packet.prepare()
 source=target_packet.MANIFEST['selected_source'];a,z=objects.function_span(source,objects.FN);body=source[a:z];rows=cases.corpus()
 # Copy the selected declaration views, not an approximate native replacement.
 clip=source[source.index('typedef struct {\n    f32 x, y, z;'):source.index('} ClipVertex;')+len('} ClipVertex;')]
 entity=source[source.index('typedef struct {\n    u8 retained00[0x10];'):source.index('} OverlapEntity1B1600;')+len('} OverlapEntity1B1600;')]
 header='#include <ultra64.h>\n'+clip+'\n'+entity+'''\n
typedef struct {u32 a[13];s32 entity[2][16][6],patched[6];u32 bounds[4],context,copied,published,count,bank,calls,answer,n;s32 selected[16],indices[32];} Case;
extern s32 D_800DBEF0,D_800DBE3C,D_800D3690,D_800DF0E4,D_800DF0E8,D_800DF0EC,D_800DF0F0,D_800DF0F4;
extern OverlapEntity1B1600*D_800DBEF4;extern s16 D_800D37E0[32];
void func_1510F800(s32);void func_150A44F0(s32,s16*,s32);ClipVertex*func_150A5E44(s16*,ClipVertex*,f32[4][4],ClipVertex*);
s32 func_151873E4(s32,s32,s32,ClipVertex*,f32[4][4],ClipVertex*,s32);
void setup(const Case*);ClipVertex*output(void);ClipVertex*limit(void);f32(*matrix(void))[4];u32 finish(s32);
'''
 provider='''#include "native-gate.h"
typedef char Layout[(sizeof(void*)==4&&sizeof(ClipVertex)==20&&sizeof(OverlapEntity1B1600)==160&&__builtin_offsetof(OverlapEntity1B1600,x)==16&&__builtin_offsetof(OverlapEntity1B1600,z)==20&&__builtin_offsetof(OverlapEntity1B1600,flags)==79&&__builtin_offsetof(OverlapEntity1B1600,width)==80&&__builtin_offsetof(OverlapEntity1B1600,depth)==82&&__builtin_offsetof(OverlapEntity1B1600,disabled)==110)?1:-1];
s32 D_800DBEF0,D_800DBE3C,D_800D3690,D_800DF0E4,D_800DF0E8,D_800DF0EC,D_800DF0F0,D_800DF0F4;
OverlapEntity1B1600*D_800DBEF4;static OverlapEntity1B1600 entities[2][16],wantedEntities[2][16];
s16 D_800D37E0[32];static ClipVertex vertices[128],wantedVertices[128];static f32 matrices[2][4][4],wantedMatrices[2][4][4];static const Case*c;static u32 calls,error;
static void set(OverlapEntity1B1600*e,const s32*v){e->x=(s16)v[0];e->z=(s16)v[1];e->width=(u16)v[2];e->depth=(u16)v[3];e->flags=(u8)v[4];e->disabled=(u8)v[5];}
__attribute__((noipa))ClipVertex*output(void){return vertices+8;}
__attribute__((noipa))ClipVertex*limit(void){return vertices+c->a[11];}
__attribute__((noipa))f32(*matrix(void))[4]{return matrices[c->a[10]];}
__attribute__((noipa))void setup(const Case*next){u32 i,b;u8*p=(u8*)entities,*v=(u8*)vertices,*m=(u8*)matrices;c=next;calls=error=0;
 for(i=0;i<sizeof(entities);i++)p[i]=(u8)(i*29+c->a[12]+0x5a);for(b=0;b<2;b++)for(i=0;i<16;i++)set(&entities[b][i],c->entity[b][i]);
 for(i=0;i<sizeof(entities);i++)((u8*)wantedEntities)[i]=p[i];if(c->calls)set(&wantedEntities[c->a[7]][0],c->patched);
 if(c->calls==3&&(c->a[6]&4))wantedEntities[1-c->a[7]][1].z=-123;
 for(i=0;i<sizeof(vertices);i++)v[i]=(u8)(i*13+c->a[12]+0xa5);for(i=0;i<sizeof(vertices);i++)((u8*)wantedVertices)[i]=v[i];
 if(c->calls==3)for(i=0;i<20;i++)((u8*)(wantedVertices+8+(s32)c->a[8]))[i]=(u8)(c->a[12]+i*7+0xa0);
 for(i=0;i<sizeof(matrices);i++)m[i]=(u8)(i*11+c->a[12]+0x33);for(i=0;i<sizeof(matrices);i++)((u8*)wantedMatrices)[i]=m[i];
 if(c->calls==3&&(c->a[6]&2))for(i=0;i<4;i++)((u8*)wantedMatrices[c->a[10]])[i]=(u8)(0xa0+i);
 for(i=0;i<32;i++)D_800D37E0[i]=(s16)(0x5500+i+c->a[12]);D_800DBEF0=(s32)c->a[3];D_800DBEF4=entities[0];
 D_800DBE3C=(s32)(0x13570000u^c->a[12]);D_800D3690=(s32)(0x24680000u^c->a[12]);D_800DF0E4=(s32)(0x35790000u^c->a[12]);
 D_800DF0E8=(s32)(c->a[12]^0x11000000u);D_800DF0EC=(s32)(c->a[12]^0x11000004u);D_800DF0F0=(s32)(c->a[12]^0x11000008u);D_800DF0F4=(s32)(c->a[12]^0x1100000cu);}
__attribute__((noipa))void func_1510F800(s32 context){if(calls++||context!=2)error=1;D_800DBEF0=(s32)c->a[4];D_800DBEF4=entities[c->a[7]];set(&entities[c->a[7]][0],c->patched);if(c->a[6]&1)D_800DBE3C=(s32)(0xa1000000u^c->a[12]);}
__attribute__((noipa))void func_150A44F0(s32 n,s16*list,s32 mode){u32 i;if(calls++!=1||n!=(s32)c->n||list!=D_800D37E0||mode)error=2;for(i=0;i<c->n;i++)if(list[i]!=c->selected[i])error=3;
 if(c->a[6]&2){D_800DBE3C=(s32)(0xb2000000u^c->a[12]);D_800DBEF0=-7;list[0]=(s16)(list[0]^0x4000);for(i=0;i<4;i++)((u8*)matrices[c->a[10]])[i]=(u8)(0xa0+i);}
 if(c->a[6]&4){D_800DF0E8=0x76543210;D_800DF0EC=0x76543211;D_800DF0F0=0x76543212;D_800DF0F4=0x76543213;D_800DBEF4=entities[1-c->a[7]];entities[1-c->a[7]][1].z=-123;}}
__attribute__((noipa))ClipVertex*func_150A5E44(s16*list,ClipVertex*out,f32 transform[4][4],ClipVertex*end){u32 i;if(calls++!=2||list!=D_800D37E0||out!=vertices+8+(s32)c->a[8]||transform!=matrices[c->a[10]]||end!=limit()||(u32)D_800D3690!=c->copied||D_800DF0E4!=(s32)c->n)error=4;
 for(i=0;i<c->n;i++)if(list[i]!=c->indices[i])error=5;for(i=0;i<20;i++)((u8*)out)[i]=(u8)(c->a[12]+i*7+0xa0);
 if(c->a[6]&4){D_800DBE3C=(s32)(0xc3000000u^c->a[12]);D_800DF0E4=0x51415141;list[c->n]=-12345;}return out+(s32)c->a[9];}
__attribute__((noipa))u32 finish(s32 result){u32 i;if(error||calls!=c->calls||(u32)result!=c->answer||(u32)D_800DBEF0!=c->count||D_800DBEF4!=entities[c->bank]||(u32)D_800DBE3C!=c->context||(u32)D_800D3690!=c->copied||(u32)D_800DF0E4!=c->published)return 1;
 if((u32)D_800DF0E8!=c->bounds[0]||(u32)D_800DF0EC!=c->bounds[1]||(u32)D_800DF0F0!=c->bounds[2]||(u32)D_800DF0F4!=c->bounds[3])return 2;
 for(i=0;i<sizeof(entities);i++)if(((u8*)entities)[i]!=((u8*)wantedEntities)[i])return 3;for(i=0;i<sizeof(vertices);i++)if(((u8*)vertices)[i]!=((u8*)wantedVertices)[i])return 4;
 for(i=0;i<sizeof(matrices);i++)if(((u8*)matrices)[i]!=((u8*)wantedMatrices)[i])return 5;for(i=0;i<32;i++)if(D_800D37E0[i]!=c->indices[i])return 6;return 0;}
'''
 fmt=lambda ns:','.join(str(cases.U(v))+'u'for v in ns)
 values=[]
 for c in rows:
  q=cases.expected(c);a=(c.x,c.z,c.half,c.before,c.after,c.pattern,c.mutation,c.bank,c.out_count,c.delta,c.matrix,c.limit,c.seed)
  banks='{'+','.join('{'+','.join('{'+fmt(cases.record(c,b,i))+'}'for i in range(16))+'}'for b in range(2))+'}'
  values.append('{{'+fmt(a)+'},'+banks+',{'+fmt(cases.record(c,c.bank,0,True))+'},{'+fmt(q['bounds'])+'},'+fmt((q['context'],q['copied'],q['published'],q['count'],q['bank'],q['calls'],q['answer'],len(q['selected'])))+',{'+fmt(q['selected']+[0]*(16-len(q['selected'])))+'},{'+fmt(q['indices'])+'}}')
 harness='#include "native-gate.h"\nstatic const Case cases[]={'+','.join(values)+'};\n'+'''
static int run(void){u32 i;for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){const Case*c=cases+i;setup(c);if(finish(func_151873E4((s32)c->a[0],(s32)c->a[1],(s32)c->a[2],output(),matrix(),limit(),(s32)c->a[8])))return 42;}return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){int result=run();__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
'''
 for name,text in(('native-gate.h',header),('native-provider.c',provider),('native-harness.c',harness)):(O/name).write_text(text)
 provider_objects={}
 def run(label,text,opt,wanted):
  path=O/(label+'.c');path.write_text('#include "native-gate.h"\n'+text+'\n');binary=O/label;target=O/(label+'.o');flags=native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch']
  def check(args,tag):
   q=subprocess.run(args,cwd=R,capture_output=True,text=True);(O/(tag+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(tag,q.returncode,q.stderr)
  check(flags+['-c',str(path),'-o',str(target)],label)
  if opt not in provider_objects:
   outputs=[]
   for stem in ('native-provider','native-harness'):
    obj=O/(stem+'-'+opt[1:]+'.o');check(flags+['-c',str(O/(stem+'.c')),'-o',str(obj)],stem+'-'+opt[1:]);outputs.append(obj)
   provider_objects[opt]=outputs
  check(flags+[str(target),*map(str,provider_objects[opt]),'-o',str(binary)],label+'-link')
  q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode==wanted,(label,q.returncode,wanted);return dict(name=label,exit=q.returncode)
 profiles=[run('native-'+opt[1:],body,opt,0)for opt in ('-O0','-O2','-O3')]
 controls={'negative-entry-gate':body.replace('D_800DBEF0 == 0','D_800DBEF0 <= 0'),'wrong-flag-mask':body.replace('0x60','0x20'),'signed-width':body.replace('entity->width','(s16)entity->width'),'reject-edge-contact':body.replace('D_800DF0EC < (s32)','D_800DF0EC <= (s32)'), 'cached-pre-context-count':body.replace('    s32 selectedCount;','    s32 selectedCount;\n    s32 beforeCount = D_800DBEF0;').replace('index < D_800DBEF0','index < beforeCount'),'stale-provider-context':body.replace('        func_150A44F0(selectedCount, D_800D37E0, 0);\n        D_800D3690 = D_800DBE3C;','        D_800D3690 = D_800DBE3C;\n        func_150A44F0(selectedCount, D_800D37E0, 0);'),'wrong-vertex-stride':body.replace('outCount += end - out;','outCount += ((u8 *)end - (u8 *)out) / 16;'),'lost-initial-count':body.replace('outCount += end - out;','outCount = end - out;')}
 negatives=[]
 for label,text in controls.items():assert text!=body;negatives.append(run('control-'+label,text,'-O2',42))
 # Link the actual related owner's selected definition against the recovered
 # declaration in another TU. Drop unrelated native-unimplemented ASM paths.
 flags=native_command('-O2')+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch','-ffunction-sections','-fdata-sections']
 definition=O/'native-actual-provider-owner.o';q=subprocess.run(flags+['-c',str(O/'provider-selected-source.c'),'-o',str(definition)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 probe='''#include "native-gate.h"
__attribute__((force_align_arg_pointer,noreturn))void _start(void){s16 indices[1];ClipVertex out[4];f32 transform[4][4];int result=func_150A5E44(indices,out,transform,out+4)!=0;__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
'''
 path=O/'native-provider-ABI-probe.c';path.write_text(probe);obj=O/'native-provider-ABI-probe.o';binary=O/'native-provider-ABI-probe'
 q=subprocess.run(flags+['-c',str(path),'-o',str(obj)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 q=subprocess.run(flags+[str(obj),str(definition),'-Wl,--gc-sections','-o',str(binary)],cwd=R,capture_output=True,text=True);(O/'native-provider-ABI-positive.txt').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode==0
 bad=probe.replace('#include "native-gate.h"','#include <ultra64.h>\n'+clip+'\nClipVertex *func_150A5E44(s16 *,ClipVertex *,s32,ClipVertex *);').replace('indices,out,transform,out+4','indices,out,(s32)(u32)transform,out+4');path=O/'native-provider-ABI-negative.c';path.write_text(bad);obj=O/'native-provider-ABI-negative.o'
 q=subprocess.run(flags+['-c',str(path),'-o',str(obj)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 q=subprocess.run(flags+[str(obj),str(definition),'-Wl,--gc-sections','-o',str(O/'native-provider-ABI-negative')],cwd=R,capture_output=True,text=True);(O/'native-provider-ABI-negative.txt').write_text(q.stdout+q.stderr);assert q.returncode!=0 and 'lto-type-mismatch'in q.stderr and 'func_150A5E44'in q.stderr,q.stderr
 q=dict(cases_per_profile=len(rows),profiles=profiles,effective_controls=negatives,SDK32_layout=True,entity_bytes=5120,vertex_bytes=2560,matrix_bytes=128,list_bytes=64,complete_public_bytes_and_pointer_identities_checked=True,seven_argument_words=True,matrix_and_limit_typed_pointers=True,provider_mutation_modes=8,wrapped_query_bounds=True,negative_zero_positive_counts=True,strict_aliasing_trapping_UBSan_LTO_types=True,native_all_pointer_arithmetic_within_typed_arrays=True,actual_related_owner_definition_LTO_compatible=True,wrong_integer_matrix_prototype_rejected_by_LTO=True,provider_stub_null_result_preserved=True,compiler_warnings=0,source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
