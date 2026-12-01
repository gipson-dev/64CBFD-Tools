"""SDK32 semantic C screen against independently original-ISA-checked rows."""
import hashlib,json,struct,subprocess,sys
from tools.experiments import game_damped_motion_15158684_compile as r
from tools.experiments import game_damped_motion_15158684_packet as target_packet
from tools.tests import game_damped_motion_15158684_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
HEADER='#include <ultra64.h>\nextern s32 D_800BE9E4;\nextern f32 D_800BE9A4,D_800BE9A8;\nextern s32 (*D_8008AE00[])(u8 *);\nvoid func_1516972C(u8 *);\n'
RUNTIME=r'''
typedef struct {u32 tick,time,inverse,answer;u8 before[304],after[304];} Row;
extern const Row rows[ROW_COUNT];
typedef struct {u8 pad00[0x48];MotionVector15158684 position;u8 pad54[0xA4];MotionPayload15158684 motion;u8 pad128[8];} NativeOwner;
typedef char ABI[(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(Row)==624&&sizeof(NativeOwner)==304&&sizeof(MotionPayload15158684)==48&&__builtin_offsetof(NativeOwner,motion)==248&&__builtin_offsetof(MotionPayload15158684,verticalAcceleration)==40)?1:-1];
static NativeOwner owner;static u32 removed;s32 D_800BE9E4;f32 D_800BE9A4,D_800BE9A8;
s32 (*D_8008AE00[3])(u8 *)={func_15158684,0,0};
void func_1516972C(u8 *p){if(p!=(u8*)&owner)removed=2;else removed++;}
static void copybytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 getword(const void*p){u32 v;copybytes(&v,p,4);return v;}
static void putword(void*p,u32 v){copybytes(p,&v,4);}
static int run(void){u32 n,i;
 for(n=0;n<ROW_COUNT;n++){const Row*row=rows+n;s32 answer;
  copybytes(&owner,row->before,304);D_800BE9E4=(s32)row->tick;putword(&D_800BE9A4,row->time);putword(&D_800BE9A8,row->inverse);
  answer=func_15158684((u8*)&owner);
  if((u32)answer!=row->answer)return 21;
  if((u32)D_800BE9E4!=row->tick||getword(&D_800BE9A4)!=row->time||getword(&D_800BE9A8)!=row->inverse)return 22;
  for(i=0;i<304;i++)if(((u8*)&owner)[i]!=row->after[i])return 23;
  copybytes(&owner,row->before,304);((u8*)&owner)[0x10]=0;((u8*)&owner)[0x12]=0;removed=0;
  func_15158224((u8*)&owner);
  if(removed)return 24;
  if((u32)D_800BE9E4!=row->tick||getword(&D_800BE9A4)!=row->time||getword(&D_800BE9A8)!=row->inverse)return 25;
  for(i=0;i<304;i++)if(i!=0x10&&i!=0x12&&((u8*)&owner)[i]!=row->after[i])return 26;
 }return 0;
}
'''
FIELDS=(0x48,0x4C,0x50,*range(0xF8,0x128,4))
def native(blob):
 b=bytearray(blob)
 for off in FIELDS:b[off:off+4]=b[off:off+4][::-1]
 return b
def row(c):
 initial=g.fixture(c);wanted,answer=g.reference(initial,c);g.compare(c,[('original',g.truth())])
 b=bytearray(struct.pack('<4I',c.tick,c.time,c.inverse,answer));b+=native(g.data(initial,g.OWNER,304));b+=native(g.data(wanted,g.OWNER,304));assert len(b)==624
 return b
def selected_text(label):
 return (target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/(label+'-source.c')).read_text()
def extract(label):
 s=selected_text(label);a=s.index('} MotionVector15158684;')
 a=s.rfind('typedef struct',0,a);b=s.index('} MotionPayload15158684;',a)+len('} MotionPayload15158684;')
 start=s.index('s32 func_15158684(');finish=s.index('\n}',start)+2
 return s[a:b]+'\n'+s[start:finish]
def caller(label):
 s=selected_text(label);a=s.index('void func_15158224(u8 *arg0) {');b=s.index('\n}',a)+2
 text=s[a:b];assert 'D_8008AE00[callbackIndex](arg0)'in text
 return text
def main(label='selected'):
 target_packet.prepare()
 cases=list(g.corpus());blob=b''.join(row(c)for c in cases);fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob)
 asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 selected=extract(label);dispatch=caller(label);variants=[('selected',selected)]
 for name,old,new in(('wrong-damping','motion->damping','motion->verticalAcceleration'),('wrong-z-velocity','motion->velocity.z *=','motion->velocity.x *='),('wrong-previous','MotionVector15158684 previous = motion->velocity','MotionVector15158684 previous = motion->rotation'),('wrong-gravity','motion->verticalAcceleration * D_800BE9A4','motion->verticalAcceleration + D_800BE9A4'),('wrong-output','record + 0x4C','record + 0x50'),('wrong-return','return 1;','return 0;')):
  assert old in selected,(name,old);variants.append((name,selected.replace(old,new)))
 results=[]
 for name,body in variants:
  for opt in(('-O0','-O2','-O3')if name=='selected'else('-O2',)):
   src=r.O/('replay-native-'+label+'-'+name+opt+'.c');exe=src.with_suffix('');src.write_text(HEADER+body+'\n'+dispatch+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
   q=subprocess.run(native_command(opt,True)+['-fstrict-aliasing','-fno-inline','-Wno-unused-function',str(src),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True)
   (r.O/(src.stem+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not q.stderr
   assert(q.returncode==0)==(name=='selected'),(name,opt,q.returncode,q.stdout)
   results.append(dict(variant=name,optimization=opt,exit=q.returncode))
 good=r.O/('replay-native-'+label+'-selected-O2.c');bad=r.O/('replay-native-'+label+'-omitted-callback-argument.c');bad.write_text(good.read_text().replace('D_8008AE00[callbackIndex](arg0)','D_8008AE00[callbackIndex]()'))
 q=subprocess.run(native_command('-O2',True)+['-c',str(bad),'-o',str(bad.with_suffix('.o'))],cwd=r.R,capture_output=True,text=True)
 (r.O/('replay-native-'+label+'-omitted-callback-argument.log')).write_text(q.stdout+q.stderr);assert q.returncode!=0 and 'too few arguments'in q.stderr
 report=dict(function=r.FN,compared_label=label,cases=len(cases),selected_executions=len(cases)*3,native_original_C_dispatcher_executions=len(cases)*3,typed_callback_omitted_argument_compile_control=True,effective_C_controls=len(variants)-1,SDK32_UBSan_strict_aliasing_no_inline=True,complete_owner_and_all_globals_checked=True,all_rows_original_ISA_checked=True,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/('replay-semantic-native-'+label+'.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
