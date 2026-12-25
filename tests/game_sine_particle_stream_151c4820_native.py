"""Native32 callback and 27-parameter stream contract with typed backing."""
import json,struct
from tools.tests import game_sine_particle_stream_151c4820_reference as ref
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import function_span
import subprocess
HARNESS=r'''
struct Event{u32 target,n,args[27],point[3],origin[3];};
struct Case{u32 seed,mutation,ticks,identity,category,fields[17],after[17],afterIdentity,afterCategory,afterTicks,count;struct Event events[72];};
static const struct Case cases[]={CASES};
typedef struct{struct260 header;u32 reserved24;f32 data[17];} Record;
static struct{u32 pre[4];Record record;u32 post[4];} input;
static const struct Case*current;static u32 position,fi,ii,factories,wraps;f32 D_800BE9A4;
static void quit(u32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static f32 real(u32 u){union{u32 u;f32 f;}v;v.u=u;return v.f;}
static u32 word(f32 f){union{u32 u;f32 f;}v;v.f=f;return v.u;}
static u32 load(const void*q){const u8*p=q;return(u32)p[0]|(u32)p[1]<<8|(u32)p[2]<<16|(u32)p[3]<<24;}
static const struct Event*event(u32 target,u32 n,const u32*args){u32 i;const struct Event*e;if(position>=current->count)quit(3);e=&current->events[position++];if(e->target!=target||e->n!=n)quit(4);for(i=0;i<n;i++){if(target==0x151436b4u&&i==3)continue;if(target==0x151c229cu&&i<2)continue;if(e->args[i]!=args[i])quit(5);}return e;}
static void mutate(u32 stage,u32 ordinal){f32*d=input.record.data;if(ordinal!=1)return;
 if(stage==0){if(current->mutation==1){d[0]=2;d[1]=-3;d[2]=.75f;d[3]=-.5f;d[14]=17;d[15]=-9;d[16]=.25f;((u8*)&input.record.header)[1]^=0x55;((u8*)&input.record.header)[12]^=0x80;D_800BE9A4=-2;}
 else if(current->mutation==2)d[10]=2.25f;else if(current->mutation==4){d[11]=7;d[12]=-8;d[13]=9;}}
 else if(current->mutation==3){d[5]=-77;d[8]=123;}}
__attribute__((noinline)) f32 sinf(f32 a){u32 args[1]={word(a)};event(0x15047d60u,1,args);return a*.25f+.125f;}
__attribute__((noinline)) f32 func_15144B68(f32 a){u32 args[1]={word(a)};event(0x15144b68u,1,args);mutate(1,++wraps);return a*.5f;}
__attribute__((noinline)) void func_151436B4(f32 a,f32 b,f32 radius,vertex*out){u32 args[4]={word(a),word(b),word(radius),(u32)out};event(0x151436b4u,4,args);if((u32)out&3)quit(6);out->x=a+radius;out->y=b-radius;out->z=a-b;}
__attribute__((noinline)) f32 func_150ADA68(void){static const f32 values[6]={0,.125f,.5f,.875f,1,-.25f};event(0x150ada68u,0,0);return values[(current->seed+fi++)%6];}
__attribute__((noinline)) s32 func_150ADA20(void){static const u32 values[8]={0,1,0xffffffffu,0x80000000u,0x7fffffffu,55,56,57};event(0x150ada20u,0,0);return(s32)values[(current->seed+ii++*3)%8];}
__attribute__((noinline)) void*func_151C229C(void*a,vertex*b,void*c,vertex*d,u8 e,void*f,f32 g,f32 h,f32 i,f32 j,f32 k,u8 l,s32 m,u8 n,u8 o,u8 q,u8 r,u8 s,u8 t,s8 u,s32 v,f32 w,u8 x,s8 y,s32 z,u8 aa,s32 ab){
 u32 idx,args[27]={(u32)a,(u32)b,(u32)c,(u32)d,e,(u32)f,word(g),word(h),word(i),word(j),word(k),l,(u32)m,n,o,q,r,s,t,(u32)u,(u32)v,word(w),x,(u32)y,(u32)z,aa,(u32)ab};const struct Event*expected=event(0x151c229cu,27,args);
 if(a!=input.record.data+11||((u32)b&3))quit(6);for(idx=0;idx<3;idx++)if(load((const u8*)b+4*idx)!=expected->point[idx]||load((const u8*)a+4*idx)!=expected->origin[idx])quit(7);mutate(0,++factories);return 0;
}
static void check(const struct Case*c,u32 indirect){u32 i;u8 before[sizeof(Record)];void(*volatile callback)(struct260*)=func_151C4820;current=c;position=fi=ii=factories=wraps=0;
 for(i=0;i<sizeof(input);i++)((u8*)&input)[i]=(u8)(90+i*17);for(i=0;i<sizeof(Record);i++)((u8*)&input.record)[i]=(u8)(165+i*13);
 for(i=0;i<17;i++)input.record.data[i]=real(c->fields[i]);((u8*)&input.record.header)[1]=(u8)c->identity;((u8*)&input.record.header)[12]=(u8)c->category;input.record.header.unkD=0;input.record.header.unkE=60;input.record.header.unk10=-1;input.record.header.unk11=43;
 for(i=0;i<sizeof(Record);i++)before[i]=((u8*)&input.record)[i];D_800BE9A4=real(c->ticks);
 if(indirect)callback(&input.record.header);else func_151C4820(&input.record.header);
 for(i=0;i<17;i++)if(word(input.record.data[i])!=c->after[i])quit(8);
 for(i=0;i<40;i++){u8 expected=before[i];if(i==1)expected=(u8)c->afterIdentity;if(i==12)expected=(u8)c->afterCategory;if(((u8*)&input.record)[i]!=expected)quit(9);}
 for(i=0;i<16;i++)if(((u8*)input.pre)[i]!=(u8)(90+i*17)||((u8*)input.post)[i]!=(u8)(90+(16+sizeof(Record)+i)*17))quit(10);
 if(word(D_800BE9A4)!=c->afterTicks||position!=c->count)quit(11);
}
__attribute__((force_align_arg_pointer))void _start(void){u32 i,j,count=0;if(sizeof(void*)!=4||sizeof(struct260)!=36||sizeof(vertex)!=12||sizeof(Record)!=108||(u32)&((Record*)0)->data!=40)quit(12);
 for(j=0;j<2;j++)for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){check(&cases[i],j);count++;}__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(&count),"d"(4):"memory");quit(0);}
'''
literal=lambda values:'{'+','.join('0x%Xu'%ref.U(v)for v in values)+'}'
def program():
 records=[]
 for c in ref.cases():
  v=ref.params(c);after,calls,obs=ref.reference(ref.fixture(c),c);events=[];ordinal=0
  for target,args in calls:
   point=origin=(0,0,0)
   if target==ref.FACTORY:point,origin=obs[ordinal];ordinal+=1
   events.append('{'+','.join((hex(target)+'u',str(len(args)),literal(args or(0,)),literal(point),literal(origin)))+'}')
  assert len(events)<=72
  values=[str(c.seed),str(c.mutation),hex(v['ticks'])+'u',str(v['identity']),str(v['category']),literal(v['fields']),literal(ref.read(after,ref.ACTOR+40+4*i)for i in range(17)),str(after[ref.ACTOR+1]),str(after[ref.ACTOR+12]),hex(ref.read(after,ref.TICKS))+'u',str(len(events)),'{'+','.join(events or['{0}'])+'}'];records.append('{'+','.join(values)+'}')
 return HARNESS.replace('CASES',',\n'.join(records)),2*len(records)
