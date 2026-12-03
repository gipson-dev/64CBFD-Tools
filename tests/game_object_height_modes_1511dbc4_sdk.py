"""Pin the real SDK scalar ABI and the native fixture's actual object view."""
import json
from tools.experiments import game_object_height_modes_1511dbc4_match as p
from tools.tests.test_game_projected_packet_draw import native_command

VIEW='''typedef struct {u8 prefix[8];f32 height;u8 middle[0x67];u8 flags;
u8 gap[8];f32 *state;u8 tail[0x20];} ObjectView1511DBC4;\n'''
def body():
 source=(p.O/'selected-source.c').read_text();a,b=p.function_span(source,p.FN);return source[a:b]
def main():
 pins=[('ptr32','sizeof(void*)==4'),('word32','sizeof(s32)==4'),('float32','sizeof(f32)==4'),
       ('byte8','sizeof(u8)==1'),('object160','sizeof(ObjectView1511DBC4)==160'),('state16','sizeof(f32[4])==16')]
 for name,off,width in [('height',8,4),('flags',0x73,1),('state',0x7c,4)]:
  pins.append((name,f'OFF(ObjectView1511DBC4,{name})=={off} && sizeof(((ObjectView1511DBC4*)0)->{name})=={width}'))
 prefix='#include <ultra64.h>\ns32 allocate_memory(s32,s32,s32,s32);\ns32 (*allocator_interface_pin)(s32,s32,s32,s32)=allocate_memory;\n'+VIEW+'void func_1511DBC4(u8*);\nvoid (*interface_pin)(u8*)=func_1511DBC4;\n'
 checks='void sdk_pins(void){\n'+''.join('switch(0){case 0:case (('+expr+')?1:0):break;}\n' for name,expr in pins)+'}\n'
 commands=json.loads((p.O/'actual-before-commands.json').read_bytes());cc=commands[1];assert cc[0]=='../ido/ido5.3_recomp/cc';cc=cc[:-3]
 results=[]
 for kind in ('IDO','native32'):
  off='#define OFF(T,M) ((u32)&((T*)0)->M)\n' if kind=='IDO' else '#define OFF(T,M) __builtin_offsetof(T,M)\n'
  for bad in (False,True):
   name='sdk-'+kind+('-wrong' if bad else '');f=p.O/(name+'.c');obj=p.O/(name+'.o');text=prefix+off+checks
   if bad:text=text.replace('OFF(ObjectView1511DBC4,state)==124','OFF(ObjectView1511DBC4,state)==128')
   f.write_bytes(text.encode());args=cc+['-o',obj.relative_to(p.C).as_posix(),f.relative_to(p.C).as_posix()] if kind=='IDO' else native_command('-O2')+['-c',str(f),'-o',str(obj)]
   q=p.subprocess.run(args,cwd=p.C if kind=='IDO' else p.R,capture_output=True,text=True);(p.O/(name+'.log')).write_bytes((q.stdout+q.stderr).encode());assert (q.returncode!=0)==bad,(name,q.stderr[-2000:])
   if bad:assert 'case' in q.stderr.lower()
   results.append(dict(label=name,exit=q.returncode,command=args,source_sha256=p.sha(f)))
 report=dict(function=p.FN,pins=len(pins),compilers=2,wrong_state_offset_controls=2,one_pointer_void_interface=True,checks=results,source_installed=False,matching_credit=0)
 (p.O/'sdk-layout.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in report.items() if k!='checks'}),flush=True)
if __name__=='__main__':main()
