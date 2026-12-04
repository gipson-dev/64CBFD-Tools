"""Compile the actual repaired caller declaration; reject wrong arity/return."""
import json,re
from tools.experiments import game_framebuffer_capture_pass_151d6778_match as p
from tools.tests.test_game_projected_packet_draw import native_command
def main():
 text=(p.O/'selected-caller-source.c').read_text();hits=re.findall(r'^Gfx \*func_151D6778\([^;]+\);$',text,re.M);assert len(hits)==1;prototype=hits[0]
 assert prototype=='Gfx *func_151D6778(Gfx *commands);'
 code='#include <ultra64.h>\n'+prototype+'\nGfx *(*typed)(Gfx*)=func_151D6778;\nu32 check(Gfx *commands){return func_151D6778(commands)->words.w0;}\n'
 controls={'positive':code,'wrong-arity':code.replace('func_151D6778(commands)','func_151D6778(commands,0)'),'wrong-return':code.replace('Gfx *func_151D6778','s32 func_151D6778',1)}
 recipe=json.loads((p.O/'actual-target-before-commands.json').read_bytes());ido=next(r for r in recipe if r[0]=='../ido/ido5.3_recomp/cc');ido=ido[:ido.index('-o')];runs=[]
 for compiler,command,cwd in [('ido',ido,p.C),('native',native_command('-O2')+['-c'],p.R)]:
  for label,source in controls.items():
   path=p.O/('abi-'+compiler+'-'+label+'.c');path.write_bytes(source.encode());result=p.subprocess.run(command+['-o',str(path.with_suffix('.o').relative_to(cwd)),str(path.relative_to(cwd))],cwd=cwd,capture_output=True,text=True);(p.O/('abi-'+compiler+'-'+label+'.log')).write_bytes((result.stdout+result.stderr).encode())
   assert result.returncode==0 and not result.stderr if label=='positive' else result.returncode!=0,(compiler,label,result.stderr[-1500:]);runs.append(dict(compiler=compiler,control=label,exit=result.returncode))
 assert len(runs)==6;out=dict(function=p.FN,actual_repaired_caller_prototype=prototype,positive_compilers=2,effective_arity_and_return_controls=4,runs=runs,one_o32_Gfx_pointer_argument_and_return=True,source_installed=False,matching_credit=0)
 (p.O/'ABI-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
