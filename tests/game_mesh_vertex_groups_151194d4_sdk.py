"""Actual SDK field/stride and four-word ABI pins; native alignment is not N64 alignment."""
import json
from tools.experiments import game_mesh_vertex_groups_151194d4_match as p
from tools.tests.test_game_projected_packet_draw import native_command
VIEW='''typedef struct {u8 pad00[0x16];u16 count;u8 pad18[4];Gfx *commands;
u8 pad20[8];Vtx *vertices;u8 pad2C[0x28];u16 type;u8 pad56[0x2E];s32 enabled;u8 tail[24];} MeshView151194D4;
'''
def body():
 text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]
def main():
 pins=[('pointer32','sizeof(void*)==4'),('word32','sizeof(s32)==4'),('half16','sizeof(s16)==2'),('byte8','sizeof(u8)==1'),
  ('gfx8','sizeof(Gfx)==8'),('vertex16','sizeof(Vtx)==16'),('mesh160','sizeof(MeshView151194D4)==160'),
  ('vertex_coords','OFF(Vtx_t,ob)==0 && sizeof(((Vtx_t*)0)->ob)==6'),('vertex_flag','OFF(Vtx_t,flag)==6 && sizeof(((Vtx_t*)0)->flag)==2'),
  ('vertex_tc','OFF(Vtx_t,tc)==8'),('vertex_color','OFF(Vtx_t,cn)==12'),('mesh_count','OFF(MeshView151194D4,count)==0x16'),
  ('mesh_commands','OFF(MeshView151194D4,commands)==0x1C'),('mesh_vertices','OFF(MeshView151194D4,vertices)==0x28'),
  ('mesh_type','OFF(MeshView151194D4,type)==0x54'),('mesh_enabled','OFF(MeshView151194D4,enabled)==0x84'),
  ('signed_half','(s16)0xFFFF == -1'),('unsigned_sum_wrap','(u32)0x40000000+(u32)0x40000000==0x80000000U')]
 prefix='#include <ultra64.h>\n'+VIEW+'void func_151194D4(u8*,s16*,s32,s32);void (*ABI_pin)(u8*,s16*,s32,s32)=func_151194D4;\n'
 checks='void pins(void){\n'+''.join('switch(0){case 0:case (('+expr+')?1:0):break;}\n' for _,expr in pins)+'}\n'
 cc=json.loads((p.O/'actual-before-commands.json').read_bytes())[1][:-3];results=[]
 for kind in ('IDO','native32'):
  off='#define OFF(T,M) ((u32)&((T*)0)->M)\n' if kind=='IDO' else '#define OFF(T,M) __builtin_offsetof(T,M)\n'
  for bad in (False,True):
   label='sdk-'+kind+('-wrong' if bad else '');text=prefix+off+checks
   if bad:text=text.replace('OFF(Vtx_t,flag)==6','OFF(Vtx_t,flag)==8')
   path=p.O/(label+'.c');obj=p.O/(label+'.o');path.write_text(text)
   args=cc+['-o',obj.relative_to(p.C).as_posix(),path.relative_to(p.C).as_posix()] if kind=='IDO' else native_command('-O2')+['-c',str(path),'-o',str(obj)]
   q=p.subprocess.run(args,cwd=p.C if kind=='IDO' else p.R,capture_output=True,text=True);(p.O/(label+'.log')).write_text(q.stdout+q.stderr)
   assert (q.returncode!=0)==bad,(label,q.stderr[-2500:])
   if bad:assert 'case' in q.stderr.lower()
   results.append(dict(label=label,exit=q.returncode,source_sha256=p.sha(path),command=args))
 report=dict(function=p.FN,pins=len(pins),compilers=2,wrong_flag_offset_controls=2,real_SDK_pointer_and_field_layout=True,
  native_type_alignment_not_claimed_equal_to_R4300=True,four_word_void_interface=True,checks=results,source_installed=False,matching_credit=0)
 (p.O/'sdk-layout.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='checks'}),flush=True)
if __name__=='__main__':main()
