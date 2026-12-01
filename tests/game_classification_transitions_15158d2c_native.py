"""Extracted SDK32 C, complete public end states and exact record snapshots."""
import hashlib,json,struct,subprocess
from tools.experiments import game_classification_transitions_15158d2c_compile as r
from tools.experiments import game_classification_transitions_15158d2c_packet as target_packet
from tools.tests import game_classification_transitions_15158d2c_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
HEADER='#include <ultra64.h>\n'
RUNTIME=r'''
typedef struct {u32 target,count,args[3];u8 record[88];} Call;
typedef struct {u32 seed,mutation,count;Call calls[33];u8 before[1588],after[1588];} Row;
extern const Row rows[ROW_COUNT];
typedef struct {u8 pad[20];f32 x,y,z;u8 tail[480];} Actor;
typedef char ABI[(sizeof(void*)==4&&sizeof(Row)==6752&&sizeof(Call)==108&&sizeof(OwnerEffectRecord15158BD0)==88&&sizeof(Actor)==512)?1:-1];
static OwnerEffectRecord15158BD0 object;static Actor actors[2];static s8 transitions[5][28];
u32 D_800A6200[28][2];s8 *D_8008B02C[5];void(*D_8008AFD0[23])(OwnerEffectRecord15158BD0*);
static const Row*current;static u32 ordinal,error;
static void copybytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 word(const void*p){u32 v;copybytes(&v,p,4);return v;}
static void putword(void*p,u32 v){copybytes(p,&v,4);}
static u32 address(const void*p);
static void packed_record(u8*out){copybytes(out,&object,88);putword(out+24,address(object.owner));}
static void effect(void){u32 i,j,row;u8*p=(u8*)&object;
 if(current->mutation&1){
  object.owner=(u8*)&actors[(ordinal&1)?1:0];object.classification=(object.classification+1)%5;object.enabled^=1;
  for(i=0;i<5;i++)p[0x2C+i]=(ordinal+i+current->seed)%(i<3?3:i==3?4:5);
  for(row=0;row<2;row++)for(i=0;i<3;i++){const u32 values[6]={0,0x80000000u,0x7FC12345u,0x7F812345u,0x3F800000u,1};putword((u8*)&actors[row]+20+i*4,values[(ordinal+i+current->seed)%6]);}
 }
 if(current->mutation&2){
  j=(ordinal*7+current->seed)%28;D_800A6200[j][0]=(ordinal&1)?0xFFFFFFFFu:0;D_800A6200[j][1]=(ordinal%3)?0xFFFFFFFFu:0;
  for(row=0;row<5;row++){D_8008B02C[row]=transitions[(row+ordinal)%5];transitions[row][j]=(ordinal%4)?(s8)((ordinal+row)%23):-1;}
 }
}
static void handler(u32 id,OwnerEffectRecord15158BD0*o);
#define HANDLER(i) static void h##i(OwnerEffectRecord15158BD0*o){handler(i,o);}
HANDLER(0) HANDLER(1) HANDLER(2) HANDLER(3) HANDLER(4) HANDLER(5) HANDLER(6) HANDLER(7) HANDLER(8) HANDLER(9) HANDLER(10) HANDLER(11) HANDLER(12) HANDLER(13) HANDLER(14) HANDLER(15) HANDLER(16) HANDLER(17) HANDLER(18) HANDLER(19) HANDLER(20) HANDLER(21) HANDLER(22)
static void(*handlers[23])(OwnerEffectRecord15158BD0*)={h0,h1,h2,h3,h4,h5,h6,h7,h8,h9,h10,h11,h12,h13,h14,h15,h16,h17,h18,h19,h20,h21,h22};
static u32 address(const void*p){u32 a=(u32)p,i;
 if(a>=(u32)&object&&a<(u32)&object+88)return 0x30000u+a-(u32)&object;
 if(a>=(u32)&actors[0]&&a<(u32)&actors[0]+512)return 0x50000u+a-(u32)&actors[0];
 if(a>=(u32)&actors[1]&&a<(u32)&actors[1]+512)return 0x60000u+a-(u32)&actors[1];
 if(a>=(u32)transitions&&a<(u32)transitions+140)return 0x800A62E0u+a-(u32)transitions;
 for(i=0;i<23;i++)if(p==(void*)handlers[i])return 0x15200000u+i*4;
 return a;
}
static void record(u32 target,u32 count,const u32*a){u32 i;u8 packed[88];const Call*c;
 if(ordinal>=current->count){error=1;return;}c=current->calls+ordinal;
 if(c->target!=target||c->count!=count)error=2;
 for(i=0;i<count;i++)if(c->args[i]!=a[i])error=3;
 packed_record(packed);for(i=0;i<88;i++)if(packed[i]!=c->record[i])error=4;
 ordinal++;
}
static void after(void){effect();if(current->mutation&2)D_8008AFD0[ordinal%23]=handlers[(ordinal+current->seed)%23];}
static s32 classify(u32 index,void*a,u32 b,u32 c){u32 args[3]={address(a),b,c};u32 n;
 const u32 ids[5]={0x15159084u,0x15159120u,0x15159184u,0x15159230u,0x151592B8u};
 record(ids[index],index==3?3:2,args);n=(current->seed/(1+index*3))%(index<3?2:index==3?3:5);after();return(s32)(0xABCD0000u|n);
}
s32 func_15159084(u8*a,u8 b){return classify(0,a,b,0);}
s32 func_15159120(u8*a,u8 b){return classify(1,a,b,0);}
s32 func_15159184(u8*a,u8 b){return classify(2,a,b,0);}
s32 func_15159230(u8*a,f32*b,u8 c){return classify(3,a,address(b),c);}
s32 func_151592B8(u8*a,u8 b){return classify(4,a,b,0);}
static void handler(u32 id,OwnerEffectRecord15158BD0*o){u32 args[1]={address(o)};record(0x15200000u+id*4,1,args);after();}
static void setup(void){u32 i;const u8*p=current->before;
 copybytes(&object,p,88);object.owner=(u8*)&actors[(word(p+24)==0x60000u)?1:0];
 copybytes(actors,p+88,1024);copybytes(D_800A6200,p+1112,224);copybytes(transitions,p+1356,140);
 for(i=0;i<5;i++)D_8008B02C[i]=transitions[(word(p+1336+i*4)-0x800A62E0u)/28];
 for(i=0;i<23;i++)D_8008AFD0[i]=handlers[(word(p+1496+i*4)-0x15200000u)/4];
 ordinal=error=0;
}
static void packed_state(u8*p){u32 i;packed_record(p);copybytes(p+88,actors,1024);copybytes(p+1112,D_800A6200,224);copybytes(p+1356,transitions,140);
 for(i=0;i<5;i++)putword(p+1336+i*4,address(D_8008B02C[i]));for(i=0;i<23;i++)putword(p+1496+i*4,address((void*)D_8008AFD0[i]));
}
static int run(void){u32 n,i;u8 packed[1588];
 for(n=0;n<ROW_COUNT;n++){current=rows+n;setup();func_15158D2C(&object);
  if(error||ordinal!=current->count)return 21;packed_state(packed);for(i=0;i<1588;i++)if(packed[i]!=current->after[i])return 22;
 }return 0;
}
'''
def native(blob,offsets):
 b=bytearray(blob)
 for off in offsets:b[off:off+4]=b[off:off+4][::-1]
 return b
