"""Retail SDK colour-group layout, actor pointer fields and five-word void ABI."""
import hashlib,json,re
from tools.experiments import game_vertex_colour_blend_151739b0_match as p
from tools.tests.test_game_projected_packet_draw import native_command
TEXT=(p.O/'selected-source.c').read_text()
TYPE=next(m.group(0) for m in re.finditer(r'typedef struct \{[^}]*\}\s*VertexColourGroup1A0E60;',TEXT,re.S))
HEADER='#include <ultra64.h>\n'+TYPE+'\n'+'''extern u8 *D_800B0DF0,*D_800B0E10,*D_800B0E34,*D_800BE510,*D_800DBEF4;
extern VertexColourGroup1A0E60 **D_800B0E30;
extern u8 ***D_800BE520;
extern u16 *D_800BE524;
extern u8 D_800BE9C0;
typedef struct {u8 header[0x20];u8 *vertices[4];u8 middle[0x24];u16 group;u8 tail[0x4a];} ActorColourLayout1A0E60;
'''
ARGS='s32,s32,s32,s32,s32';PROTO='void func_151739B0('+ARGS+');\n'
def body():a,b=p.function_span(TEXT,p.FN);return TEXT[a:b]+'\n'
def main():
 pins=['sizeof(u8)==1','sizeof(u16)==2','sizeof(s32)==4','sizeof(u32)==4','sizeof(void*)==4','sizeof(VertexColourGroup1A0E60)==12','(u32)&((VertexColourGroup1A0E60*)0)->colours==0','(u32)&((VertexColourGroup1A0E60*)0)->indices==4','(u32)&((VertexColourGroup1A0E60*)0)->count==8','sizeof(ActorColourLayout1A0E60)==0xa0','(u32)&((ActorColourLayout1A0E60*)0)->vertices==0x20','(u32)&((ActorColourLayout1A0E60*)0)->group==0x54','(s32)0x80000000U<0','((s32)-256>>8)==-1']
 src=HEADER+PROTO+'void(*checked)('+ARGS+')=func_151739B0;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+pin+')?1:0):break;}\n' for pin in pins)+'}\n'
 recipe=p.O/'sdk-compiler-recipe.json'
 if not recipe.exists():recipe.write_bytes((p.O/'actual-before-commands.json').read_bytes())
 rows=json.loads(recipe.read_bytes());cc=next(row for row in rows if row[0]=='../ido/ido5.3_recomp/cc');cc=cc[:cc.index('-o')];results=[]
 assert (p.R/'conker/Makefile').read_bytes()==(p.B/'conker/Makefile').read_bytes()
 for name,cmd,cwd in [('ido',cc,p.C),('native',native_command('-O2')+['-c'],p.R)]:
  for bad in (False,True):
   label='sdk-'+name+('-bad-width' if bad else '');path=p.O/(label+'.c');path.write_bytes((src.replace('sizeof(u16)==2','sizeof(u16)==4') if bad else src).encode())
   args=cmd+['-o',path.with_suffix('.o').relative_to(p.C).as_posix(),path.relative_to(p.C).as_posix()] if name=='ido' else cmd+['-o',str(path.with_suffix('.o')),str(path)]
   q=p.subprocess.run(args,cwd=cwd,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode!=0 if bad else q.returncode==0 and not q.stderr,(label,q.stderr[-2500:]);results.append(dict(compiler=name,bad_width=bad,exit=q.returncode))
 out=dict(function=p.FN,pins=len(pins),signature='void('+ARGS+')',argument_words=5,group_bytes=12,actor_bytes=160,vertex_stride=16,vertex_RGB_offsets=[12,13,14],wrong_width_controls=2,results=results,compiler_recipe_reused_from_unchanged_owner=True,recipe_SHA256=hashlib.sha256(recipe.read_bytes()).hexdigest(),all_compiler_results_fresh=True,source_installed=False,matching_credit=0)
 (p.O/'sdk-layout.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
