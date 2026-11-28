"""Actual SDK32 pointer/count ABI, all byte selectors and valid typed aliases."""
from pathlib import Path
from tools.experiments import game_preset_pointer_selector_1519003c_packet as target_packet
import hashlib,itertools,json,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments import game_preset_pointer_selector_1519003c_match as objects
from tools.tests.test_game_projected_packet_draw import native_command
def main():
 target_packet.prepare()
 source=target_packet.MANIFEST['selected_source'];a,z=objects.function_span(source,objects.FN);body=source[a:z];mapping=objects.retail_map();values=sorted(set(mapping)-{0});names=[f'D_{v:08X}'for v in values];ids={v:i for i,v in enumerate(values)}
 header='#include <ultra64.h>\n'+'extern u8 '+', '.join(n+'[4]'for n in names)+';\n'+'''typedef struct{u32 type,alias,initial,which,seed;}Case;
u8 *func_1519003C(u8*,s32*);void setup(const Case*);u8*argument(void);s32*count_argument(void);u32 finish(u8*);
'''
 provider='#include "native-selector.h"\n'+''.join('u8 '+n+'[4] __attribute__((aligned(4)));\n'for n in names)+'static u8*presets[]={'+','.join(names)+'};\n'+'''
typedef struct{u32 owner;s32 key;u32 tail;}Record;
typedef char Layout[(sizeof(Record)==12&&sizeof(void*)==4&&__builtin_offsetof(Record,key)==4)?1:-1];
static Record record,expected;static s32 result,wantedResult;static u32 aliasMode,wantedIndex,seed;
__attribute__((noipa))void setup(const Case*c){u32 i,j;seed=c->seed;aliasMode=c->alias;wantedIndex=c->which;
 for(i=0;i<sizeof(record);i++)((u8*)&record)[i]=(u8)(i*29+seed*13+0x5a);
 record.key=(s32)c->initial;((u8*)&record)[4]=(u8)c->type;result=(s32)c->initial;wantedResult=result;
 for(i=0;i<sizeof(record);i++)((u8*)&expected)[i]=((u8*)&record)[i];
 if(aliasMode)expected.key=wantedIndex<19;else wantedResult=wantedIndex<19;
 for(i=0;i<19;i++)for(j=0;j<4;j++)presets[i][j]=(u8)(i*17+j*23+seed*29);}
__attribute__((noipa))u8*argument(void){return(u8*)&record;}
__attribute__((noipa))s32*count_argument(void){return aliasMode?&record.key:&result;}
__attribute__((noipa))u32 finish(u8*answer){u32 i,j;if(answer!=(wantedIndex<19?presets[wantedIndex]:NULL)||result!=wantedResult)return 1;
 for(i=0;i<sizeof(record);i++)if(((u8*)&record)[i]!=((u8*)&expected)[i])return i+2;
 for(i=0;i<19;i++)for(j=0;j<4;j++)if(presets[i][j]!=(u8)(i*17+j*23+seed*29))return 42;
 return 0;}
'''
 cases=[(t,alias,initial,ids.get(mapping[t],19),(t+alias+initial)&255)for t,alias,initial in itertools.product(range(256),(0,1),(0,1,0x80000000,0xffffffff))]
 harness='#include "native-selector.h"\nstatic const Case cases[]={'+','.join('{'+','.join(str(v)+'u'for v in row)+'}'for row in cases)+'};\n'+'''
static int run(void){u32 i;for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){setup(cases+i);if(finish(func_1519003C(argument(),count_argument())))return 42;}return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){int result=run();__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
'''
 for name,text in(('native-selector.h',header),('native-provider.c',provider),('native-harness.c',harness)):(O/name).write_text(text)
 def run(label,text,opt,wanted):
  p=O/(label+'.c');p.write_text('#include "native-selector.h"\n'+text+'\n');binary=O/label
  q=subprocess.run(native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(p),str(O/'native-provider.c'),str(O/'native-harness.c'),'-o',str(binary)],cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr
  q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode==wanted,(label,q.returncode);return dict(name=label,exit=q.returncode)
 profiles=[run('native-'+opt[1:],body,opt,0)for opt in('-O0','-O2','-O3')]
 signed='__attribute__((noipa)) static s32 signed_key(u8 v){return(s8)v;}\n'+body.replace('switch (record[4])','switch (signed_key(record[4]))')
 controls={'wrong-field':body.replace('record[4]','record[5]'),'signed-byte':signed,'wrong-live-count':body.replace('*count = 1;','*count = 2;'),
  'wrong-default-count':body.replace('*count = 0;','*count = 1;'),'wrong-preset':body.replace('D_800A7AFC','D_800A7B00'),'null-return':body.replace('return preset;','return preset ? NULL : preset;')}
 negatives=[]
 for label,text in controls.items():assert text!=body;negatives.append(run('control-'+label,text,'-O2',42))
 q=dict(cases_per_profile=len(cases),profiles=profiles,effective_controls=negatives,all256_type_bytes=True,typed_output_alias_modes=2,initial_count_patterns=4,all12_record_bytes_and_output_word_checked=True,all19_presets_unchanged=True,
  exact_pointer_identity_checked=True,SDK32_layout=True,native_count_object_representation_used=True,strict_aliasing_trapping_UBSan_LTO_types=True,source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
