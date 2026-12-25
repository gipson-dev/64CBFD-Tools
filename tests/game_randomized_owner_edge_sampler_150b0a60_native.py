"""Run actual six-argument SDK32 C at O0/O2/O3 with typed floating storage."""
import hashlib,json,struct,subprocess
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_compile as r
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_packet as target_packet
from tools.tests import game_randomized_owner_edge_sampler_150b0a60_guest as g
from tools.experiments.game_randomized_owner_edge_sampler_150b0a60_compile import BODY
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
RUNTIME=r'''
typedef char PointerCheck[sizeof(void*)==4?1:-1];
typedef char FloatCheck[sizeof(f32)==4?1:-1];
typedef char HeadingCheck[sizeof(s16)==2?1:-1];
typedef char SignatureCheck[__builtin_types_compatible_p(__typeof__(&func_150B0A60),void(*)(u8*,u8*,f32*,f32*,f32*,s16*))?1:-1];
typedef struct {u32 args[5],randoms[2],mutation;u8 before[3072],after[3072];s16 heading_before,heading_after;} Row;
extern const Row rows[];
static f32 arena[768];static s16 currentHeading;static const Row *row;static u32 calls,error;
f32 D_8009F870;
static f32 real(u32 b){union{u32 b;f32 f;}v;v.b=b;return v.f;}
static f32 *field(u32 offset){return arena+offset/4;}
f32 func_150ADA68(void){u32 n=calls++;u32 owner=row->args[0],context=row->args[1],forward=row->args[2],side=row->args[3],pos=row->args[4];
if(n>1){error=1;return 0;}
if(row->mutation&1){*field(owner+20)=31.5f+(f32)n;*field(owner+28)=-41.25f-(f32)n;*field(owner+64)=90.0f;*field(context+280)=-17.25f+(f32)n;D_8009F870=3.0f;}
if(row->mutation&2){*field(forward)=-0.75f;*field(forward+4)=0.25f;*field(side)=1.25f;*field(side+4)=-0.5f;}
if(row->mutation&4){*field(pos)=7.5f;*field(pos+4)=-8.25f;*field(pos+8)=9.75f;}
if(row->mutation&8)currentHeading=(s16)(0x7FE0+n);
return real(row->randoms[n]);}
static int failure(u32 code,u32 number,u32 offset,u32 actual,u32 wanted){u32 info[5]={code,number,offset,actual,wanted};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(info),"d"(20):"memory");return code;}
static int run(void){u32 n,i;u8 *bytes=(u8*)arena;
for(n=0;n<ROW_COUNT;n++){row=rows+n;for(i=0;i<3072;i++)bytes[i]=row->before[i];calls=error=0;currentHeading=row->heading_before;D_8009F870=real(0x3F360B61);
func_150B0A60(bytes+row->args[0],bytes+row->args[1],field(row->args[2]),field(row->args[3]),field(row->args[4]),&currentHeading);
if(error||calls!=2)return failure(20,n,0,calls,2);
if(currentHeading!=row->heading_after)return failure(21,n,0,(u16)currentHeading,(u16)row->heading_after);
for(i=0;i<3072;i++)if(bytes[i]!=row->after[i])return failure(30,n,i,bytes[i],row->after[i]);
}return 0;}
'''
def little_arena(m):
 return b''.join(g.data(m,g.ARENA+i,4)[::-1]for i in range(0,g.SIZE,4))
def packed(c):
 initial=g.fixture(c);wanted,_,_=g.reference(initial,c);args=g.addresses(c);heading=args[5]
 assert heading==g.ARENA+0x8C0
 wanted=dict(wanted)
 for i in range(4):wanted[heading+i]=initial[heading+i]
 blob=struct.pack('<8I',*[p-g.ARENA for p in args[:5]],c.first,c.second,c.mutation)
 blob+=little_arena(initial)+little_arena(wanted)+struct.pack('<2h',g.s16(g.read(initial,heading,2)),g.s16(g.read(g.reference(initial,c)[0],heading,2)))
 assert len(blob)==6180;return blob
def main():
 target_packet.prepare()
 return exercise(BODY, target_packet.installed())

def exercise(source, installed):
 cases=[c for c in g.corpus()if not c.mode and c.alias<10];blob=b''.join(packed(c)for c in cases);fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob)
 asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 variants=[('selected',source)]
 for name,a,b in(('wrong-first-range','* 248.0f','* 246.0f'),('wrong-heading-step','*heading += 64','*heading += 63'),('wrong-height','position[1] = 0.0f','position[1] = 1.0f'),('wrong-X-field','owner + 0x14','owner + 0x18'),('lost-second-helper','func_150ADA68() + -0.5f','0.0f'),('wrong-region-boundary','edge < 122.0f','edge < 121.0f')):
  assert a in source;variants.append((name,source.replace(a,b)))
 results=[]
 for label,body in variants:
  for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
   src=r.O/('replay-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text('#include <ultra64.h>\n'+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
   q=subprocess.run(native_command(opt,True)+['-fstrict-aliasing','-fno-inline',str(src),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True);(r.O/('replay-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not q.stderr,(label,opt,q.stderr)
   assert(q.returncode==0)==(label=='selected'),(label,opt,q.returncode,struct.unpack('<5I',q.stdout)if len(q.stdout)==20 else q.stdout)
   if label=='selected':assert not q.stdout
   results.append(dict(variant=label,optimization=opt,exit=q.returncode))
 q=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,actual_typed_C=True,SDK32_UBSan_strict_aliasing_no_inline=True,typed_float_array_storage_and_separate_s16_heading=True,six_argument_signature_static_assertion=True,all_arena_bytes_checked=True,alias_placements=10,helper_mutation_modes=16,effective_C_controls=6,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=installed,matching_credit=0,scope='Finite FP values with representable signed-word heading conversion; mixed s16/float overlaps are guest-only instruction cases')
 (r.O/'replay-native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
