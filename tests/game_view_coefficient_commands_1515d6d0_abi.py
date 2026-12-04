"""Pin SDK layout/command constants and reject incompatible pointer interfaces."""
import json,re
from tools.experiments import game_view_coefficient_commands_1515d6d0_match as p
from tools.tests.test_game_projected_packet_draw import native_command
def main():
 data=(p.O/'proposed-headers/functions.h').read_bytes();line=b'Gfx *func_1515D6D0(Gfx *commands, s32 view);';assert data.count(line)==1
 base='#include <ultra64.h>\n'+line.decode()+'\nvoid func_1515EF74(u8 *);\n'
 pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(Gfx)==8','sizeof(Mtx)==64','(u32)&((Gfx*)0)->words.w0==0','(u32)&((Gfx*)0)->words.w1==4','G_MOVEWORD==0xDB','G_MW_NUMLIGHT==2','G_MWO_NUMLIGHT==0','NUML(0)==0','G_LIGHTING==0x20000']
 positive=base+'Gfx *(*volatile checked)(Gfx*,s32)=func_1515D6D0;\nGfx *probe(Gfx *g,s32 v){g=func_1515D6D0(g,v);return checked(g,v);}\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+pin+')?1:0):break;}\n' for pin in pins)+'}\n'
 cases={'positive':positive,'bad-layout':positive.replace('sizeof(Gfx)==8','sizeof(Gfx)==16'),'bad-return':base+'s32 func_1515D6D0(Gfx *g,s32 v){return 0;}\n','bad-parameter':base+'Gfx *func_1515D6D0(u32 g,s32 v){return (Gfx*)g;}\n','bad-arity':base+'Gfx *probe(Gfx *g){return func_1515D6D0(g);}\n'}
 command=next(r for r in json.loads((p.O/'actual-target-before-commands.json').read_bytes()) if r[0]=='../ido/ido5.3_recomp/cc');command=command[:command.index('-o')]
 results=[]
 for compiler,cmd,cwd in [('ido',command,p.C),('native',native_command('-O2')+['-c'],p.R)]:
  for name,source in cases.items():
   path=p.O/('abi-'+compiler+'-'+name+'.c');path.write_bytes(source.encode());obj=path.with_suffix('.o')
   q=p.subprocess.run(cmd+['-o',str(obj.relative_to(cwd)),str(path.relative_to(cwd))],cwd=cwd,capture_output=True,text=True)
   (p.O/('abi-'+compiler+'-'+name+'.log')).write_text(q.stdout+q.stderr)
   assert (q.returncode==0 and not q.stderr) if name=='positive' else q.returncode!=0,(compiler,name,q.stderr[-1000:])
   results.append(dict(compiler=compiler,case=name,exit=q.returncode))
 report=dict(function=p.FN,SDK_pins=len(pins),shared_proposed_prototype_byte_pinned=True,IDO_retail_profile_and_native32_qualified=True,typed_direct_and_function_pointer_interface=True,effective_rejects=8,results=results,source_installed=False,matching_credit=0)
 (p.O/'ABI-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
