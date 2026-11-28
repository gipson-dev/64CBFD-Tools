"""Link the actual variadic provider definition across native32 translation units."""
from pathlib import Path
from tools.experiments import game_resource_slot_initializer_1500ac14_packet as target_packet
import json,subprocess,sys
def main():
 target_packet.prepare()
 R=target_packet.ROOT;O=target_packet.OUT
 from tools.experiments.game_remaining_donor_candidates import function_span
 from tools.tests.test_game_projected_packet_draw import native_command
 source=(O/'baseline/conker/src/game_57FA0.c').read_text();lo,hi=function_span(source,'func_1502B020');definition=source[lo:hi]
 (O/'native-actual-provider.c').write_text('#include <ultra64.h>\n#include <stdarg.h>\nextern u8 D_AB1950[];\ns32 func_1502AC88(u32,s32,u32*);\n'+definition+'\n')
 probe='''#include <ultra64.h>
 u32 func_1502B020(u32*,u32,...);u8 D_AB1950[64];static u32 count,error,mode,expectedID;
 __attribute__((noipa))s32 func_1502AC88(u32 base,s32 component,u32*descriptor){u32 n=count++;if(!descriptor||n>1)error=1;if(base!=(u32)D_AB1950+(n?16:0)||component!=(s32)(n?expectedID:0))error=2;if(mode==1||mode==3){*descriptor=mode==1?0:0x80000000u;return 16;}*descriptor=n?(0x10000000u|((expectedID*71+mode)&0x0fffffffu)):0x80000023u;return n?-8:16;}
 __attribute__((force_align_arg_pointer,noreturn))void _start(void){u32 i,result=0;static const u32 ids[4]={0,59,32768,65535};for(mode=0;mode<4;mode++)for(i=0;i<4;i++){u32 size=0xdeadbeef,answer,wanted;count=error=0;expectedID=ids[i];answer=func_1502B020(&size,2,0,expectedID);wanted=(expectedID*71+mode)&0x0fffffffu;if(mode==1||mode==3){if(answer||size||count!=1)result=42;}else if(size!=wanted||answer!=(wanted?(u32)D_AB1950+8:0)||count!=2)result=42;if(error)result=42;}
  count=error=0;if(func_1502B020((u32*)0,0)!=(u32)D_AB1950||count)result=42;__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
 '''
 (O/'native-actual-provider-probe.c').write_text(probe)
 flags=native_command('-O2')+['-flto','-Werror=lto-type-mismatch','-fstrict-aliasing','-fno-inline']
 binary=O/'native-actual-provider-probe'
 q=subprocess.run(flags+[str(O/'native-actual-provider.c'),str(O/'native-actual-provider-probe.c'),'-o',str(binary)],cwd=R,capture_output=True,text=True);(O/'native-actual-provider-positive.txt').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 q=subprocess.run([str(binary)],capture_output=True,timeout=30);assert q.returncode==0,q.returncode
 bad=probe.replace('u32 func_1502B020(u32*,u32,...);','u32 func_1502B020(u32,u32,...);').replace('func_1502B020(&size,','func_1502B020((u32)&size,').replace('func_1502B020((u32*)0,','func_1502B020(0,')
 (O/'native-wrong-provider-probe.c').write_text(bad)
 q=subprocess.run(flags+[str(O/'native-actual-provider.c'),str(O/'native-wrong-provider-probe.c'),'-o',str(O/'native-wrong-provider-probe')],cwd=R,capture_output=True,text=True);(O/'native-actual-provider-negative.txt').write_text(q.stdout+q.stderr);assert q.returncode!=0 and'lto-type-mismatch'in q.stderr and'func_1502B020'in q.stderr,q.stderr
 row=dict(actual_source_definition_linked=True,provider_name='func_1502B020',positive_vararg_cases=17,ids=[0,59,32768,65535],output_size_pointer_and_ROM_word_return_qualified=True,zero_descriptor_short_circuit_qualified=True,wrong_integer_size_parameter_rejected_by_LTO=True,provider_lower_lookup_opaque=True,whole_native_provider_owner_not_claimed=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'native-provider-ABI.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
 return row

if __name__=="__main__":main()