def main():
 from tools.experiments import game_sine_particle_stream_151c4820_match as p
 check_source((p.O/'selected-source.c').read_text(),p.DECLS,p.O,p.R,p.SOURCE_INSTALLED)

def check_source(source,decls,output,root,installed):
 BASE='#include <ultra64.h>\n#include "structs.h"\n'+decls+'f32 func_150ADA68(void);s32 func_150ADA20(void);\nvoid func_151C4820(struct260*) __attribute__((noinline,noclone));\n'
 lo,hi=function_span(source,'func_151C4820');body=source[lo:hi];driver,expected=program()
 controls={'counter-boundary':body.replace('if (data[10] > 1.0f)','if (data[10] >= 1.0f)'),'tick-direction':body.replace('data[10] +=','data[10] -='),'radius':body.replace('angle0, angle1, 5.0f','angle0, angle1, 6.0f'),'counter-decrement':body.replace('data[10] -= 1.0f','data[10] -= 2.0f'),'random-span':body.replace('randomValue % 56U','randomValue % 57U'),'phase-step':body.replace('phase0 += phaseStep0','phase0 += phaseStep0 + phaseStep1'),'factory-category':body.replace('((u8 *)record)[0xC]','0'),'age-retention':body.replace('data[8] = age','data[8] = ageStep')};assert all(v!=body for v in controls.values());runs=[];reused=0
 for label,content,opt,positive in [(f'positive-{o[1:]}',body,o,True)for o in('-O0','-O2','-O3')]+[('positive-lto',body,'-O2',True)]+[(n,v,'-O2',False)for n,v in controls.items()]:
  target=output/('native-'+label+'-target.c');main=output/('native-'+label+'-driver.c');exe=output/('native-'+label+'.elf');log=output/('native-'+label+'.log')
  if exe.exists():
   assert target.read_bytes()==(BASE+content).encode()and main.read_bytes()==(BASE+driver).encode()and log.read_bytes()==b'';reused+=1
  else:
   if target.exists()and target.read_bytes()!=(BASE+content).encode():
    import shutil
    shutil.copyfile(target,output/('native-'+label+'-failed-target.c'));shutil.copyfile(log,output/('native-'+label+'-failed.log'))
   target.write_bytes((BASE+content).encode());main.write_bytes((BASE+driver).encode());cmd=native_command(opt)+(['-flto']if label=='positive-lto'else[])+['-fno-builtin','-fno-tree-loop-distribute-patterns'];q=subprocess.run(cmd+[str(target.relative_to(root)),str(main.relative_to(root)),'-o',str(exe.relative_to(root))],cwd=root,capture_output=True,text=True);log.write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and not q.stderr,(label,q.stderr[-2500:])
  q=subprocess.run([str(exe)],capture_output=True)
  if positive:assert q.returncode==0 and len(q.stdout)==4 and struct.unpack('<I',q.stdout)[0]==expected,(label,q.returncode,q.stdout)
  else:assert q.returncode in range(1,13)and not q.stdout,(label,q.returncode,q.stdout)
  runs.append(dict(label=label,exit=q.returncode,executions=expected if positive else 0));print(json.dumps(runs[-1]),flush=True)
 report=dict(function='func_151C4820',separate_target_and_driver_TUs=True,typed_record_point_and_callback_backing=True,all27_factory_words_and_point_origin_snapshots_checked=True,full108byte_record_and_canaries_checked=True,positive_profiles=4,executions_per_profile=expected,native_executions=4*expected,UBSan_trapping=True,effective_runtime_controls=8,RNG_state_disjoint_from_input=True,constructor_and_wrap_mutations_checked=True,native_stack_aliases_excluded=True,math_helpers_contract_stubs_not_full_native_implementations=True,compiler_outputs_reused_with_exact_target_and_driver_bytes=reused,runs=runs,source_installed=installed,matching_credit=0)
 (output/'native-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
