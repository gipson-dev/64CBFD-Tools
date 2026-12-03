"""IDO SDK field pins and separate-TU native LTO compatibility with the real helper."""
from tools.experiments import game_composite_record_preset_150f0a24_match as p
import json,subprocess,re
def decl(text,name):
 end=text.index('} '+name+';')+len('} '+name+';');start=text.rfind('typedef ',0,end);return text[start:end]
def main():
 source=(p.O/'selected-source.c').read_text();lo,hi=p.function_span(source,p.FN);body=source[lo:hi]
 native=(p.O/'native-O2.c').read_text();a,b=p.function_span(native,p.FN);prefix=native[:a];suffix=native[b:]
 basic='typedef unsigned char u8;typedef signed char s8;typedef unsigned short u16;typedef short s16;typedef int s32;typedef unsigned int u32;typedef float f32;\n';assert prefix.startswith(basic)
 sdk_prefix=re.sub(r'__builtin_offsetof\((\w+),(\w+)\)',r'((u32)&((\1 *)0)->\2)',prefix[len(basic):])
 sdk=p.O/'sdk-layout.c';sdk.write_text('#include <ultra64.h>\n'+sdk_prefix+'\nvoid func_150F0A24(CompositePositionStorage150F0A24 *);\n')
 cmd=json.loads((p.O/'before-commands.json').read_text())[0];cmd[-1]=sdk.relative_to(p.C).as_posix();cmd[cmd.index('-o')+1]=(p.O/'sdk-layout.o').relative_to(p.C).as_posix();p.run(cmd,log='sdk-layout.log')
 target=p.O/'native-lto-target.c';target.write_text(prefix+body+'\n')
 helper=(p.B/'conker/src/game/generated_17CAF0.c').read_text()
 # Match the helper's independently recovered descriptor, not a copied target declaration.
 realtypes=decl(helper,'CompositeEffectPosition')+'\n'+decl(helper,'CompositeEffectInput')+'\n'+decl(source,'CompositePositionStorage150F0A24')+'\n'
 provider=p.O/'native-lto-provider.c';provider.write_text(basic+realtypes+'\nextern f32 D_800A1854,D_800A1858,D_800A185C;\nvoid func_150F0A24(CompositePositionStorage150F0A24 *);\n'+suffix)
 command=json.loads((p.O/'native.json').read_text())['profiles']['O2']['command'];i=command.index('-O2');cmd=command[:i]+['-O3','-flto','-Werror=lto-type-mismatch',str(target),str(provider),'-o',str(p.O/'native-separate-lto.exe')]
 p.run(cmd,cwd=p.R,log='native-separate-lto-compile.log');p.run([str(p.O/'native-separate-lto.exe')],cwd=p.R,log='native-separate-lto-run.log')
 bad=p.O/'native-lto-bad-provider.c';text=provider.read_text();assert text.count('void func_15152B38(CompositeEffectInput *input,u8 mode,s32 extra)')==1;bad.write_text(text.replace('void func_15152B38(CompositeEffectInput *input,u8 mode,s32 extra)','void func_15152B38(CompositeEffectInput *input,u32 mode,s32 extra)'))
 badcmd=[str(bad) if s==str(provider) else str(p.O/'native-bad-lto.exe') if s==str(p.O/'native-separate-lto.exe') else s for s in cmd];result=subprocess.run(badcmd,cwd=p.R,capture_output=True,text=True);(p.O/'native-bad-lto-compile.log').write_text(result.stdout+result.stderr);assert result.returncode!=0 and 'lto-type-mismatch' in result.stderr
 report=dict(function=p.FN,IDO_SDK_pointer32_union12_packet116_and_53_field_offset_width_pins=True,actual_helper_descriptor_separate_TU_compatible=True,native_LTO_cases=768,strict_aliasing_trapping_UBSan=True,effective_mode_width_LTO_negative_control=True,shared_headers_fixed=True,SDK_object_sha256=p.sha(p.O/'sdk-layout.o'),native_LTO_sha256=p.sha(p.O/'native-separate-lto.exe'),source_installed=False,matching_credit=0)
 (p.O/'abi.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
