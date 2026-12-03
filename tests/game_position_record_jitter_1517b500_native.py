"""N191 SDK32 real-object native runs with explicit endian projection."""
import struct,subprocess
from dataclasses import astuple
from tools.experiments import game_position_record_jitter_1517b500_compile as q
from tools.tests import game_position_record_jitter_1517b500_guest as g
from tools.tests.test_game_projected_packet_draw import native_command

def digest(m):
 h=2166136261
 for a,n in g.REGIONS:
  for p in range(a-4,a+n+4):h=((h^m[p])*16777619)&0xffffffff
 return h

def calls_hash(observations):
 h=2166136261
 for obs in observations:
  for v in (1,*obs):h=((h^v)*16777619)&0xffffffff
 return h

def main():
 cases=[c for c in g.corpus() if c.counter_alias==0 and c.out_alias in (0,1)]
 blob=bytearray()
 for c in cases:
  after,calls,observations=g.reference(g.fixture(c),c)
  blob.extend(struct.pack('<16I',*(g.U(v) for v in (*astuple(c),digest(after),calls_hash(observations),len(calls)))))
 rows=q.O/'native-rows.bin';rows.write_bytes(blob);asm=q.O/'native-rows.S'
 asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+rows.relative_to(q.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 text=(q.O/'selected-source.c').read_text();a=text.index('typedef struct {\n    s16 position[3];');b=text.index('} PositionRecord1A89B0;',a)+len('} PositionRecord1A89B0;');view=text[a:b]
 header='''#include <ultra64.h>
'''+view+'''
struct InputStorage {u8 pre[4];PositionRecord1A89B0 records[4];u8 tail[8];u8 post[4];};
struct OutputData {s16 position[3];u8 tail[58];};
struct OutputStorage {u8 pre[4];struct OutputData value;u8 post[4];};
struct WordStorage {u8 pre[4];s32 value;u8 post[4];};
struct TableStorage {u8 pre[4];u8 bytes[2560];u8 post[4];};
extern struct TableStorage table_storage;
#define D_80095CE1 (table_storage.bytes)
s32 func_151EF610(void);
s32 func_1517B500(PositionRecord1A89B0 *,s16 *,s32 *,u8 *);
'''
 (q.O/'native-view.h').write_text(header)
 fixture=r'''#include "native-view.h"
struct Row {u32 byte,index,limit,counter,r1,r2,mode,out_alias,counter_alias,seed,phase,real,caller,digest,calls_hash,calls;};
extern const struct Row fixture_rows[];
static struct InputStorage input_storage;
static struct OutputStorage output_storage;
static struct WordStorage counter_storage,marker_storage,rng_storage;
struct TableStorage table_storage;
static const struct Row*c;
static PositionRecord1A89B0*input;
static s16*output;
static u32 ordinal,callhash;
static u8*input_bytes(void){return (u8*)&input_storage+4;}
static u8*output_bytes(void){return (u8*)&output_storage+4;}
static u8 input_byte(u32 off){
 if(off<56&&off%14<6){u32 v=(u16)input_storage.records[off/14].position[(off%14)/2];return (u8)(v>>((off&1)?0:8));}
 return input_bytes()[off];}
static void input_byte_store(u32 off,u8 byte){
 if(off<56&&off%14<6){s16*p=&input_storage.records[off/14].position[(off%14)/2];u32 v=(u16)*p;
  v=(off&1)?((v&0xFF00u)|byte):((v&255u)|((u32)byte<<8));*p=(s16)v;
 }else input_bytes()[off]=byte;}
static u8 alpha_byte(void){return c->out_alias?input_byte(15):output_bytes()[15];}
static void alpha_xor(void){if(c->out_alias)input_byte_store(15,(u8)(input_byte(15)^128));else output_bytes()[15]^=128;}
static void snapshot(u32*obs){obs[0]=(u16)output[0];obs[1]=(u16)output[1];obs[2]=(u16)output[2];
 obs[3]=(u8)input->unkD;obs[4]=input->tableIndex;obs[5]=(u32)counter_storage.value;obs[6]=alpha_byte();obs[7]=(u32)marker_storage.value;}
s32 func_151EF610(void){u32 obs[8],h,i,v,t;snapshot(obs);ordinal++;callhash=(callhash^1u)*16777619u;
 for(i=0;i<8;i++)callhash=(callhash^obs[i])*16777619u;
 if(c->real){v=(u32)rng_storage.value;t=v<<2;v=((t+2u)*(t+3u))>>2;rng_storage.value=(s32)v;return (s32)v;}
 h=((u32)marker_storage.value^ordinal)*16777619u;for(i=0;i<8;i++)h=(h^obs[i])*16777619u;marker_storage.value=(s32)h;
 if(c->mode&1){for(i=0;i<3;i++)input->position[i]=(s16)((u32)(u16)input->position[i]+0x101u+ordinal+2*i);
  input->unkD=(s8)((u32)(u8)input->unkD+113u+ordinal);input->tableIndex^=255;table_storage.bytes[10*input->tableIndex]^=128;}
 if(c->mode&2)counter_storage.value=(s32)(0x80000100u+ordinal);
 if(c->mode&4){for(i=0;i<3;i++)output[i]=(s16)((u16)output[i]^0xA55Au);alpha_xor();input->pad6[1]^=0x51;}
 /* Guest-only incoming/outgoing home writes have no portable C counterpart. */
 return (s32)(ordinal==1?c->r1:c->r2);}
static void fill(void*storage,u32 n){u32 j;u8*p=storage;for(j=0;j<n+8;j++)p[j]=(u8)(((s32)j-4)*29+c->seed*11u+90u);}
static u32 big(const u8*p,u32 n){u32 v=0,i;for(i=0;i<n;i++)v=(v<<8)|p[i];return v;}
static void setup_word(struct WordStorage*w){fill(w,4);w->value=(s32)big((u8*)w+4,4);}
static void setup(void){u32 i,j;u8*p;fill(&input_storage,64);fill(&output_storage,64);fill(&table_storage,2560);
 setup_word(&counter_storage);setup_word(&marker_storage);setup_word(&rng_storage);
 p=input_bytes();for(i=0;i<4;i++)for(j=0;j<3;j++)input_storage.records[i].position[j]=(s16)big(p+i*14+j*2,2);
 p=output_bytes();for(i=0;i<3;i++)output_storage.value.position[i]=(s16)big(p+2*i,2);
 input=&input_storage.records[0];output=c->out_alias?input->position:output_storage.value.position;
 input->position[0]=(s16)(c->seed-32768u);input->position[1]=(s16)(32767u-c->seed);input->position[2]=(s16)c->r1;
 input->tableIndex=(u8)c->index;input_bytes()[10]=0;input->unkD=(s8)c->byte;table_storage.bytes[c->index*10]=(u8)c->limit;
 counter_storage.value=(s32)c->counter;marker_storage.value=0;rng_storage.value=(s32)c->seed;ordinal=0;callhash=2166136261u;}
static u32 hash_byte(u32 h,u8 b){return (h^b)*16777619u;}
static u32 bytes_hash(u32 h,const u8*p,u32 n){u32 i;for(i=0;i<n;i++)h=hash_byte(h,p[i]);return h;}
static u32 word_hash(u32 h,const struct WordStorage*p){u32 i,v=(u32)p->value;h=bytes_hash(h,p->pre,4);
 for(i=0;i<4;i++)h=hash_byte(h,(u8)(v>>(24-8*i)));return bytes_hash(h,p->post,4);}
static u32 digest(void){u32 h=2166136261u,i,v;h=bytes_hash(h,input_storage.pre,4);
 for(i=0;i<64;i++)h=hash_byte(h,input_byte(i));h=bytes_hash(h,input_storage.post,4);h=bytes_hash(h,output_storage.pre,4);
 for(i=0;i<64;i++){if(i<6){v=(u16)output_storage.value.position[i/2];h=hash_byte(h,(u8)(v>>((i&1)?0:8)));}else h=hash_byte(h,output_bytes()[i]);}
 h=bytes_hash(h,output_storage.post,4);h=word_hash(h,&counter_storage);h=bytes_hash(h,(u8*)&table_storage,sizeof(table_storage));h=word_hash(h,&marker_storage);return word_hash(h,&rng_storage);}
int run_fixture(void){u32 row;volatile u32 wrap=0x80000000u;
 if(sizeof(void*)!=4||sizeof(PositionRecord1A89B0)!=14||sizeof(input_storage)!=72||sizeof(output_storage)!=72||sizeof(counter_storage)!=12||sizeof(table_storage)!=2568||
 __builtin_offsetof(PositionRecord1A89B0,position)!=0||__builtin_offsetof(PositionRecord1A89B0,tableIndex)!=8||__builtin_offsetof(PositionRecord1A89B0,unkD)!=13||
 sizeof(input->position[0])!=2||sizeof(input->tableIndex)!=1||sizeof(input->unkD)!=1||((s32)-7>>1)!=-4||((s32)(wrap-1))!=0x7FFFFFFF||(s8)128!=-128)return 30;
 for(row=0;row<@@CASES@@;row++){c=&fixture_rows[row];setup();if(func_1517B500(input,output,&counter_storage.value,
 c->out_alias?input_bytes()+15:output_bytes()+15)!=0||ordinal!=c->calls||callhash!=c->calls_hash||digest()!=c->digest)return 20;}return 0;}
__attribute__((naked,noreturn)) void _start(void){__asm__ volatile("andl $-16,%esp\n\tcall run_fixture\n\tmovl %eax,%ebx\n\tmovl $1,%eax\n\tint $0x80");}
'''.replace('@@CASES@@',str(len(cases)))
 harness=q.O/'native-fixture.c';harness.write_text(fixture);body=q.body()
 copies='    output[0] = input->position[0];\n    output[1] = input->position[1];\n    output[2] = input->position[2];\n'
 assert body.count(copies)==2
 stale=body.replace('    s32 range;','    s32 range;\n    s32 savedByte;').replace('    range = 41 - input->unkD;','    range = 41 - input->unkD;\n    savedByte = input->unkD;')
 stale=stale.replace('input->unkD - firstRandom','savedByte - firstRandom').replace('input->unkD - ((secondRandom','savedByte - ((secondRandom').replace('input->unkD + ((secondRandom','savedByte + ((secondRandom')
 a=body.index('    } else if (range < 0)');tail=body[a:].replace('firstRandom % 8','@@FIRST@@').replace('secondRandom %','firstRandom %').replace('@@FIRST@@','secondRandom % 8')
 controls={
  'unwrapped-signed-counter':body.replace('(s32)((u32)*counter * 3u) / 2','*counter * 3 / 2'),
  'truncated-negative-half':body.replace('((secondRandom % -range) >> 1)','((secondRandom % -range) / 2)').replace('((secondRandom % range) >> 1)','((secondRandom % range) / 2)'),
  'stale-phase-before-RNG':stale,'swapped-RNG-results':body[:a]+tail,
  'missing-initial-coordinate-copy':body.replace(copies,'',1),
  'missing-final-coordinate-copy':body[:body.rindex(copies)]+body[body.rindex(copies)+len(copies):],
  'narrow-table-stride':body.replace('input->tableIndex * 10','(u8)(input->tableIndex * 10)'),
  'exclusive-counter-threshold':body.replace('value >= (range << 8)','value > (range << 8)'),
  'unsigned-phase-load':body.replace('range = 41 - input->unkD','range = 41 - (u8)input->unkD'),
  'wrong-return-word':body.replace('    return 0;','    return 1;')}
 assert all(b!=body for b in controls.values());results=[]
 for opt,label,source_body in [(o,'selected',body) for o in ('O0','O2','O3')]+[('O2',k,b) for k,b in controls.items()]:
  source=q.O/('native-'+label+'-'+opt+'.c');source.write_text('#include "native-view.h"\n'+source_body);binary=source.with_suffix('')
  command=native_command('-'+opt)+['-fstrict-aliasing','-Wl,-e,_start','-o',str(binary),str(source),str(harness),str(asm)]
  q.run(command,log=binary.name+'-compile.log');p=subprocess.run([str(binary)],capture_output=True,timeout=30)
  assert p.returncode in ((0,) if label=='selected' else (20,-4)),(label,opt,p.returncode,p.stderr)
  results.append(dict(label=label,profile=opt,exit=p.returncode));print(label,opt,p.returncode,flush=True)
 return q.report('native-screen',dict(function=q.FN,cases=len(cases),executions=3*len(cases),profiles=['O0','O2','O3'],
  negative_controls=len(controls),results=results,SDK32_field_offsets_widths_and_14_byte_extent_asserted=True,
  separate_translation_units=True,strict_aliasing=True,trapping_UBSan=True,real_enclosing_objects=True,
  all_input_output_counter_table_RNG_marker_and_guard_bytes_projected_and_checked=True,
  same_coordinate_array_alias_supported=True,guest_only_mixed_width_aliases_not_claimed_portable=True,
  numeric_and_endian_projection_explicit_in_fixture=True,actual_RNG_and_opaque_mutations_checked=True,
  source_installed=False,matching_credit=0))

if __name__=='__main__':main()
