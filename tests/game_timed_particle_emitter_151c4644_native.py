"""Typed, backed native32 packet/callback proof with independent expected cases."""
import json,struct
from tools.experiments import game_timed_particle_emitter_151c4644_match as p
from tools.tests import game_timed_particle_emitter_151c4644_reference as ref
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import function_span
BASE='''#include <ultra64.h>
#include "structs.h"
extern s32 D_800BE9E4;extern f32 D_800AAA80,D_800AAA84;
f32 func_150ADA68(void);s32 func_150ADA20(void);
struct260 *func_15149130(s16,s8,s8,s8,u8,u8,struct37*,u8,s32);
void *memcpy(void*,const void*,u32);
void func_151C4644(struct260*) __attribute__((noinline,noclone));
'''
HARNESS=r'''
struct Case {u32 timer,ticks,minimum,span; s32 life,lifeSpan;u32 category,identity,fields[9],floats[5],integers[2];s32 coords[3];u32 outcome,mutation,emitted,expectedTimer,packet[17],expectedLife,expectedCalls;};
static const struct Case cases[]={CASES};
typedef struct {s16 *coordinates;u32 timer,minimum,span;s16 life,lifeSpan;f32 fields[9];} Payload;
typedef struct {struct260 header;u32 reserved24;Payload data;} Record;
static struct {u32 pre[4];Record record;u32 post[4];} input;
static struct {u32 pre[4];struct260 header;u32 reserved24;f32 packet[17];u32 post[4];} output;
static s16 coordinates[3];static u8 expectedInput[sizeof(Record)],beforeOutput[sizeof(output)];
static const struct Case *current;static u32 fi,ii,factories,copies,sequence;
s32 D_800BE9E4;f32 D_800AAA80,D_800AAA84;
static void quit(u32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static f32 floating(u32 u){union {u32 u;f32 f;}v;v.u=u;return v.f;}
static void write32(u8*p,u32 v){u32 i;for(i=0;i<4;i++)p[i]=(u8)(v>>(8*i));}
__attribute__((noinline)) f32 func_150ADA68(void){if(!current->emitted||fi>=5)quit(3);sequence++;return floating(current->floats[fi++]);}
__attribute__((noinline)) s32 func_150ADA20(void){if(!current->emitted||ii>=2)quit(3);sequence++;return (s32)current->integers[ii++];}
__attribute__((noinline)) struct260 *func_15149130(s16 life,s8 a,s8 b,s8 c,u8 d,u8 e,struct37*size,u8 category,s32 identity){
 if(factories++||fi!=5||ii!=1||life!=(s16)current->expectedLife||a!=-1||b!=43||c!=-1||d!=1||e!=0||(u32)size!=68||category!=current->category||identity!=(s32)current->identity)quit(4);
 sequence++;
 if(current->mutation==1){input.record.data.minimum=0xfffffff0u;input.record.data.span=7;((u8*)&input.record.header)[1]^=0x55;D_800BE9E4=(s32)0x87654321u;}
 return current->outcome?&output.header:0;
}
__attribute__((noinline)) void *memcpy(void *destination,const void *source,u32 bytes){u32 i;const u8*s=source;u8*d=destination;
 if(copies++||destination!=(u8*)&output.header+40||bytes!=68||((u32)source&3))quit(5);sequence++;
 for(i=0;i<68;i++){u8 expected=(u8)(current->packet[i/4]>>(8*(i%4)));if(s[i]!=expected)quit(6);d[i]=s[i];}
 if(current->mutation==2){input.record.data.minimum=0x80000000u;input.record.data.span=31;}
 return destination;
}
static void check(const struct Case*c,u32 indirect){u32 i;void(*volatile callback)(struct260*)=func_151C4644;
 current=c;fi=ii=factories=copies=sequence=0;
 for(i=0;i<sizeof(input);i++)((u8*)&input)[i]=(u8)(0xa5+i*13);
 for(i=0;i<sizeof(output);i++)((u8*)&output)[i]=(u8)(0x5a+i*17);
 input.record.data.coordinates=coordinates;input.record.data.timer=c->timer;input.record.data.minimum=c->minimum;input.record.data.span=c->span;input.record.data.life=(s16)c->life;input.record.data.lifeSpan=(s16)c->lifeSpan;
 for(i=0;i<9;i++)input.record.data.fields[i]=floating(c->fields[i]);for(i=0;i<3;i++)coordinates[i]=(s16)c->coords[i];
 ((u8*)&input.record.header)[1]=(u8)c->identity;((u8*)&input.record.header)[12]=(u8)c->category;
 for(i=0;i<sizeof(Record);i++)expectedInput[i]=((u8*)&input.record)[i];for(i=0;i<sizeof(output);i++)beforeOutput[i]=((u8*)&output)[i];
 D_800BE9E4=(s32)c->ticks;D_800AAA80=floating(CONSTANT0);D_800AAA84=floating(CONSTANT1);
 if(indirect)callback(&input.record.header);else func_151C4644(&input.record.header);
 write32(expectedInput+44,c->expectedTimer);
 if(c->emitted&&c->mutation==1){write32(expectedInput+48,0xfffffff0u);write32(expectedInput+52,7);expectedInput[1]^=0x55;}
 if(c->emitted&&c->mutation==2&&c->outcome){write32(expectedInput+48,0x80000000u);write32(expectedInput+52,31);}
 for(i=0;i<sizeof(Record);i++)if(((u8*)&input.record)[i]!=expectedInput[i])quit(7);
 for(i=0;i<16;i++)if(((u8*)&input.pre)[i]!=(u8)(0xa5+i*13)||((u8*)&input.post)[i]!=(u8)(0xa5+(16+sizeof(Record)+i)*13))quit(8);
 for(i=0;i<3;i++)if(coordinates[i]!=(s16)c->coords[i])quit(8);
 for(i=0;i<sizeof(output);i++){u32 start=(u32)((u8*)output.packet-(u8*)&output);u8 expected=beforeOutput[i];
  if(c->emitted&&c->outcome&&i>=start&&i<start+68)expected=(u8)(c->packet[(i-start)/4]>>(8*((i-start)%4)));
  if(((u8*)&output)[i]!=expected)quit(9);}
 if(fi!=(c->emitted?5u:0u)||ii!=(c->emitted?2u:0u)||factories!=c->emitted||copies!=(c->emitted&&c->outcome)||sequence!=c->expectedCalls)quit(10);
 if((u32)D_800BE9E4!=(c->emitted&&c->mutation==1?0x87654321u:c->ticks))quit(11);
}
__attribute__((force_align_arg_pointer)) void _start(void){u32 i,j,count=0;
 if(sizeof(void*)!=4||sizeof(s32)!=4||sizeof(f32)!=4||sizeof(struct260)!=36||sizeof(Payload)!=56||(u32)&((Record*)0)->data!=40||sizeof(Record)!=96)quit(12);
 for(j=0;j<2;j++)for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){check(&cases[i],j);count++;}
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(&count),"d"(4):"memory");quit(0);
}
'''
literal=lambda a:'{'+','.join('0x%Xu'%ref.U(v)for v in a)+'}'
def program():
 records=[]
 for c in ref.cases(native=True):
  assert c.alias==0 and not c.zero;v=ref.params(c);initial=ref.fixture(c);after,calls,packets,fault=ref.reference(initial,c);assert fault is None
  emitted=bool(calls);packet=list(struct.unpack('>17I',packets[0]))if packets else[0]*17
  factory=next((args for target,args in calls if target==ref.FACTORY),None)
  values=[*(f'0x{ref.U(v[n]):X}u'for n in ('timer','ticks','minimum','span')),str(v['life']),str(v['life_span']),str(v['category']),str(v['identity']),literal(v['fields']),literal(v['floats']),literal(v['integers']),'{'+','.join(map(str,v['coords']))+'}',str(c.outcome),str(c.mutation),str(int(emitted)),f'0x{ref.read(after,ref.ACTOR+44):X}u',literal(packet),f'0x{factory[0]if factory else 0:X}u',str(len(calls))]
  records.append('{'+','.join(values)+'}')
 a,b=ref.constants();return HARNESS.replace('CASES',',\n'.join(records)).replace('CONSTANT0',f'0x{a:X}u').replace('CONSTANT1',f'0x{b:X}u'),2*len(records)
