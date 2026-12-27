"""Actual typed SDK32 matrix-pulse C under three optimization levels and UBSan."""
import hashlib,json,re,struct,subprocess
from tools.experiments import game_actor_matrix_pulse_1512d070_compile as r
from tools.experiments import game_actor_matrix_pulse_1512d070_packet as target_packet
from tools.tests import game_actor_matrix_pulse_1512d070_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
RUNTIME=r'''
typedef struct {u8 pad0[0x2C];u32 flags;u8 pad30[0x20C];u8 active,slot,pad23E[0x5A];s16 half;u8 pad29A[0x356];u32 state;u8 pad5F4[0x1BC];f32 angle,delta;u8 pad7B8[0x20];f32 velocity,amplitude;u8 pad7E0[0x120];} Actor;
typedef char SizeCheck[sizeof(Actor)==2304&&sizeof(Mtx)==64&&sizeof(void*)==4?1:-1];
typedef char ActiveOffset[__builtin_offsetof(Actor,active)==0x23C?1:-1];
typedef char HalfOffset[__builtin_offsetof(Actor,half)==0x298?1:-1];
typedef char StateOffset[__builtin_offsetof(Actor,state)==0x5F0?1:-1];
typedef char AngleOffset[__builtin_offsetof(Actor,angle)==0x7B0?1:-1];
typedef char AmplitudeOffset[__builtin_offsetof(Actor,amplitude)==0x7DC?1:-1];
typedef char SignatureCheck[__builtin_types_compatible_p(__typeof__(&func_1512D070),void(*)(u8*))?1:-1];
typedef struct {u32 mutation,first,second,initialPage,wantedPage,initialTicks,wantedTicks,beforeConstants[7],afterConstants[7],beforeTable[4],afterTable[4],wantedCalls,wantedCallHash,wantedPacketHash;u8 actorBefore[2304],actorAfter[2304],banksBefore[1024],banksAfter[1024];} Row;
extern const Row rows[];
static Actor actor __attribute__((section(".test_actor")));
static Mtx bankA[4] __attribute__((section(".test_bank_a")));
static Mtx bankB[4] __attribute__((section(".test_bank_b")));
static Mtx bankC[4] __attribute__((section(".test_bank_c")));
static Mtx bankD[4] __attribute__((section(".test_bank_d")));
s32 D_800BE9E4;u8 D_800BE9C0;Mtx *D_800DC2A0[4];
f32 D_800A36C0,D_800A36C4,D_800A36C8,D_800A36CC,D_800A36D0,D_800A36D4,D_800A36D8;
static f32 *constants[7]={&D_800A36C0,&D_800A36C4,&D_800A36C8,&D_800A36CC,&D_800A36D0,&D_800A36D4,&D_800A36D8};
static Mtx *banks[4]={bankA,bankB,bankC,bankD};
static const Row *row;static u32 calls,callHash,packetHash,error;static f32 (*currentMatrix)[4];static Mtx *currentFixed;
static f32 real(u32 b){union{u32 b;f32 f;}v;v.b=b;return v.f;}
static u32 word(f32 f){union{u32 b;f32 f;}v;v.f=f;return v.b;}
static void note(u32 v){callHash=(callHash^v)*16777619u;}
static void packet(u32 v){packetHash=(packetHash^v)*16777619u;}
static void effect(u32 stage){u32 i;
if(row->mutation&1){actor.angle=.25f*(f32)stage;actor.amplitude=((f32)stage-3.f)*.0625f;actor.velocity=-.125f;}
if(row->mutation&2){D_800BE9C0=(u8)((row->initialPage+stage)%4);D_800BE9E4=(s32)stage+1;for(i=0;i<7;i++)*constants[i]=(f32)(i+1)*.03125f;}
if(row->mutation&4){actor.slot=(u8)((row->actorBefore[0x23D]+stage)%3);actor.active=(u8)(stage&1);if(stage==5)for(i=0;i<4;i++)D_800DC2A0[i]=row->beforeTable[0]==row->beforeTable[1]?bankA:banks[(i+1)%4];}}
void func_150495B0(f32 *position,f32 target,f32 *velocity,f32 strength,f32 damping,f32 delta){
calls++;note(0x150495B0u);note((u32)position);note(word(target));note((u32)velocity);note(word(strength));note(word(damping));note(word(delta));
if(position!=&actor.amplitude||velocity!=&actor.velocity||word(strength)!=0x3E4CCCCDu)error=1;
spring_impl(position,target,velocity,strength,damping,delta);effect(1);}
void guMtxIdentF(f32 matrix[4][4]){u32 i,j;
calls++;note(0x150A7BC0u);note(0xE0000038u);currentMatrix=matrix;
if((u32)matrix%__alignof__(f32))error=2;for(i=0;i<4;i++)for(j=0;j<4;j++)matrix[i][j]=i==j?1.f:0.f;effect(2);}
f32 func_150AD78C(f32 angle){calls++;note(0x150AD78Cu);note(word(angle));effect(3);return real(row->first);}
f32 func_150AD780(f32 angle){calls++;note(0x150AD780u);note(word(angle));effect(4);return real(row->second);}
void guMtxF2L(f32 matrix[4][4],Mtx *fixed){u32 i;
calls++;note(0x150A7790u);note(0xE0000038u);note(0xE0000078u);if(matrix!=currentMatrix||((u32)fixed%__alignof__(Mtx))||fixed==(Mtx*)matrix)error=3;currentFixed=fixed;
for(i=0;i<16;i++){u32 w=word(matrix[i/4][i%4]);packet(w);fixed->m[i/4][i%4]=(s32)w;}effect(5);}
void guMtxCatL(Mtx *first,Mtx *second,Mtx *output){u32 i,p=(u32)first,valid=0;
calls++;note(0x151F00E0u);note(p);note(0xE0000078u);note((u32)output);
for(i=0;i<4;i++)if(p>=(u32)banks[i]&&p+64<=(u32)banks[i]+256&&(p-(u32)banks[i])%64==0)valid=1;
if(!valid||second!=currentFixed||first!=output){error=4;return;}
for(i=0;i<16;i++){u32 w=(u32)second->m[i/4][i%4];packet(w);output->m[i/4][i%4]=(s32)w;}effect(6);}
static int failure(u32 code,u32 n,u32 off,u32 actual,u32 wanted){u32 info[5]={code,n,off,actual,wanted};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(info),"d"(20):"memory");return code;}
static int run(void){u32 n,i,b;u8 *bytes;
if(sizeof(Row)!=6784||(u32)&actor!=0x30000u||(u32)bankA!=0x50000u||(u32)bankB!=0x51000u||(u32)bankC!=0x52000u||(u32)bankD!=0x53000u)return 10;
for(n=0;n<ROW_COUNT;n++){row=rows+n;bytes=(u8*)&actor;for(i=0;i<2304;i++)bytes[i]=row->actorBefore[i];
for(b=0;b<4;b++){bytes=(u8*)banks[b];for(i=0;i<256;i++)bytes[i]=row->banksBefore[b*256+i];D_800DC2A0[b]=(Mtx*)row->beforeTable[b];}
for(i=0;i<7;i++)*constants[i]=real(row->beforeConstants[i]);D_800BE9E4=(s32)row->initialTicks;D_800BE9C0=(u8)row->initialPage;
calls=error=0;callHash=packetHash=2166136261u;currentMatrix=0;currentFixed=0;func_1512D070((u8*)&actor);
if(error)return failure(19,n,0,error,0);
if(calls!=row->wantedCalls||callHash!=row->wantedCallHash)return failure(20,n,calls,callHash,row->wantedCallHash);
if(packetHash!=row->wantedPacketHash)return failure(21,n,0,packetHash,row->wantedPacketHash);
if(D_800BE9C0!=row->wantedPage||(u32)D_800BE9E4!=row->wantedTicks)return failure(22,n,0,D_800BE9C0,row->wantedPage);
for(i=0;i<7;i++)if(word(*constants[i])!=row->afterConstants[i])return failure(23,n,i,word(*constants[i]),row->afterConstants[i]);
for(b=0;b<4;b++){if((u32)D_800DC2A0[b]!=row->afterTable[b])return failure(24,n,b,(u32)D_800DC2A0[b],row->afterTable[b]);bytes=(u8*)banks[b];for(i=0;i<256;i++)if(bytes[i]!=row->banksAfter[b*256+i])return failure(30,n,b*256+i,bytes[i],row->banksAfter[b*256+i]);}
bytes=(u8*)&actor;for(i=0;i<2304;i++)if(bytes[i]!=row->actorAfter[i])return failure(31,n,i,bytes[i],row->actorAfter[i]);
}return 0;}
'''
FIELDS=(0x2c,0x5f0,0x7b0,0x7b4,0x7d8,0x7dc)
def little_actor(memory):
 out=bytearray(g.data(memory,g.ACTOR,g.SIZE))
 for off in FIELDS:out[off:off+4]=out[off:off+4][::-1]
 out[0x298:0x29a]=out[0x298:0x29a][::-1];return bytes(out)
