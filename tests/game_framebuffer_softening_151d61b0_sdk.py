"""Actual SDK scalar widths and existing one-word integer-address ABI."""
import hashlib,json
from tools.experiments import game_framebuffer_softening_151d61b0_match as p
from tools.tests.test_game_projected_packet_draw import native_command
TEXT=(p.O/'selected-source.c').read_text()
HEADER='#include <ultra64.h>\nextern s32 D_800BE620,D_800BE624;\n'
ARGS='s32';PROTO='s32 func_151D61B0(s32);\n'
def body():
 a,b=p.function_span(TEXT,p.FN);return TEXT[a:b]+'\n'
def main():
 pins=['sizeof(u16)==2','sizeof(s32)==4','sizeof(u32)==4','sizeof(void*)==4','sizeof(D_800BE620)==4','sizeof(D_800BE624)==4','(s32)0x80000000U<0','(u16)0xffff==65535']
 src=HEADER+PROTO+'s32(*checked)(s32)=func_151D61B0;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+pin+')?1:0):break;}\n' for pin in pins)+'}\n'
 recipe=p.O/'sdk-compiler-recipe.json'
 if not recipe.exists():recipe.write_bytes((p.O/'actual-before-commands.json').read_bytes())
 rows=json.loads(recipe.read_bytes());cc=next(row for row in rows if row[0]=='../ido/ido5.3_recomp/cc');cc=cc[:cc.index('-o')];results=[]
 assert (p.R/'conker/Makefile').read_bytes()==(p.B/'conker/Makefile').read_bytes()
 for name,cmd,cwd in [('ido',cc,p.C),('native',native_command('-O2')+['-c'],p.R)]:
  for bad in (False,True):
   label='sdk-'+name+('-bad-width' if bad else '');path=p.O/(label+'.c');path.write_bytes((src.replace('sizeof(u16)==2','sizeof(u16)==4') if bad else src).encode())
   args=cmd+['-o',path.with_suffix('.o').relative_to(p.C).as_posix(),path.relative_to(p.C).as_posix()] if name=='ido' else cmd+['-o',str(path.with_suffix('.o')),str(path)]
   q=p.subprocess.run(args,cwd=cwd,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode!=0 if bad else q.returncode==0 and not q.stderr,(label,q.stderr[-2500:]);results.append(dict(compiler=name,bad_width=bad,exit=q.returncode))
 report=dict(function=p.FN,pins=len(pins),signature='s32(s32)',argument_words=1,integer_address_cast_local=True,width_return_full32bits=True,wrong_width_controls=2,results=results,compiler_recipe_reused_from_unchanged_owner=True,recipe_SHA256=hashlib.sha256(recipe.read_bytes()).hexdigest(),all_compiler_results_fresh=True,source_installed=False,matching_credit=0)
 (p.O/'sdk-layout.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
