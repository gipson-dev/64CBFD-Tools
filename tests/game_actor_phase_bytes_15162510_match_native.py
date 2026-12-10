"""SDK32 allocated record, actual C dispatcher and defined-domain callback goldens."""
from tools.tests.game_actor_phase_bytes_15162510_match_guest import *
from tools.experiments.game_remaining_donor_candidates import body
from tools.tests.test_game_projected_packet_draw import native_command
def header():
    return '#include <ultra64.h>\n#include "structs.h"\nextern f32 D_800BE9A4;extern s32 D_800BE9E4;\nextern s32(*D_8008B0F0[])(void);\ns32 func_15162510(struct225*);void func_151603FC(struct225*);\nf32 sinf(f32);f32 func_15144B68(f32);void func_1516972C(void*);\n'
def native_cases():
    out=[];seen=set()
    for c in cases():
        c=replace(c,phase=0,fcsr=0)
        if c.alias or c.variant not in(0,1,2,5,6):continue
        if c not in seen:seen.add(c);out.append(c)
    out +=[Case(3,0,0,0,0,0,f,life,cb)for f,life,cb in itertools.product((0,1),(-1,3),(11,255))]
    assert {c.sample for c in out if c.variant==5}==set(range(256))
    return out
def prepare():
    selected=(O/'candidate-v12.c').read_text();root=header()+body(selected,FN)+'\n'
    parent=header()+body((B/('conker/'+SOURCE)).read_text(),'func_151603FC').replace('    s32 pad;\n','')+'\n'
    rows=[]
    arr=lambda xs:'{'+','.join('0x%Xu'%U(x)for x in xs)+'}'
    for c in native_cases():
        initial=fixture(c);want,calls,_=semantic(initial,c,True);external=[(t,a)for t,a in calls if t!=ENTRY]
        initial_payload=[read(initial,RECORD+24+4*i)for i in range(8)];final_payload=[read(want,RECORD+24+4*i)for i in range(8)]
        target=read(want,RECORD+20);target_id=0 if target==ACTOR else 1 if target==OTHER else 2 if target==RECORD+19 else 3
        events=[{SINE:1,WRAP:2,DESTROY:3}[t]for t,a in external];arguments=[a[0]if t in(SINE,WRAP)else 0 for t,a in external]
        # A skipped callback leaves the initial pointer and payload untouched.
        scalars=(c.sample,c.variant,c.mutation,c.alias,c.flags,c.lifetime&65535,c.callback&255,len(events),read(want,RECORD+16,2),target_id)
        rows.append('{'+','.join([','.join('0x%Xu'%U(v)for v in scalars),arr(initial_payload),arr(final_payload),arr([want[ACTOR+i]for i in range(48)]),arr([want[OTHER+i]for i in range(48)]),arr(events+[0]*(3-len(events))),arr(arguments+[0]*(3-len(arguments)))])+'}')
    golden='struct Case{u32 sample,variant,mutation,alias,flags,lifetime,callback,events,finalLife,target;u32 initial[8],final[8],actor[48],other[48],tags[3],args[3];};\nstatic const struct Case cases[]={\n'+',\n'.join(rows)+'\n};\n'
    harness=header()+r'''
GOLDEN_HEADER
f32 D_800BE9A4;s32 D_800BE9E4=1;
s32(*D_8008B0F0[32])(void)={[11]=(s32(*)(void))(void(*)(void))func_15162510};
static const struct Case*c;static struct226 actor,other;static u8*record;static u32 eventIndex,error;
static u8 coveredOutputs[256];
static f32 from(u32 i){union{u32 i;f32 f;}v;v.i=i;return v.f;}
static u32 word(f32 f){union{u32 i;f32 f;}v;v.f=f;return v.i;}
static struct235*payload(void){return(struct235*)(record+24);}
static void event(u32 tag,u32 value){u32 i=eventIndex++;if(i>=c->events||i>=3||c->tags[i]!=tag||c->args[i]!=value)error=1;}
static void mutate(u32 ordinal){struct235*p=payload();struct225*h=(struct225*)record;
 if(ordinal==0&&(c->mutation&1)){h->unk14=&other;p->unk0=20;p->unk4=40;p->unk8=60;p->unkC=2;p->unk10=4;p->unk14=6;p->unk18=-.25f;p->unk1C=.75f;D_800BE9A4=1.25f;}
 if(ordinal==1&&(c->mutation&2)){p->unk0=91;p->unk18=37;h->unk14=&actor;}
}
__attribute__((noinline,noclone))f32 sinf(f32 x){static const f32 values[8]={0,-0.0f,.25f,.75f,-1,1,1.5f,-1.5f};event(1,word(x));mutate(0);return values[c->sample%8];}
__attribute__((noinline,noclone))f32 func_15144B68(f32 x){event(2,word(x));mutate(1);return-.125f*(1+c->sample%8);}
__attribute__((noinline,noclone))void func_1516972C(void*p){if(p!=record)error=2;event(3,0);}
static void*allocate(void){u32 args[6]={0,4096,3,0x22,0xFFFFFFFFu,0},answer;
 __asm__ volatile("int $0x80":"=a"(answer):"0"(90),"b"(args):"memory");return(void*)answer;}
static int run(void){u32 i,j;record=allocate();if((u32)record>=0xFFFFF000u)return 99;
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){struct235*p=payload();struct225*h=(struct225*)record;u32*expected;f32*fields[8]={&p->unk0,&p->unk4,&p->unk8,&p->unkC,&p->unk10,&p->unk14,&p->unk18,&p->unk1C};
  c=&cases[i];eventIndex=error=0;
  for(j=0;j<144;j++)record[j]=(u8)((j+16)*13+90);
  for(j=0;j<sizeof(actor);j++){((u8*)&actor)[j]=(u8)((j+16)*13+90);((u8*)&other)[j]=(u8)((j+16)*13+90);}
  h->unk14=c->alias==1?(struct226*)(record+19):c->alias==2?(struct226*)(record+43):&actor;
  h->unkE=(u8)c->flags;h->unkF=(s8)c->callback;h->unk10=(s16)c->lifetime;
  for(j=0;j<8;j++)*fields[j]=from(c->initial[j]);D_800BE9A4=(const f32[]){.5f,1,1.5f,2}[c->sample%4];
  func_151603FC(h);
  if(error)return 10+error;if(eventIndex!=c->events)return 13;if((u16)h->unk10!=c->finalLife)return 14;
  if(h->unk14!=(c->target==0?&actor:c->target==1?&other:c->target==2?(struct226*)(record+19):(struct226*)(record+43)))return 15;
  for(j=0;j<8;j++)if(word(*fields[j])!=c->final[j])return 16;
  expected=(u32*)c->actor;for(j=0;j<48;j++)if(((u8*)&actor)[j]!=expected[j]||((u8*)&other)[j]!=c->other[j])return 17;
  if(c->variant==5&&c->mutation==0&&!c->alias)for(j=5;j<8;j++)coveredOutputs[((u8*)&actor)[j]]=1;
  for(j=56;j<144;j++)if(record[j]!=(u8)((j+16)*13+90))return 18;
 }
 for(i=0;i<256;i++)if(!coveredOutputs[i])return 19;
 return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    return root,parent,harness,golden,len(rows)
def run_native(root,parent,harness,golden,label,opt):
    digest=hashlib.sha256(golden.encode()).hexdigest();gp=O/('native-golden-'+digest[:16]+'.h')
    if gp.exists():assert gp.read_text()==golden
    else:gp.write_text(golden)
    paths=[]
    for role,text in(('root',root),('parent',parent),('callbacks',harness.replace('GOLDEN_HEADER','#include "'+gp.name+'"'))):
        p=O/(label+'-'+role+'.c');assert not p.exists();p.write_text(text);paths.append(p)
    exe=O/(label+'.bin');assert not exe.exists()
    cmd=native_command(opt)+['-fno-builtin-sinf','-fstrict-aliasing','-flto','-fsanitize=float-cast-overflow','-fmax-errors=3','-fno-diagnostics-show-caret',*(str(p)for p in paths),'-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True,timeout=30);assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit=q.returncode,executable_SHA256=sha(exe),golden_SHA256=digest)
def main():
    dest=O/'native-v21.json';assert not dest.exists();assert json.loads((O/'guest-v16.json').read_bytes())['passed']
    root,parent,harness,golden,count=prepare();rows=[run_native(root,parent,harness,golden,'native-v21-'+p[1:],p)for p in('-O0','-O2','-O3')];assert all(r['exit']==0 for r in rows),rows
    changes={
      'sine_argument':('sinf(state->unk18)','sinf(state->unk1C)'),
      'red_amplitude':('state->unk0 + sample * state->unkC','state->unk0 + sample * state->unk10'),
      'green_byte':('arg0->unk14->unk6','arg0->unk14->unk5'),
      'blue_base':('state->unk8 + sample','state->unk4 + sample'),
      'phase_rate':('state->unk1C * D_800BE9A4','state->unk18 * D_800BE9A4'),
      'drop_delta':('state->unk1C * D_800BE9A4','state->unk1C'),
      'wrapped_store':('state->unk18 = func_15144B68(state->unk18);','state->unk18 = func_15144B68(state->unk18) + 0.25f;'),
      'callback_return':('return 1;','return 0;'),
    }
    controls=[]
    for name,(old,new)in changes.items():
        assert root.count(old)==1,(name,root.count(old));row=run_native(root.replace(old,new),parent,harness,golden,'negative-v21-'+name,'-O2')
        assert 11<=row['exit']<=18,(name,row);controls.append(dict(name=name,**row))
    result=dict(passed=True,cases_per_profile=count,executions=count*3,profiles=rows,ordinary_defined_C_controls=len(controls),controls=controls,
      SDK32_three_separate_translation_units=True,actual_C_dispatcher_and_correct_registered_callback_API=True,
      parent_fixture_only_removes_unused_nonemitting_pad_declaration=True,
      allocated_untagged_record_storage_real_header_member_and_payload_objects=True,
      all256_output_values_finite_defined_cast_domain_and_live_callback_effects=True,native_distinct_output_bytes=256,actual_C_output_coverage_assertion_passed=True,
      strict_aliasing_LTO_trap_UBSan_and_float_cast_overflow=True,no_signal_timeout_or_invalid_access_control_credit=True,
      guest_only_nonfinite_out_of_range_cases_not_present_in_native_rows=True,
      guest_only_unaligned_byte_alias_cases_excluded_from_native_struct226_objects=True,
      prior_pinned_private_v18_GDB_diagnostic_referenced_not_rerun=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='controls'}),flush=True)
if __name__=='__main__':main()
