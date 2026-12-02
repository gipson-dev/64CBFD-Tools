"""Typed SDK32 C over the complete table and every argument/link corpus row."""
import hashlib,json,struct,subprocess
from tools.experiments import game_actor_slot_link_clearer_15060d54_compile as r
from tools.experiments import game_actor_slot_link_clearer_15060d54_packet as target_packet
from tools.tests import game_actor_slot_link_clearer_15060d54_guest as g
from tools.experiments.game_actor_slot_link_clearer_15060d54_compile import BODY
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
RUNTIME=r'''
typedef char ActorSizeCheck[sizeof(struct127)==812?1:-1];
typedef char LinkOffsetCheck[__builtin_offsetof(struct127,unk65)==101?1:-1];
typedef struct {u32 delta,seed,state[26];u8 initialLink[26],wantedLink[26];} Row;
extern const Row rows[];
struct127 D_800CC2D0[26];
__asm__(".global D_800CC5FC\n.set D_800CC5FC,D_800CC2D0+812\n.global D_800CC335\n.set D_800CC335,D_800CC2D0+101\n");
static int failure(u32 code,u32 row,u32 offset,u32 actual,u32 wanted){u32 info[5]={code,row,offset,actual,wanted};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(info),"d"(20):"memory");return code;}
static int run(void){u32 n,i,j,slot,field,want,actual;u8*p=(u8*)D_800CC2D0;
if((u32)D_800CC5FC!=(u32)D_800CC2D0+812||(u32)&D_800CC335!=(u32)D_800CC2D0+101)return 10;
for(n=0;n<ROW_COUNT;n++){const Row*row=rows+n;for(i=0;i<26*812;i++)p[i]=(u8)(i*29+row->seed*37+91);for(i=0;i<26;i++){D_800CC2D0[i].interaction_state=(s32)row->state[i];D_800CC2D0[i].unk65=row->initialLink[i];}
func_15060D54((struct127*)((u32)D_800CC2D0+row->delta));
for(i=0;i<26*812;i++){slot=i/812;field=i%812;want=field<4?(row->state[slot]>>(8*(3-field)))&255:field==101?row->wantedLink[slot]:(u8)(i*29+row->seed*37+91);j=slot*812+(field<4?3-field:field);actual=p[j];if(actual!=want)return failure(30,n,i,actual,want);}
}return 0;}
'''
def row(c):
 initial=g.fixture(c);wanted=g.reference(initial,c)
 b=struct.pack('<28I',g.u32(c.delta),c.seed,*[g.read(initial,g.BASE+i*812)for i in range(26)])
 b+=bytes(g.read(initial,g.BASE+i*812+101,1)for i in range(26))+bytes(g.read(wanted,g.BASE+i*812+101,1)for i in range(26));assert len(b)==164;return b
def main():
 target_packet.prepare()
 cases=list(g.corpus());blob=b''.join(row(c)for c in cases);fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob);asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 selected=BODY;current=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();assert selected.rstrip()in current
 variants=[('selected',selected)]
 for name,old,new in(('wrong-occupancy','interaction_state != 0','interaction_state == 0'),('wrong-link-field','unk65','unk64'),('wrong-identity',' + 1 ==',' + 0 =='),('wrong-clear','unk65 = 0;','unk65 = 1;'),('wrong-divisor','/ 0x32C','/ 0x330'),('wrong-last-slot','index < 24','index < 23')):
  assert old in selected;variants.append((name,selected.replace(old,new)))
 results=[]
 for label,body in variants:
  for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
   src=r.O/('replay-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text('#include <ultra64.h>\n#include "structs.h"\nextern struct127 D_800CC2D0[26];\n'+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
   q=subprocess.run(native_command(opt,True)+['-fstrict-aliasing','-fno-inline',str(src),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True);(r.O/('replay-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not q.stderr,(label,opt,q.stderr)
   assert(q.returncode==0)==(label=='selected'),(label,opt,q.returncode,struct.unpack('<5I',q.stdout)if len(q.stdout)==20 else q.stdout)
   if label=='selected':assert not q.stdout
   results.append(dict(variant=label,optimization=opt,exit=q.returncode))
 q=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,actual_typed_C=True,SDK32_UBSan_strict_aliasing_no_inline=True,all26_actor_records_every_byte_checked=True,actual_symbol_views_alias_verified=True,struct_stride_and_link_offset_static_assertions=True,full32_wrapped_argument_differences=True,effective_C_controls=6,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
