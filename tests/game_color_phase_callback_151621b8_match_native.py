"""SDK32 actual C callback/parent/provider, with explicit observer boundaries."""
from tools.tests.game_color_phase_callback_151621b8_match_guest import *
from tools.experiments.game_remaining_donor_candidates import body
from tools.tests.test_game_projected_packet_draw import native_command

def header():
    return '#include <ultra64.h>\n#include "structs.h"\nextern f32 D_800BE9A4;extern s32 D_800BE9E4;\nextern void(*D_8008A4E8[])(struct260*);extern void(*D_8008A4C0[])(struct260*);\nextern u8 D_800DCD20[],D_800DCD27;extern s32 D_800DCD7C;\nvoid func_151621B8(struct260*);void func_15149264(struct260*);\nf32 sinf(f32);f32 func_15144B68(f32);void func_1516972C(void*);\nvoid func_1515D4D4(s32,s32,s32,u8);\n'

def native_cases():
    out=[];seen=set()
    for c in itertools.chain(cases(),parent_cases()):
        c=replace(c,phase=0,fcsr=0)
        if c.alias or c.variant not in(0,1,2,5,6):continue
        if c not in seen:seen.add(c);out.append(c)
    assert {c.sample for c in out if c.variant==5}==set(range(256))
    return out

