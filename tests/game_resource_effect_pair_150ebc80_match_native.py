"""SDK32 strict-aliasing/LTO/UBSan root validation with live typed records."""
from tools.tests.game_resource_effect_pair_150ebc80_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command

def native_support(words, *, live=False):
    rows=[];cs=list(corpus())
    for c in cs:
        m=Machine(words,c);end,calls,observations=reference(c,fixture(c),m.before,m.saved_f)
        obs=iter(observations);events=[]
        for t,a in calls:
            values=list(a)+[0]*(7-len(a));point=[0]*3;header=[0]*5
            if t in(FIRST,LEFT,RIGHT,BURST):
                actual,point=next(obs);assert actual==t;values[0]=0
            if t==REQUEST:
                actual,h=next(obs);assert actual==t;values[0]=0;header=[h[0],int.from_bytes(h[2:4],'big'),h[4],h[5],h[6]]
            fmt=lambda vs:','.join('0x%Xu'%U(v)for v in vs)
            events.append('{'+fmt((t,len(a)))+',{'+fmt(values)+'},{'+fmt(point)+'},{'+fmt(header)+'}}')
        final=[((read(end,RECORD+at,2)^32768)-32768)for at in(0,2,4,8)]
        values=(c.effect,c.context,c.x,c.y,c.z,c.height,*c.randoms,*c.floats,c.parameter,c.mutation,c.seed,read(end,GLOBAL),*final)
        rows.append('{'+fmt(values[:6])+',{'+fmt(values[6:10])+'},{'+fmt(values[10:12])+'},'+fmt(values[12:16])+',{'+fmt(values[16:20])+'},{'+','.join(events)+'}}')
    preset = (
        'Effect15164780 *func_15164F0C(u8 k,u8 i,const EffectRange *a2,u8 e,s32 c)'
        if live else 'void func_15164F0C(u8 k,u8 i,s32 a2,u8 e,s32 c)'
    )
    finish = 'return 0;' if live else ''
    support='''
struct Event {u32 target,argc,args[7],point[3],header[5];};
struct TestCase {u32 effect,context,x,y,z,height,randoms[4],floats[2],parameter,mutation,seed,wantGlobal,wantRecord[4];struct Event events[15];};
static const struct TestCase cases[]={
'''+',\n'.join(rows)+'''\n};\n'''+r'''
typedef struct {u8 prefix[32];GeneratedCDE80Record record;u8 tail[32];} Storage;
static Storage instances[2];static Storage *storage;static volatile u32 addressIndex;
static const struct TestCase *active;static u32 error,callCount,rngCount,floatCount;static struct17 *retained;
static u8 results[512];f32 D_800A14FC;
static f32 fromBits(u32 b){union{u32 u;f32 f;}v;v.u=b;return v.f;}
static u32 toBits(f32 f){union{u32 u;f32 f;}v;v.f=f;return v.u;}
static void fill(void*p,u32 n,u32 seed){u32 i;for(i=0;i<n;i++)((u8*)p)[i]=(u8)(i*29+seed*11+90);}
static void mutate(u32 n){
 if(active->mutation&1){storage->record.origin0=-17;storage->record.origin1=29;storage->record.origin2=-31;storage->record.heightOffset=64;}
 if((active->mutation&2)&&retained){f32*p=n%3==0?&retained->unk0:n%3==1?&retained->unk4:&retained->unk8;*p+=(f32)(n+1)*.25f;}
 if(active->mutation&4)D_800A14FC=(f32)n*.125f-3.5f;
}
static void observe(u32 t,u32 argc,const u32*args,struct17*p,TimedLevelRequest1188E0*h){
 u32 i,n=callCount;const struct Event*e;
 if(n>=15){error=11;return;}e=&active->events[n];
 if(e->target!=t||e->argc!=argc)error=11;
 for(i=0;i<argc;i++)if(e->args[i]!=args[i])error=11;
 if(p){if(retained&&retained!=p)error=11;retained=p;if(toBits(p->unk0)!=e->point[0]||toBits(p->unk4)!=e->point[1]||toBits(p->unk8)!=e->point[2])error=11;}
 if(h){if(h->flags!=e->header[0]||(u32)(u16)h->duration!=e->header[1]||h->level!=e->header[2]||h->players!=e->header[3]||(u32)(u8)h->callback!=e->header[4])error=11;}
 mutate(n);callCount++;
}
s32 func_150ADA20(void){u32 a[1]={0};observe(0x150ada20u,0,a,0,0);if(rngCount>=4){error=11;return 0;}return(s32)active->randoms[rngCount++];}
f32 func_150ADA68(void){u32 a[1]={0};observe(0x150ada68u,0,a,0,0);if(floatCount>=2){error=11;return 0;}return fromBits(active->floats[floatCount++]);}
void func_150E83AC(struct17*p,s16 d,u8 e,s32 c){u32 a[4]={0,(u32)(s32)d,e,(u32)c};observe(0x150e83acu,4,a,p,0);}
u8*func_151D8868(u8*h,s32 n,u8 e,s32 c){u32 a[4]={0,(u32)n,e,(u32)c};observe(0x151d8868u,4,a,0,(TimedLevelRequest1188E0*)h);return results+callCount;}
''' + preset + r'''{u32 a[5]={k,i,(u32)a2,e,(u32)c};observe(0x15164f0cu,5,a,0,0);''' + finish + r'''}
void func_151D3FF4(struct17*p,u8 e,s32 c){u32 a[3]={0,e,(u32)c};observe(0x151d3ff4u,3,a,p,0);}
void func_151D5514(struct17*p,u8 e,s32 c){u32 a[3]={0,e,(u32)c};observe(0x151d5514u,3,a,p,0);}
u8*func_151541B8(struct17*p,f32 a1,f32 a2,f32 a3,f32 a4,u8 e,s32 c){u32 a[7]={0,toBits(a1),toBits(a2),toBits(a3),toBits(a4),e,(u32)c};observe(0x151541b8u,7,a,p,0);return results+callCount;}
static s32 run(void){u32 n,i,skip,selected;const struct TestCase*c;
 for(n=0;n<sizeof(cases)/sizeof(cases[0]);n++){
  c=&cases[n];active=c;addressIndex=n&1;selected=addressIndex;storage=&instances[selected];
  fill(&instances[0],sizeof(instances[0]),c->seed);fill(&instances[1],sizeof(instances[1]),c->seed);
  storage->record.origin0=(s16)c->x;storage->record.origin1=(s16)c->y;storage->record.origin2=(s16)c->z;storage->record.heightOffset=(s16)c->height;
  D_800A14FC=fromBits(c->parameter);error=callCount=rngCount=floatCount=0;retained=0;
  func_150EBC80(&storage->record,(u8)c->effect,(s32)c->context);
  retained=0;
  if(error||callCount!=15||rngCount!=4||floatCount!=2||toBits(D_800A14FC)!=c->wantGlobal||storage!=&instances[n&1])return 11;
  if((s32)storage->record.origin0!=(s32)c->wantRecord[0]||(s32)storage->record.origin1!=(s32)c->wantRecord[1]||(s32)storage->record.origin2!=(s32)c->wantRecord[2]||(s32)storage->record.heightOffset!=(s32)c->wantRecord[3])return 11;
  for(i=0;i<sizeof(Storage);i++){
   skip=(i>=32&&i<38)||(i>=40&&i<42);
   if(!skip&&((u8*)storage)[i]!=(u8)(i*29+c->seed*11+90))return 12;
   if(((u8*)&instances[selected^1])[i]!=(u8)(i*29+c->seed*11+90))return 13;
  }
 }
 return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
    return support, len(cs)


def prepare():
    support, count = native_support(variants()[0])
    source=SELECTED.read_text();head=source[:source.index('s32 func_150EB484(f32 *,')];a=source.index('typedef struct {\n    u8 flags, reserved1;');z=source.index('/* Snapshot the resource',a);head+='\n'+source[a:z];root=definition(source,FN)
    return head,root,support,count

def build_run(head,root,support,label,opt):
    p=O/(label+'.c');exe=p.with_suffix('.bin');assert not p.exists()and not exe.exists();p.write_text(head+'\n'+root+'\n'+support)
    args=native_command(opt)+['-fstrict-aliasing','-flto','-fno-builtin','-fmax-errors=3','-fno-diagnostics-show-caret','-o',str(exe),str(p)]
    q=subprocess.run(args,cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],capture_output=True,text=True,timeout=60);assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit=q.returncode,source_SHA256=sha(p),executable_SHA256=sha(exe))

def main():
    dest=O/'native-v19.json';assert not dest.exists()and json.loads((O/'caller-v15.json').read_bytes())['passed'];head,root,support,count=prepare();profiles=[]
    for opt in('-O0','-O2','-O3'):
        row=build_run(head,root,support,'native-v19-'+opt[1:],opt);assert row['exit']==0,row;profiles.append(row);print(json.dumps(dict(stage='native_positive',cases=count,**row)),flush=True)
    controls={'wrong_height_scale':root.replace('* 0.5f','* 1.0f'),'wrong_Z':root.replace('record->origin2','record->origin1'),'wrong_first_rng_range':root.replace('% 101U','% 100U'),'wrong_timer_range':root.replace('% 21U','% 20U'),'wrong_burst_rng_range':root.replace('% 56U','% 55U'),'wrong_scale':root.replace('sample * 4.0f','sample * 3.0f'),'wrong_bias':root.replace('+ 12.0f','+ 11.0f'),'one_iteration':root.replace('i < 2','i < 1'),'wrong_players':root.replace('request.players = 1','request.players = 2'),'wrong_callback':root.replace('request.callback = -1','request.callback = 0'),'live_parameter':root.replace('    burstParameter = D_800A14FC;\n','').replace('for (i = 0; i < 2; i++) {','for (i = 0; i < 2; i++) {\n        burstParameter = D_800A14FC;'),'missing_height_update':root.replace('position.unk4 += halfHeight;','(void)halfHeight;')}
    negatives=[]
    for label,body in controls.items():
        assert body!=root;row=build_run(head,body,support,'native-v19-bad-'+label,'-O2');assert row['exit']==11,(label,row);negatives.append(dict(control=label,**row));print(json.dumps(dict(stage='ordinary_negative',control=label,exit=row['exit'])),flush=True)
    result=dict(passed=True,cases_per_profile=count,profiles=profiles,effective_defined_C_negative_controls=len(negatives),negative_controls=negatives,ordinary_exit11_required_no_signal_credit=True,actual_SDK52byte_records_struct17_and8byte_request=True,strict_aliasing_LTO_and_all_UBSan_traps_enabled=True,all15_call_arguments_order_and_point_values_observed=True,header_only_initialized_fields_observed=True,provider_record_point_and_global_mutations=True,both_live_record_addresses_and_full_canaries=True,no_dereference_of_expired_stack_point=True,final_post_last_call_Y_update_guest_only=True,helpers_are_opaque_typed_observers=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='negative_controls'}),flush=True)
if __name__=='__main__':main()