def little_banks(memory):return b''.join(g.data(memory,base+i,4)[::-1]for base in g.BANKS for i in range(0,256,4))
def hash_words(values):
 h=2166136261
 for v in values:h=((h^v)*16777619)&0xffffffff
 return h
def packed(c):
 initial=g.fixture(c);want,calls,observations=g.reference(initial,c);matrix,fixed=g.private(c);words=[]
 for target,args in calls:
  words.append(target)
  for value in args:words.append(0xe0000038 if value==matrix else 0xe0000078 if value==fixed else value)
 packet=[]
 for observation in observations:
  if isinstance(observation,bytes):packet.extend(struct.unpack('>16I',observation))
  else:packet.extend(observation)
 prefix=[c.mutation,c.first,c.second,g.read(initial,g.PAGE,1),g.read(want,g.PAGE,1),g.read(initial,g.TICKS),g.read(want,g.TICKS)]
 prefix += [g.read(initial,p)for p in g.CONSTANTS]+[g.read(want,p)for p in g.CONSTANTS]
 prefix += [g.read(initial,g.TABLE+4*i)for i in range(4)]+[g.read(want,g.TABLE+4*i)for i in range(4)]
 prefix += [len(calls),hash_words(words),hash_words(packet)];assert len(prefix)==32
 blob=struct.pack('<32I',*prefix)+little_actor(initial)+little_actor(want)+little_banks(initial)+little_banks(want);assert len(blob)==6784;return blob
