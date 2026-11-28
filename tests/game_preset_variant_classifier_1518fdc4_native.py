"""SDK32 byte ABI, exhaustive type/variant domain and every byte-output alias."""
from pathlib import Path
from tools.experiments import game_preset_variant_classifier_1518fdc4_packet as target_packet
import hashlib,json,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments import game_preset_variant_classifier_1518fdc4_match as objects
from tools.tests.test_game_projected_packet_draw import native_command
def main():
 target_packet.prepare()
 source=target_packet.MANIFEST['selected_source'];a,z=objects.function_span(source,objects.FN);body=source[a:z];mapping=objects.retail_map()
 header='''#include <ultra64.h>
typedef struct{u32 type,variant,alias,initial,index,seed;}Case;
s32 func_1518FDC4(u8*,u8*,u8);void setup(const Case*);u8*argument(void);u8*output_argument(void);u32 finish(s32);
'''
 provider='''#include "native-classifier.h"
typedef char ABI[(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(u8)==1)?1:-1];
static u8 record[12],expected[12],result,wantedResult;static u32 aliasMode,wantedIndex,wantedReturn;
__attribute__((noipa))void setup(const Case*c){u32 i;aliasMode=c->alias;wantedIndex=c->index;wantedReturn=c->index<19&&c->variant==0;
 for(i=0;i<12;i++)record[i]=(u8)(i*29+c->seed*13+0x5a);
 result=(u8)c->initial;if(aliasMode)record[aliasMode-1]=(u8)c->initial;record[4]=(u8)c->type;
 for(i=0;i<12;i++)expected[i]=record[i];wantedResult=result;
 if(wantedIndex<19){if(aliasMode)expected[aliasMode-1]=(u8)wantedIndex;else wantedResult=(u8)wantedIndex;}}
__attribute__((noipa))u8*argument(void){return record;}
__attribute__((noipa))u8*output_argument(void){return aliasMode?record+aliasMode-1:&result;}
__attribute__((noipa))u32 finish(s32 answer){u32 i;if(answer!=(s32)wantedReturn||result!=wantedResult)return 1;
 for(i=0;i<12;i++)if(record[i]!=expected[i])return i+2;return 0;}
'''
 harness='#include "native-classifier.h"\nstatic const u8 indices[256]={'+','.join(str(19 if v is None else v)for v in mapping)+'};\n'+'''
static int run(void){u32 t,v,a,p;Case c;for(t=0;t<256;t++)for(v=0;v<256;v++)for(a=0;a<13;a++)for(p=0;p<2;p++){
 c.type=t;c.variant=v;c.alias=a;c.initial=p?255:0;c.index=indices[t];c.seed=(t+v+a+p)&255;setup(&c);
 if(finish(func_1518FDC4(argument(),output_argument(),(u8)v)))return 42;}return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){int result=run();__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
'''
 for name,text in(('native-classifier.h',header),('native-provider.c',provider),('native-harness.c',harness)):(O/name).write_text(text)
 def run(label,text,opt,wanted):
  path=O/(label+'.c');path.write_text('#include "native-classifier.h"\n'+text+'\n');binary=O/label
  q=subprocess.run(native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(path),str(O/'native-provider.c'),str(O/'native-harness.c'),'-o',str(binary)],cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr
  q=subprocess.run([str(binary)],capture_output=True,timeout=60);assert q.returncode==wanted,(label,q.returncode);return dict(name=label,exit=q.returncode)
 profiles=[run('native-'+opt[1:],body,opt,0)for opt in('-O0','-O2','-O3')]
 signed='__attribute__((noipa))static s32 signed_key(u8 v){return(s8)v;}\n'+body.replace('switch (record[4])','switch (signed_key(record[4]))')
 controls={'wrong-field':body.replace('record[4]','record[5]'),'signed-byte':signed,'wrong-variant':body.replace('variant > 0','variant > 1'),'wrong-index':body.replace('*presetIndex = 13;','*presetIndex = 14;'),'default-write':body.replace('default:\n            return 0;','default:\n            *presetIndex = 0;\n            return 0;'),'missing-reject-write':body.replace('return 0;\n            }','*presetIndex = 255;\n                return 0;\n            }')}
 negatives=[]
 for label,text in controls.items():assert text!=body;negatives.append(run('control-'+label,text,'-O2',42))
 q=dict(cases_per_profile=256*256*13*2,profiles=profiles,effective_controls=negatives,all256_type_bytes=True,all256_variant_bytes=True,output_alias_modes=13,initial_byte_patterns=2,all12_record_bytes_and_output_checked=True,SDK32_layout=True,strict_aliasing_trapping_UBSan_LTO_types=True,source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
