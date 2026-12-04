"""Pin byte/scalar/pointer widths and the actual five-word source signature."""
import json
from tools.experiments import game_byte_choice_filter_1507ec38_match as p
from tools.tests.test_game_projected_packet_draw import native_command
HEADER='#include <ultra64.h>\n'
PROTO='s32 func_1507EC38(u8 *, s32, u8 *, s32 *, u8 *);\n'
def body():
 text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]+'\n'
def main():
 pins=['sizeof(u8)==1','sizeof(s32)==4','sizeof(u32)==4','sizeof(void*)==4','sizeof(u8[5])==5','(u8)0xFF==255','(s32)(u32)0xFFFFFFFFU==-1','(s32)(u32)0x80000000U<0','sizeof(s32(*)(u8*,s32,u8*,s32*,u8*))==4']
 text=HEADER+PROTO+'typedef s32 (*ChoiceSignature)(u8*,s32,u8*,s32*,u8*);\nChoiceSignature checked_signature = func_1507EC38;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+expr+')?1:0):break;}\n' for expr in pins)+'}\n'
 rows=json.loads((p.O/'actual-three-before-commands.json').read_bytes());cc=next(row for row in rows if row[0]=='../ido/ido5.3_recomp/cc');cc=cc[:cc.index('-o')];reports=[]
 for name,command,cwd in [('ido',cc,p.C),('native',native_command('-O2')+['-c'],p.R)]:
  for bad in (False,True):
   label='sdk-'+name+('-bad-width' if bad else '');src=p.O/(label+'.c');obj=p.O/(label+'.o');src.write_bytes((text.replace('sizeof(u8)==1','sizeof(u8)==2') if bad else text).encode())
   args=command+['-o',src.with_suffix('.o').relative_to(p.C).as_posix(),src.relative_to(p.C).as_posix()] if name=='ido' else command+['-o',str(obj),str(src)]
   q=p.subprocess.run(args,cwd=cwd,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_bytes((q.stdout+q.stderr).encode())
   assert (q.returncode!=0) if bad else (q.returncode==0 and not q.stderr),(label,q.stderr[-2000:]);reports.append(dict(compiler=name,bad_width=bad,exit_code=q.returncode))
 report=dict(function=p.FN,pins=len(pins),five_word_typed_function_pointer_accepted=True,signature='s32(u8*,s32,u8*,s32*,u8*)',pointer_bytes=4,wrong_width_controls=2,actual_three_stage_compiler_profile_pinned=True,results=reports,native_64bit_or_hardware_alignment_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'sdk-layout.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