def prepare():
    root=header()+body((O/'candidate-v17.c').read_text(),FN)+'\n'
    parent=header()+body((B/'conker/src/game/done/game_1765E0.c').read_text(),'func_15149264')+'\n'
    provider=header()+body((B/'conker/src/game/generated_18A8F0.c').read_text(),'func_1515D4D4').replace('func_1515D4D4','provider_body_1515D4D4')+'\n'
    rows=[];arr=lambda xs:'{'+','.join('0x%Xu'%U(x)for x in xs)+'}'
    for c in native_cases():
        initial=fixture(c);want,calls,destroyed=semantic(initial,c,True);external=[(t,a)for t,a in calls if t!=ENTRY]
        tags=[];args=[]
        for t,a in external:
            tags.append({SINE:1,SUBMIT:2,WRAP:3,DESTROY:4}[t]);values=(0,)if t==DESTROY else a;args.append(arr(list(values)+[0]*(4-len(values))))
        scalars=(c.sample,c.variant,c.mutation,c.flags,c.lifetime&65535,c.callback&255,len(tags),read(want,RECORD+14,2),initial[PRIORITY],want[PRIORITY],read(want,DIRTY))
        values=[','.join('0x%Xu'%U(v)for v in scalars),arr(read(initial,RECORD+40+4*i)for i in range(8)),arr(read(want,RECORD+40+4*i)for i in range(8)),arr(want[COLOR+i]for i in range(3)),arr(tags+[0]*(4-len(tags))),'{'+','.join(args+[arr([0]*4)]*(4-len(args)))+'}']
        rows.append('{'+','.join(values)+'}')
    golden='struct Case{u32 sample,variant,mutation,flags,lifetime,callback,events,finalLife,initialPriority,finalPriority,finalDirty;u32 initial[8],final[8],color[3],tags[4],args[4][4];};\nstatic const struct Case cases[]={\n'+',\n'.join(rows)+'\n};\n'
    harness=header()+r'''
GOLDEN_HEADER
f32 D_800BE9A4;s32 D_800BE9E4=1;
u8 D_800DCD20[3],D_800DCD27;s32 D_800DCD7C;
void(*D_8008A4E8[98])(struct260*)={[30]=func_151621B8};
void(*D_8008A4C0[10])(struct260*);
void provider_body_1515D4D4(s32,s32,s32,u8);
static const struct Case*c;static u8*record;static u32 eventIndex,error;
static u8 coveredOutputs[256];
static f32 from(u32 i){union{u32 i;f32 f;}v;v.i=i;return v.f;}
static u32 word(f32 f){union{u32 i;f32 f;}v;v.f=f;return v.i;}
static struct235*payload(void){return(struct235*)(record+40);}
static void event(u32 tag,u32 a,u32 b,u32 d,u32 e){u32 i=eventIndex++;if(i>=c->events||i>=4||c->tags[i]!=tag||c->args[i][0]!=a||c->args[i][1]!=b||c->args[i][2]!=d||c->args[i][3]!=e)error=1;}
static void mutate(u32 ordinal){struct235*p=payload();
 if(ordinal==0&&(c->mutation&1)){p->unk0=20;p->unk4=40;p->unk8=60;p->unkC=2;p->unk10=4;p->unk14=6;p->unk18=-.25f;p->unk1C=.75f;D_800BE9A4=1.25f;D_800DCD27=c->sample&1?255:0;}
 if(ordinal==1&&(c->mutation&2)){p->unk0=91;p->unk18=37;D_800DCD27=85;}
}
__attribute__((noinline,noclone))f32 sinf(f32 x){static const f32 values[8]={0,-0.0f,.25f,.75f,-1,1,1.5f,-1.5f};event(1,word(x),0,0,0);mutate(0);return values[c->sample%8];}
__attribute__((noinline,noclone))f32 func_15144B68(f32 x){event(3,word(x),0,0,0);mutate(1);return-.125f*(1+c->sample%8);}
__attribute__((noinline,noclone))void func_1516972C(void*p){if(p!=record)error=2;event(4,0,0,0,0);}
__attribute__((noinline,noclone))void func_1515D4D4(s32 a,s32 b,s32 d,u8 e){event(2,(u32)a,(u32)b,(u32)d,e);provider_body_1515D4D4(a,b,d,e);}
static void*allocate(void){u32 args[6]={0,4096,3,0x22,0xFFFFFFFFu,0},answer;
 __asm__ volatile("int $0x80":"=a"(answer):"0"(90),"b"(args):"memory");return(void*)answer;}
__attribute__((noinline,noclone))static void copy_payload(void*destination,const f32*source){u32 j;for(j=0;j<32;j++)((u8*)destination)[j]=((const u8*)source)[j];}
static int run(void){u32 i,j;record=allocate();if((u32)record>=0xFFFFF000u)return 99;
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){struct235*p=payload();struct260*h=(struct260*)record;f32 seed[8];u8 initialHeader[40];f32*fields[8]={&p->unk0,&p->unk4,&p->unk8,&p->unkC,&p->unk10,&p->unk14,&p->unk18,&p->unk1C};
  c=&cases[i];eventIndex=error=0;for(j=0;j<144;j++)record[j]=(u8)((j+16)*13+90);
  h->unkD=(u8)c->flags;h->unkE=c->lifetime==65535?-1:(s16)c->lifetime;h->unk10=-1;h->unk11=c->callback==255?-1:30;
  for(j=0;j<8;j++)seed[j]=from(c->initial[j]);copy_payload(record+40,seed);
  for(j=0;j<40;j++)initialHeader[j]=record[j];D_800DCD20[0]=61;D_800DCD20[1]=122;D_800DCD20[2]=183;D_800DCD27=(u8)c->initialPriority;D_800DCD7C=0x12345678;
  D_800BE9A4=(const f32[]){.5f,1,1.5f,2}[c->sample%4];func_15149264(h);
  if(error)return 10+error;if(eventIndex!=c->events)return 13;if((u16)h->unkE!=c->finalLife)return 14;
  for(j=0;j<8;j++)if(word(*fields[j])!=c->final[j])return 16;
  for(j=0;j<3;j++)if(D_800DCD20[j]!=c->color[j])return 17;
  if(D_800DCD27!=c->finalPriority||(u32)D_800DCD7C!=c->finalDirty)return 15;
  for(j=0;j<40;j++)if(j!=14&&j!=15&&record[j]!=initialHeader[j])return 18;
  for(j=72;j<144;j++)if(record[j]!=(u8)((j+16)*13+90))return 18;
  if(c->variant==5&&c->mutation==0)for(j=0;j<3;j++)coveredOutputs[D_800DCD20[j]]=1;
 }
 for(i=0;i<256;i++)if(!coveredOutputs[i])return 19;return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    return root,parent,provider,harness,golden,len(rows)

def run_native(root,parent,provider,harness,golden,label,opt):
    digest=hashlib.sha256(golden.encode()).hexdigest();gp=O/('native-golden-'+digest[:16]+'.h')
    if gp.exists():assert gp.read_text()==golden
    else:gp.write_text(golden)
    paths=[]
    for role,text in(('root',root),('parent',parent),('provider',provider),('observers',harness.replace('GOLDEN_HEADER','#include "'+gp.name+'"'))):
        p=O/(label+'-'+role+'.c');assert not p.exists();p.write_text(text);paths.append(p)
    exe=O/(label+'.bin');assert not exe.exists()
    cmd=native_command(opt)+['-fno-builtin-sinf','-fstrict-aliasing','-flto','-fsanitize=float-cast-overflow','-fmax-errors=3','-fno-diagnostics-show-caret',*(str(p)for p in paths),'-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True,timeout=30);assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit=q.returncode,executable_SHA256=sha(exe),golden_SHA256=digest)

def main():
    dest=O/'native-v22.json';assert not dest.exists();assert json.loads((O/'guest-v21.json').read_bytes())['passed']
    root,parent,provider,harness,golden,count=prepare();rows=[run_native(root,parent,provider,harness,golden,'native-v22-'+p[1:],p)for p in('-O0','-O2','-O3')];assert all(r['exit']==0 for r in rows),rows
    changes={
      'sine_argument':('sinf(state->unk18)','sinf(state->unk1C)'),
      'red_amplitude':('state->unk0 + sample * state->unkC','state->unk0 + sample * state->unk10'),
      'green_base':('state->unk4 + sample * state->unk10','state->unk0 + sample * state->unk10'),
      'blue_base':('state->unk8 + sample','state->unk4 + sample'),
      'phase_rate':('state->unk1C * D_800BE9A4','state->unk18 * D_800BE9A4'),
      'drop_delta':('state->unk1C * D_800BE9A4','state->unk1C'),
      'wrapped_store':('state->unk18 = func_15144B68(state->unk18);','state->unk18 = func_15144B68(state->unk18) + 0.25f;'),
      'priority_argument':('state->unk8 + sample * state->unk14), 0);','state->unk8 + sample * state->unk14), 1);'),
    }
    controls=[]
    for name,(old,new)in changes.items():
        assert root.count(old)==1,(name,root.count(old));row=run_native(root.replace(old,new),parent,provider,harness,golden,'negative-v22-'+name,'-O2');assert 11<=row['exit']<=19,(name,row);controls.append(dict(name=name,**row))
    result=dict(passed=True,cases_per_profile=count,executions=count*3,profiles=rows,ordinary_defined_C_controls=len(controls),controls=controls,SDK32_four_separate_translation_units=True,actual_C_dispatcher_root_and_provider_bodies=True,registered_void_struct260_callback_no_function_pointer_casts=True,provider_C_body_only_renamed_behind_argument_observer=True,destroy_helper_is_void_pointer_observer_actual_destroyer_not_executed=True,allocated_untagged_record_float_array_copy_and_scalar_payload_access=True,actual_C_output_coverage_assertion_passed=True,native_distinct_output_bytes=256,strict_aliasing_LTO_trap_UBSan_and_float_cast_overflow=True,no_signal_timeout_or_invalid_access_control_credit=True,guest_only_nonfinite_out_of_range_and_global_alias_cases_excluded_from_native=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='controls'}),flush=True)
if __name__=='__main__':main()
