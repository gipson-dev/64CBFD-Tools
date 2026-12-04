"""Pin the actual SDK widths and the target's precise group/object native32 views."""
import json,re
from tools.experiments import game_object_group_callbacks_15113e54_match as p
from tools.tests.test_game_projected_packet_draw import native_command
VIEW='''typedef struct {u8 pad00[0x12];s16 current;u8 pad14[0x24];void (*callback)(u8*);s32 rate;u8 pad40[0x1A];s16 x,y,z;u8 pad60[0xE];u8 dead,flags;u8 pad70[3];u8 status;u8 pad74[8];s32 step,value,origin;u8 tail88[0x18];} CallbackRecord15113E54;
'''
def body():
 text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]
def group_type():
 text=(p.O/'selected-source.c').read_text();hits=re.findall(r'typedef struct \{[^{}]*\}\s*ObjectCallbackGroup13D350;',text);assert len(hits)==1;return hits[0]+'\n'
def main():
 pins=[('ptr32','sizeof(void*)==4'),('word32','sizeof(s32)==4 && sizeof(u32)==4'),('half16','sizeof(s16)==2 && sizeof(u16)==2'),('byte8','sizeof(u8)==1'),('group24','sizeof(ObjectCallbackGroup13D350)==24'),('count2','OFF(ObjectCallbackGroup13D350,count)==2'),('keys8','OFF(ObjectCallbackGroup13D350,keys)==8 && sizeof(((ObjectCallbackGroup13D350*)0)->keys)==16'),('record160','sizeof(CallbackRecord15113E54)==0xA0'),('callback38','OFF(CallbackRecord15113E54,callback)==0x38'),('x5A','OFF(CallbackRecord15113E54,x)==0x5A'),('y5C','OFF(CallbackRecord15113E54,y)==0x5C'),('z5E','OFF(CallbackRecord15113E54,z)==0x5E'),('dead6E','OFF(CallbackRecord15113E54,dead)==0x6E'),('flags6F','OFF(CallbackRecord15113E54,flags)==0x6F'),('value80','OFF(CallbackRecord15113E54,value)==0x80'),('current12','OFF(CallbackRecord15113E54,current)==0x12'),('rate3C','OFF(CallbackRecord15113E54,rate)==0x3C'),('status73','OFF(CallbackRecord15113E54,status)==0x73'),('step7C','OFF(CallbackRecord15113E54,step)==0x7C'),('origin84','OFF(CallbackRecord15113E54,origin)==0x84'),('s16signed','(s16)0xFFFF == -1'),('wrap_sub','(s32)((u32)0-(u32)1)==-1')]
 prefix='#include <ultra64.h>\n'+group_type()+VIEW+'void func_15113E54(s32);void (*ABI_pin)(s32)=func_15113E54;\n'
 checks='void pins(void){\n'+''.join('switch(0){case 0:case (('+expr+')?1:0):break;}\n' for _,expr in pins)+'}\n';cc=json.loads((p.O/'actual-counted-before-commands.json').read_bytes())[1][:-3];results=[]
 for kind in ('IDO','native32'):
  off='#define OFF(T,M) ((u32)&((T*)0)->M)\n' if kind=='IDO' else '#define OFF(T,M) __builtin_offsetof(T,M)\n'
  for bad in (False,True):
   label='sdk-v3-'+kind+('-wrong' if bad else '');text=prefix+off+checks
   if bad:text=text.replace('OFF(ObjectCallbackGroup13D350,keys)==8','OFF(ObjectCallbackGroup13D350,keys)==10')
   path=p.O/(label+'.c');obj=p.O/(label+'.o');path.write_bytes(text.encode());args=cc+['-o',obj.relative_to(p.C).as_posix(),path.relative_to(p.C).as_posix()] if kind=='IDO' else native_command('-O2')+['-fstrict-flex-arrays=3','-c',str(path),'-o',str(obj)]
   q=p.subprocess.run(args,cwd=p.C if kind=='IDO' else p.R,capture_output=True,text=True);(p.O/(label+'.log')).write_bytes((q.stdout+q.stderr).encode());assert (q.returncode!=0)==bad,(label,q.stderr[-2500:])
   if bad:assert 'case' in q.stderr.lower()
   results.append(dict(label=label,exit=q.returncode,source_sha256=p.sha(path),command=args))
 out=dict(function=p.FN,pins=len(pins),compilers=2,wrong_group_key_offset_controls=2,one_word_void_target_interface=True,one_pointer_callback_type_layout=True,actual_callback_provider_arity_gate='pending',native_type_alignment_not_claimed_equal_to_R4300=True,checks=results,source_installed=False,matching_credit=0)
 (p.O/'sdk-layout.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in out.items() if k!='checks'}),flush=True)
if __name__=='__main__':main()
