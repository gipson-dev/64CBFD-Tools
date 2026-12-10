"""SDK32, real actor/packet objects, separate units and defined packet bytes."""
from tools.tests.game_actor_burst_150aeeb0_match_guest import *
from tools.experiments.game_remaining_donor_candidates import body
from tools.tests.test_game_projected_packet_draw import native_command

def native_cases():
    seen=set()
    for c in cases():
        if c.mutate&4:continue
        c=replace(c,phase=0)
        if c not in seen:seen.add(c);yield c

def packet_values(blobs,args):
    req,pay,ren=blobs
    word=lambda b,at:struct.unpack_from('>I',b,at)[0]
    half=lambda b,at:struct.unpack_from('>H',b,at)[0]
    return tuple(word(req,i)for i in(0,4,8))+(half(req,12),half(req,14),word(req,16),req[21])+tuple(word(pay,i)for i in(0,4,8,12,16))+tuple(pay[i]for i in range(24,28))+tuple(word(ren,i)for i in range(0,28,4))+tuple(ren[i]for i in(28,29))+(args[13],)

def prepare():
    source=(O/'candidate-v19.c').read_text();opening=source.index('/* Try up to thirty')
    header=source[:opening]+'\nvoid func_150AEEB0(u8*,u8);\n';root=header+body(source,FN)+'\n';rows=[]
    for c in native_cases():
        m=fixture(c);v=reference(m,c);packets=[];angles=[]
        for target,args in v['calls']:
            if target==SINE:angles.append(args[0])
            elif target==FACTORY:
                vals=packet_values(v['packets'][len(packets)],args);assert len(vals)==26
                packets.append('{%s}'%','.join('0x%Xu'%x for x in vals))
        angle_rows=['{%s}'%','.join(str(x)+'u'for x in angles[i:i+4])for i in range(0,len(angles),4)]
        fields=(c.present,c.flags,c.stop,c.sample,c.pattern,c.mutate,len(packets))
        final=tuple(read(v['memory'],ACTOR+off)for off in(20,24,28,0x184))
        rows.append('{%s,{%s},{%s},{%s}}'%(','.join('0x%Xu'%x for x in fields),','.join('0x%Xu'%x for x in final),','.join(packets)or'{0}',','.join(angle_rows)or'{0}'))
    harness=header+r'''
typedef struct {u8 retained00[0x14];f32 position[3];u8 retained20[0x164];u32 scale;u8 retained188[0x278];} NativeActor150AEEB0;
typedef char ActorSize[sizeof(NativeActor150AEEB0)==0x400?1:-1];
typedef char ActorScale[__builtin_offsetof(NativeActor150AEEB0,scale)==0x184?1:-1];
struct Case {u32 present,flags,stop,sample,pattern,mutate,attempts,final[4],packets[30][26],angles[30][4];};
static const struct Case cases[]={ROWS};
static NativeActor150AEEB0 actor;static u8 accepted[30],beforeActor[0x400];
static const struct Case*c;static u32 stages,ints,floats,sines,factories,error;
static ActorBurstRequest150AEEB0 *firstRequest;static ActorBurstPayload150AEEB0 *firstPayload;static ActorBurstRender150AEEB0 *firstRender;
static u32 repr(f32 f){union{f32 f;u32 u;}v;v.f=f;return v.u;}
static f32 real(u32 u){union{f32 f;u32 u;}v;v.u=u;return v.f;}
static void stage(u32 kind){static const u32 order[]={1,1,2,2,2,2,3,3,1,1,3,3,4};if(order[stages%13]!=kind)error=1;stages++;}
static void effect(u32 kind,u32 index){u32 axis;if(c->mutate&1){for(axis=0;axis<3;axis++)actor.position[axis]=(f32)((s32)index*3+(s32)kind*7-(s32)axis*5-30)*0.25f;actor.scale=0xDEAD0000u+kind*31+index;}}
__attribute__((noinline,noclone)) s32 func_150ADA20(void){static const u32 values[]={0,1,20,21,25,26,6,7,255,256,32767,32768,65535,65536,0x7FFFFFFFu,0x80000000u,0xFFFFFFFFu};u32 i=ints++;stage(1);effect(1,i);return(s32)values[(i*7+c->sample*3)%17];}
__attribute__((noinline,noclone)) f32 func_150ADA68(void){static const u32 values[]={0,0x80000000u,0x3E800000u,0x3F000000u,0x3F7FFFFFu,0x3F800000u,0x40000000u,0xBF000000u};u32 i=floats++;stage(3);effect(3,i);return real(values[(i*3+c->sample)%8]);}
__attribute__((noinline,noclone)) f32 func_151423D8(u8 angle){u32 i=sines++;stage(2);if(i/4>=c->attempts||angle!=c->angles[i/4][i%4])error=2;effect(2,i);if(c->pattern==0&&(angle==0||angle==128))return real(angle==128?0x80000000u:0);return(f32)((s32)angle-128)*0.0078125f;}
__attribute__((noinline,noclone)) u8 *func_15147DA0(void*rp,void*pp,s32 bytes,s32 active,s32 first,s32 second,s32 third,s32 fourth,s32 fifth,s32 fade,s32 fadeAlpha,void*renderp,s32 extra,u8 flags,s32 context){
 ActorBurstRequest150AEEB0*r=rp;ActorBurstPayload150AEEB0*p=pp;ActorBurstRender150AEEB0*d=renderp;u32 i=factories++,j,v[26];stage(4);
 if(i>=c->attempts){error=3;return NULL;}
 if(bytes||active!=1||first!=3||second||third||fourth||fifth||fade||fadeAlpha||extra||context)error=4;
 if(i==0){firstRequest=r;firstPayload=p;firstRender=d;}else if(r!=firstRequest||p!=firstPayload||d!=firstRender)error=5;
 if((u32)r%4||(u32)p%4||(u32)d%4||r==(void*)p||r==(void*)d||p==(void*)d)error=6;
 v[0]=repr(r->position.x);v[1]=repr(r->position.y);v[2]=repr(r->position.z);v[3]=(u16)r->lifetime;v[4]=(u16)r->field0E;v[5]=(u32)r->active;v[6]=r->count;
 v[7]=repr(p->field00);v[8]=repr(p->velocity.x);v[9]=repr(p->velocity.y);v[10]=repr(p->velocity.z);v[11]=repr(p->field10);v[12]=p->field18;v[13]=p->kind;v[14]=p->alpha;v[15]=p->field1B;
 v[16]=(u32)d->field00;v[17]=(u32)d->field04;v[18]=(u32)d->field08;v[19]=(u32)d->field0C;v[20]=(u32)d->field10;v[21]=(u32)d->field14;v[22]=(u32)d->field18;v[23]=d->field1C;v[24]=d->field1D;v[25]=flags;
 for(j=0;j<26;j++)if(v[j]!=c->packets[i][j])error=7;
 if(c->mutate&2){r->field0E++;p->kind^=1;p->alpha+=7;d->field04+=3;d->field1D^=1;}
 return i==c->stop?NULL:&accepted[i];
}
static u32 run(void){u32 i,j,k;static const f32 positions[3][3]={{0.0f,-0.0f,1.0f},{23.25f,-19.5f,6.125f},{-256.0f,128.0f,-32.0f}};static const u32 scales[]={0,0x12345678u,0xFFFFFFFFu};
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  c=&cases[i];stages=ints=floats=sines=factories=error=0;firstRequest=NULL;firstPayload=NULL;firstRender=NULL;
  for(j=0;j<sizeof(actor);j++)((u8*)&actor)[j]=(u8)(j*13+c->pattern*29+90);
  for(j=0;j<3;j++)actor.position[j]=positions[c->pattern][j];actor.scale=scales[c->pattern];
  for(j=0;j<sizeof(actor);j++)beforeActor[j]=((u8*)&actor)[j];
  func_150AEEB0(c->present?(u8*)&actor:NULL,(u8)c->flags);
  if(error)return 10+error;
  if(factories!=c->attempts||ints!=4*c->attempts||floats!=4*c->attempts||sines!=4*c->attempts||stages!=13*c->attempts)return 18;
  for(k=0;k<3;k++)if(repr(actor.position[k])!=c->final[k])return 19;
  if(actor.scale!=c->final[3])return 20;
  for(j=0;j<sizeof(actor);j++)if(!(j>=0x14&&j<0x20)&&!(j>=0x184&&j<0x188)&&((u8*)&actor)[j]!=beforeActor[j])return 21;
 }
 return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    return root,harness.replace('ROWS',',\n'.join(rows)),len(rows)

def run_native(root,harness,label,opt):
    paths=[]
    for suffix,text in(('root',root),('caller',harness)):
        p=O/(label+'-'+suffix+'.c');assert not p.exists();p.write_text(text);paths.append(p)
    exe=O/(label+'.bin');assert not exe.exists();command=native_command(opt)+['-fstrict-aliasing','-flto',*(str(p)for p in paths),'-o',str(exe)]
    q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit_code=q.returncode,executable_SHA256=sha(exe),source_SHA256=[sha(p)for p in paths])

def main():
    dest=O/'native-v22.json';assert not dest.exists();assert json.loads((O/'guest-v21.json').read_bytes())['passed']
    root,harness,count=prepare();rows=[run_native(root,harness,'native-v22-'+p[1:],p)for p in('-O0','-O2','-O3')]
    assert all(row['exit_code']==0 for row in rows),rows
    result=dict(passed=True,cases_per_profile=count,executions=count*3,profiles=rows,SDK32_separate_root_and_caller_units=True,strict_aliasing_LTO_trap_UBSan=True,
        real_actor_float_and_u32_fields_and_typed_request_payload_render_objects=True,all15_factory_lanes_and_defined_packet_members_checked=True,
        retained_packet_views_used_only_during_root_lifetime=True,live_position_and_snapshot_alpha_and_mutated_defaults_checked=True,
        all256_flags_and_full32_integer_samples_and_failure_cap_checked=True,uninitialized_packet_fields_and_private_stack_addresses_not_asserted=True,
        original_four_services_bounded_here_actual_factory_and_callers_still_required=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
