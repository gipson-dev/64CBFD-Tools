"""Pin the actual SDK widths and callback/helper prototypes with both compilers."""
import json
from tools.experiments import game_hud_text_list_151eb96c_match as p
from tools.tests.test_game_projected_packet_draw import native_command
def main():
 pins=[('pointer32','sizeof(void*)==4'),('word32','sizeof(s32)==4'),('half16','sizeof(s16)==2'),('byte8','sizeof(u8)==1'),
  ('gfx8','sizeof(Gfx)==8'),('signed_half','(s16)0xFFFF == -1'),('signed_word','(s32)0xFFFFFFFF == -1'),('narrow_wrap','(s16)0x8000 == -32768')]
 prefix='#include <ultra64.h>\nGfx *func_151EB96C(Gfx*);\nGfx *(*callback_pin)(Gfx*)=func_151EB96C;\nvoid func_1504332C(u8,u8,u8,u8);\nvoid (*color_pin)(u8,u8,u8,u8)=func_1504332C;\nvoid func_15042D94(s32,s32,u8,s32,...);\nvoid (*text_pin)(s32,s32,u8,s32,...)=func_15042D94;\n'
 checks='void pins(void){\n'+''.join('switch(0){case 0:case (('+expr+')?1:0):break;}\n' for _,expr in pins)+'}\n'
 cc=json.loads((p.O/'actual-before-commands.json').read_bytes())[1][:-3];results=[]
 for kind in ('IDO','native32'):
  for bad in (False,True):
   name='sdk-'+kind+('-wrong' if bad else '');text=prefix+checks
   if bad:text=text.replace('sizeof(Gfx)==8','sizeof(Gfx)==16')
   path=p.O/(name+'.c');obj=p.O/(name+'.o');path.write_text(text)
   args=cc+['-o',obj.relative_to(p.C).as_posix(),path.relative_to(p.C).as_posix()] if kind=='IDO' else native_command('-O2')+['-c',str(path),'-o',str(obj)]
   q=p.subprocess.run(args,cwd=p.C if kind=='IDO' else p.R,capture_output=True,text=True);(p.O/(name+'.log')).write_text(q.stdout+q.stderr)
   assert (q.returncode!=0)==bad,(name,q.stderr[-2000:])
   if bad:assert 'case' in q.stderr.lower()
   results.append(dict(label=name,exit=q.returncode,command=args,source_sha256=p.sha(path)))
 helpers=(p.B/'conker/src/game_70200.c').read_text()
 assert 'void func_15042D94(s32 arg0, s32 arg1, u8 arg2, s32 arg3, ...)' in helpers
 assert 'void func_1504332C(u8 arg0, u8 arg1, u8 arg2, u8 arg3)' in helpers
 source=(p.O/'selected-source.c').read_text();assert 'extern Gfx *(*D_8008FFF4[])(Gfx *);' in source
 report=dict(function=p.FN,pins=len(pins),compilers=2,wrong_Gfx_size_controls=2,correct_callback_and_helper_types=True,existing_helper_definitions_pinned=True,checks=results,source_installed=False,matching_credit=0)
 (p.O/'sdk-layout.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='checks'}),flush=True)
if __name__=='__main__':main()