def main():
 source=(p.O/'selected-source.c').read_text();lo,hi=function_span(source,p.FN);body=source[lo:hi];driver,expected=program()
 controls={
  'timer-boundary':body.replace('if (*(s32 *)(data + 4) < 0)','if (*(s32 *)(data + 4) <= 0)'),
  'tick-direction':body.replace('-= (u32)D_800BE9E4','+= (u32)D_800BE9E4'),
  'coordinate-source':body.replace('(*(s16 **)data)[0]','(*(s16 **)data)[1]'),
  'copy-length':body.replace('packet, sizeof(packet)','packet, sizeof(packet) - 4'),
  'factory-kind':body.replace('-1, 0x2B, -1','-1, 0x2C, -1'),
  'duration-range':body.replace('data + 0x12) + 1','data + 0x12) + 2'),
  'reset-bias':body.replace('*(u32 *)(data + 8) +','0U +'),
  'packet-coefficient':body.replace('packet[6] = *(f32 *)(data + 0x28)','packet[6] = *(f32 *)(data + 0x2C)')}
 assert all(s!=body for s in controls.values());runs=[]
 for label,content,opt,positive in [(f'positive-{v[1:]}',body,v,True)for v in ('-O0','-O2','-O3')]+[('positive-lto',body,'-O2',True)]+[(n,b,'-O2',False)for n,b in controls.items()]:
  target=p.O/('native-'+label+'-target.c');main=p.O/('native-'+label+'-driver.c');exe=p.O/('native-'+label+'.elf');assert not exe.exists();target.write_text(BASE+content);main.write_text(BASE+driver)
  cmd=native_command(opt)+(['-flto']if label=='positive-lto'else[])+['-fno-tree-loop-distribute-patterns']
  q=p.subprocess.run(cmd+[str(target.relative_to(p.R)),str(main.relative_to(p.R)),'-o',str(exe.relative_to(p.R))],cwd=p.R,capture_output=True,text=True);(p.O/('native-'+label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,(label,q.stderr[-2500:])
  q=p.subprocess.run([str(exe)],capture_output=True)
  if positive:assert q.returncode==0 and len(q.stdout)==4 and struct.unpack('<I',q.stdout)[0]==expected,(label,q.returncode,q.stdout)
  else:assert q.returncode in range(1,13)and not q.stdout,(label,q.returncode,q.stdout)
  runs.append(dict(label=label,exit=q.returncode,executions=expected if positive else 0));print(json.dumps(runs[-1]),flush=True)
 report=dict(function=p.FN,separate_target_and_driver_TUs=True,canonical_struct260_callback_and_factory_types=True,typed_backed_record_payload_and_output_objects=True,all_input_output_canaries_and68_packet_bytes_checked=True,typed_direct_and_volatile_callback_calls=True,positive_profiles=4,executions_per_profile=expected,native_executions=4*expected,UBSan_trapping=True,effective_runtime_controls=len(controls),RNG_services_state_only_and_disjoint_from_input=True,constructor_and_copy_can_mutate_reset_inputs=True,native_zero_divisor_and_guest_alias_domains_excluded=True,hardware_FCSR_timing_and_complete_rng_implementations_not_claimed=True,runs=runs,source_installed=p.SOURCE_INSTALLED,matching_credit=0)
 (p.O/'native-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