RECORD_WORDS=(0x10,0x14,0x18,0x20,0x24,0x28)
def native_record(blob):return native(blob,RECORD_WORDS)
def state(m):
 out=bytearray()
 for base,n in g.RANGES:
  offsets=RECORD_WORDS if base==g.RECORD else(20,24,28)if base in(g.A,g.B)else range(0,n,4)if base in(g.RULES,g.SELECT,g.CALLS)else()
  out+=native(g.data(m,base,n),offsets)
 assert len(out)==1588;return out
def row(c):
 initial=g.fixture(c);wanted,calls,snapshots=g.reference(initial,c);g.compare(c,[('original',g.truth())]);assert len(calls)<=33 and not c.broad
 b=bytearray(struct.pack('<3I',c.seed,c.mutation,len(calls)))
 for i in range(33):
  t,a=calls[i]if i<len(calls)else(0,());b+=struct.pack('<5I',t,len(a),*a,*([0]*(3-len(a))))
  b+=native_record(snapshots[i])if i<len(snapshots)else bytes(88)
 b+=state(initial);b+=state(wanted);assert len(b)==6752;return b
def selected_text():return (target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text()
def extract():
 s=selected_text();e=s.index('} OwnerEffectRecord15158BD0;')+len('} OwnerEffectRecord15158BD0;');a=s.rfind('typedef struct',0,e)
 start=s.index('s32 func_15159084(u8 *, u8);');fn=s.index('void func_15158D2C(');end=s.index('\n}',fn)+2
 return s[a:e]+'\n'+s[start:end]
def main():
 target_packet.prepare()
 cases=list(g.corpus());blob=b''.join(row(c)for c in cases);fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob)
 asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 selected=extract();variants=[('selected',selected)]
 for label,old,new in(('wrong-old-snapshot','previous1 = record->class1','previous1 = record->class2'),('wrong-old-mask','previous2 + 6','previous2 + 7'),('wrong-new-mask','record->class3 + 9','record->class3 + 10'),('cached-selector','D_8008B02C[record->classification]','D_8008B02C[0]'),('wrong-bound','index != 28','index != 27'),('wrong-vector','record->y = *(f32 *)(record->owner + 0x18)','record->y = *(f32 *)(record->owner + 0x14)'),('wrong-helper-mode','func_15159084(record->owner, record->classification)','func_15159084(record->owner, 0)')):
  assert old in selected,(label,old);variants.append((label,selected.replace(old,new)))
 results=[]
 for label,body in variants:
  for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
   src=r.O/('replay-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text(HEADER+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
   q=subprocess.run(native_command(opt,True)+['-fstrict-aliasing','-fno-inline',str(src),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True)
   (r.O/('replay-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not q.stderr
   assert(q.returncode==0)==(label=='selected'),(label,opt,q.returncode,q.stdout)
   results.append(dict(variant=label,optimization=opt,exit=q.returncode))
 report=dict(function=r.FN,cases=len(cases),selected_executions=len(cases)*3,effective_C_controls=len(variants)-1,actual_selected_C_extracted=True,SDK32_UBSan_strict_aliasing_no_inline=True,complete_record_actor_rule_selector_transition_and_handler_bytes_checked=True,exact_record_pre_provider_snapshots=True,all_rows_original_ISA_checked=True,initialized_codes_and_valid_selectors=True,void_return_not_fabricated=True,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