def main():
 target_packet.prepare()
 text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();assert text==r.BODY
 return replay(text, target_packet.installed())

def replay(text, installed):
 start=text.index('extern f32 D_800A36C0')
 body=text[start:text.index('\n}',text.index('void func_1512D070(',start))+2]
 helper=(r.B/'conker/src/game/generated_76A60.c').read_text();start=helper.index('void func_150495B0(');end=helper.index('\n}',start)+2;helper=helper[start:end].replace('void func_150495B0(','static void spring_impl(',1)
 cases=[c for c in g.corpus()if not c.real];blob=b''.join(packed(c)for c in cases);fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob)
 asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 variants=[('selected',body)]
 for label,old,new in (('wrong-phase-flag','0x80000','0x40000'),('wrong-exact-exclusion','!= 0x40000','== 0x40000'),('wrong-trig-entry','scale = func_150AD78C(','scale = func_150AD780('),('wrong-diagonal','matrix[1][1]','matrix[1][2]'),('wrong-destination-slot','actor[0x23D]','actor[0x23C]'),('wrong-spring-delta','*(f32 *)(actor + 0x7B4)','0.0f')):
  assert old in body;variants.append((label,body.replace(old,new)))
 results=[]
 for label,source in variants:
  for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
   src=r.O/('replay-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text('#include <ultra64.h>\nextern s32 D_800BE9E4;\n'+source+'\n'+helper+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
   command=native_command(opt,True)+['-fstrict-aliasing','-fno-inline','-Wl,--section-start=.test_actor=0x30000','-Wl,--section-start=.test_bank_a=0x50000','-Wl,--section-start=.test_bank_b=0x51000','-Wl,--section-start=.test_bank_c=0x52000','-Wl,--section-start=.test_bank_d=0x53000',str(src),str(asm),'-o',str(exe)]
   q=subprocess.run(command,cwd=r.R,capture_output=True,text=True);(r.O/('replay-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
   q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not q.stderr,(label,opt,q.stderr)
   assert(q.returncode==0)==(label=='selected'),(label,opt,q.returncode,struct.unpack('<5I',q.stdout)if len(q.stdout)==20 else q.stdout)
   if label=='selected':assert not q.stdout
   results.append(dict(variant=label,optimization=opt,exit=q.returncode))
 q=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,typed_actual_SDK32_C=True,UBSan_strict_aliasing_no_inline=True,actor_and_Mtx_layout_offsets_widths_and_signature_statically_checked=True,real_mapped_actor_and_sixteen_typed_Mtx_objects=True,actual_recovered_spring_C_body_executed=True,all2304_actor_bytes_and1024_matrix_bank_bytes_checked=True,all_constants_ticks_page_and_table_pointers_checked=True,call_arguments_and_private_packet_hashes_checked=True,provider_mutation_modes=8,output_table_alias_placements=3,effective_C_controls=6,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=installed,matching_credit=0,scope='Finite typed actor state and finite opaque trig returns. Native identity/convert/concatenate providers validate SDK pointer roles and matrix packets; conversion and concatenation use a deterministic bit-packet copy, not the hardware fixed-matrix arithmetic. Original converter/trig/spring bodies are exercised separately in guest tests.')
 (r.O/'replay-native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
