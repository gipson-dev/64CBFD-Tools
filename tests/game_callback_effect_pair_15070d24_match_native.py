"""Execute the selected SDK32 body with typed live helpers and an independent reference."""
from tools.tests.game_callback_effect_pair_15070d24_match_guest import *
from tools.tests.game_callback_effect_pair_15070d24_match_interfaces import prefix
from tools.tests.test_game_projected_packet_draw import native_command


def fmt(xs):
    return ','.join('0x%Xu' % U(v) for v in xs)


def prepare():
    rows=[]; excluded=0
    for c in corpus():
        machine=Machine(variants()[0],c)
        end,calls,observations=reference(c,fixture(c),machine.before)
        # Guest INT_MIN conversion of NaN/out-of-range values is not defined portable C.
        pobs=[v for v in observations if v[0]==FACTORY]
        if pobs:
            # The live point may change at the last draw; use the integer snapshot's
            # pre-draw source, independently reconstructed through calls 0..7.
            mem=fixture(c);point=0x90000
            for n,(target,args) in enumerate(calls[:8]):
                if target==TRANSFORM:
                    for i,v in enumerate(c.position):put(mem,point+4*i,v)
                effects(mem,c,target,n,point if n>=2 else 0)
            if any(not math.isfinite(floating(v)) or not -2147483648. <= floating(v) < 2147483648. for v in vector(mem,point)):
                excluded+=1;continue
        obs=iter(observations); events=[]
        for target,args in calls:
            a=list(args);samples=[]
            if target==TRANSFORM:
                _,v,matrix=next(obs);samples=list(v);a[:2]=[0,0];assert a[2]==matrix
            elif target==BURST:
                _,v,w,parameters,pos=next(obs);samples=list(v+w+parameters+pos)
                a[0]=1 if a[0]==ACTOR else 2
                for i in(2,3,4,8):a[i]=0
            elif target==FACTORY:
                _,header,pos,live=next(obs)
                samples=[header[0],header[1],int.from_bytes(header[2:4],'big'),header[4],*pos,*live]
                a[:2]=[0,0]
            a += [0]*(14-len(a));samples += [0]*(12-len(samples))
            events.append('{'+fmt((target,len(args)))+',{'+fmt(a)+'},{'+fmt(samples)+'}}')
        events+=['{0,0,{0},{0}}']*(10-len(events))
        finals=[1 if read(end,CURRENT)==ACTOR else 2,end[ACTOR+116],1 if read(end,ACTOR+468)==MATRIX else 0,*vector(end,FIRST),*vector(end,SECOND),read(end,BIAS)]
        rows.append('{'+fmt((c.opcode,c.flags,c.matrix,c.mutation,c.outcome,c.seed,len(calls)))+',{'+fmt(c.first)+'},{'+fmt(c.second)+'},{'+fmt(c.randoms)+'},{'+fmt(c.floats)+'},'+fmt((c.bias,))+',{'+fmt(c.position)+'},{'+fmt(finals)+'},{'+','.join(events)+'}}')
    support='''
struct Event {u32 target,argc,args[14],samples[12];};
struct TestCase {u32 opcode,flags,matrix,mutation,outcome,seed,count;u32 first[3],second[3],randoms[4],floats[3],bias,position[3],finals[10];struct Event events[10];};
static const struct TestCase cases[]={
'''+',\n'.join(rows)+'''\n};\n'''+r'''
typedef struct {u8 prefix[32];struct127 actor;u8 tail[32];} ActorStorage;
typedef union {struct255 alignment;u8 bytes[0x440];} MatrixStorage;
static ActorStorage instances[2],expected[2];static MatrixStorage matrices[2];
static struct127 *actorA,*actorB;static volatile u32 addressIndex;
static const struct TestCase*active;static u32 error,callCount,rngCount,floatCount;
static f32*retained;static f32*firstPoint;static struct225 result;
struct127*D_800D154C;struct17 D_80099B88,D_80099B94;f32 D_80099F2C;
static f32 fromBits(u32 b){union{u32 u;f32 f;}v;v.u=b;return v.f;}
static u32 toBits(f32 f){union{u32 u;f32 f;}v;v.f=f;return v.u;}
static u32 sameBits(u32 a,u32 b){return a==b||((a&0x7fffffffu)>0x7f800000u&&(b&0x7fffffffu)>0x7f800000u);}
static void fill(void*p,u32 n,u32 seed){u32 i;for(i=0;i<n;i++)((u8*)p)[i]=(u8)(i*29+seed*11+90);}
static void setVector(struct17*p,const u32*v){p->unk0=fromBits(v[0]);p->unk4=fromBits(v[1]);p->unk8=fromBits(v[2]);}
static void pointSamples(u32*out,const struct17*p){out[0]=toBits(p->unk0);out[1]=toBits(p->unk4);out[2]=toBits(p->unk8);}
static u32 matrixAddress(u8*p){u32 n,i;for(n=0;n<2;n++)for(i=0;i<sizeof(matrices[n].bytes);i++)if(p==matrices[n].bytes+i)return(n?0x52000u:0x50000u)+i;error=11;return 0;}
static void mutate(u32 target,u32 n){
 if((active->mutation&1)&&n==0)D_800D154C=actorB;
 if((active->mutation&2)&&target==0x15143134u){
  D_800D154C=actorA;actorA->unk74=15;actorA->unk1D4=0;
  D_80099B88.unk0=1.25f;D_80099B88.unk4=-2.5f;D_80099B88.unk8=3.75f;
  D_80099B94.unk0=-4.25f;D_80099B94.unk4=5.5f;D_80099B94.unk8=-6.75f;D_80099F2C=100.5f;
 }
 if((active->mutation&4)&&retained)retained[n%3]+=(f32)(n+1)*.25f;
 if((active->mutation&8)&&n==5)D_80099F2C=-37.5f;
 if((active->mutation&16)&&target==0x15102b38u){retained[0]=-7.75f;retained[1]=9.5f;retained[2]=11.25f;}
 if((active->mutation&32)&&n==8){retained[0]=123.5f;retained[1]=-321.5f;retained[2]=222.5f;}
}
static void observe(u32 t,u32 argc,const u32*args,const u32*samples,u32 count){
 u32 i,n=callCount;const struct Event*e;if(n>=active->count){error=11;return;}e=&active->events[n];
 if(t!=e->target||argc!=e->argc)error=11;
 for(i=0;i<argc;i++)if(args[i]!=e->args[i])error=11;
 for(i=0;i<count;i++)if((t==0x151602c0u&&i<7)?samples[i]!=e->samples[i]:!sameBits(samples[i],e->samples[i]))error=11;
 mutate(t,n);callCount++;
}
s32 func_150ADA20(void){u32 a[1]={0};observe(0x150ada20u,0,a,a,0);if(rngCount>=4){error=11;return 0;}return(s32)active->randoms[rngCount++];}
f32 func_150ADA68(void){u32 a[1]={0};observe(0x150ada68u,0,a,a,0);if(floatCount>=3){error=11;return 0;}return fromBits(active->floats[floatCount++]);}
void func_15143134(f32*input,f32*output,u8*matrix){
 u32 i,s[3],a[3]={0,0,matrixAddress(matrix)};for(i=0;i<3;i++)s[i]=toBits(input[i]);
 firstPoint=input;retained=output;for(i=0;i<3;i++)output[i]=fromBits(active->position[i]);observe(0x15143134u,3,a,s,3);
}
void*func_15102B38(struct127*owner,u8 kind,struct17*first,struct17*second,f32*parameters,s16 n,u8 p,f32 value,struct17*position,u8 alpha,s32 zero,s16 minus,u8 ff,s32 context){
 u32 a[14]={owner==actorA?1u:owner==actorB?2u:0u,kind,0,0,0,(u32)(s32)n,p,toBits(value),0,alpha,(u32)zero,(u32)(s32)minus,ff,(u32)context};u32 s[11];
 if((void*)first!=(void*)firstPoint||(void*)position!=(void*)retained||first==second||first==position||second==position)error=11;
 pointSamples(s,first);pointSamples(s+3,second);s[6]=toBits(parameters[0]);s[7]=toBits(parameters[1]);pointSamples(s+8,position);
 observe(0x15102b38u,14,a,s,11);return active->outcome?&result:0;
}
struct225*func_151602C0(Header*h,Header2*p,s32 count,s32 a3,s32 a4,s32 a5,u8 a6,u8 a7,s32 a8,u8 a9,s32 context){
 u32 a[11]={0,0,(u32)count,(u32)a3,(u32)a4,(u32)a5,a6,a7,(u32)a8,a9,(u32)context};
 u32 s[10]={(u8)h->unk0,(u8)h->unk1,(u16)h->unk2,(u8)h->unk4,(u32)p->unk0,(u32)p->unk4,(u32)p->unk8,0,0,0};
 if(!retained){error=11;return 0;}s[7]=toBits(retained[0]);s[8]=toBits(retained[1]);s[9]=toBits(retained[2]);
 observe(0x151602c0u,11,a,s,10);return active->outcome?&result:0;
}
static s32 run(void){u32 n,i,j,selected;const struct TestCase*c;struct127*expectedA;
 for(n=0;n<sizeof(cases)/sizeof(cases[0]);n++){
  c=&cases[n];active=c;addressIndex=n&1;selected=addressIndex;actorA=&instances[selected].actor;actorB=&instances[selected^1].actor;
  for(i=0;i<2;i++){fill(&instances[i],sizeof(instances[i]),c->seed);fill(&matrices[i],sizeof(matrices[i]),c->seed);}
  actorA->unk74=(u8)c->flags;actorA->unk1D4=c->matrix?(struct255*)matrices[0].bytes:0;
  actorB->unk74=1;actorB->unk1D4=(struct255*)matrices[1].bytes;
  expected[0]=instances[0];expected[1]=instances[1];D_800D154C=actorA;setVector(&D_80099B88,c->first);setVector(&D_80099B94,c->second);D_80099F2C=fromBits(c->bias);
  error=callCount=rngCount=floatCount=0;retained=firstPoint=0;func_15070D24((s32)c->opcode);retained=firstPoint=0;
  if(error||callCount!=c->count||rngCount!=(c->count?4u:0u)||floatCount!=(c->count?3u:0u))return 11;
  if(D_800D154C!=(c->finals[0]==1?actorA:actorB))return 11;
  expectedA=&expected[selected].actor;expectedA->unk74=(u8)c->finals[1];expectedA->unk1D4=c->finals[2]?(struct255*)matrices[0].bytes:0;
  for(i=0;i<2;i++)for(j=0;j<sizeof(instances[i]);j++)if(((u8*)&instances[i])[j]!=((u8*)&expected[i])[j])return 12;
  for(i=0;i<2;i++)for(j=0;j<sizeof(matrices[i]);j++)if(((u8*)&matrices[i])[j]!=(u8)(j*29+c->seed*11+90))return 13;
  {u32 actual[7];pointSamples(actual,&D_80099B88);pointSamples(actual+3,&D_80099B94);actual[6]=toBits(D_80099F2C);for(i=0;i<7;i++)if(!sameBits(actual[i],c->finals[3+i]))return 11;}
 }
 return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
    return prefix(),definition(SELECTED.read_text(),FN),support,len(rows),excluded


def build_run(head,root,support,label,opt):
    p=O/(label+'.c');exe=p.with_suffix('.bin');assert not p.exists()and not exe.exists();p.write_text(head+'\n'+root+'\n'+support)
    args=native_command(opt)+['-fstrict-aliasing','-flto','-fno-builtin','-fmax-errors=3','-fno-diagnostics-show-caret','-o',str(exe),str(p)]
    q=subprocess.run(args,cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3500:]
    q=subprocess.run([str(exe)],capture_output=True,text=True,timeout=60);assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit=q.returncode,source_SHA256=sha(p),executable_SHA256=sha(exe))


def main():
    dest=O/'native-v24.json';assert not dest.exists()and json.loads((O/'callers-v22.json').read_bytes())['passed'];head,root,support,count,excluded=prepare();profiles=[]
    for opt in('-O0','-O2','-O3'):
        row=build_run(head,root,support,'native-v24-'+opt[1:],opt);assert row['exit']==0,row;profiles.append(row);print(json.dumps(dict(stage='positive',cases=count,**row)),flush=True)
    controls={'inverted_flags':root.replace('!= 0xF) {','== 0xF) {'),'wrong_gate_mask':root.replace('& 0xF)','& 0x1F)'),
              'first_scale':root.replace('* 101.0f','* 100.0f'),'first_bias':root.replace('+ 151.0f','+ 150.0f'),
              'second_scale':root.replace('* 4.0f','* 3.0f'),'matrix_offset':root.replace('+ 0x40','+ 0x44'),
              'first_range':root.replace('% 6U + 5U','% 5U + 5U'),'second_range':root.replace('% 156U','% 155U'),
              'burst_scale':root.replace('* 2496.0f','* 2495.0f'),'header_kind':root.replace('header.unk0 = 3','header.unk0 = 2'),
              'header_callback':root.replace('header.unk1 = -1','header.unk1 = 0'),'timer_range':root.replace('% 6U + 10U','% 5U + 10U'),
              'factory_range':root.replace('% 201U','% 200U'),'factory_context':root.replace('255, 255, 255, 255, 0, 0, 255, 0','255, 255, 255, 255, 0, 0, 255, 1'),
              'wrong_coordinate':root.replace('(s32)position.point.unk8','(s32)position.point.unk4')}
    negatives=[]
    for label,body in controls.items():
        assert body!=root;row=build_run(head,body,support,'native-v24-bad-'+label,'-O2');assert row['exit']==11,(label,row);negatives.append(dict(control=label,**row));print(json.dumps(dict(stage='ordinary_negative',control=label,exit=row['exit'])),flush=True)
    result=dict(passed=True,cases_per_profile=count,guest_only_invalid_coordinate_cast_cases=excluded,profiles=profiles,effective_defined_C_negative_controls=len(negatives),negative_controls=negatives,ordinary_exit11_required_no_signal_credit=True,actual_SDK_actor_Header6_Header2_12_and_point_arrays=True,strict_aliasing_LTO_and_all_UBSan_traps_enabled=True,all10_call_arguments_order_values_and_live_mutations_observed=True,only_initialized_Header_fields_compared=True,two_live_actor_addresses_and_full_actor_matrix_canaries=True,no_dereference_of_expired_stack_point=True,NaNs_compared_as_NaNs_other_float_bits_exact=True,helpers_are_explicit_typed_observers_not_deep_implementations=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='negative_controls'}),flush=True)


if __name__=='__main__':main()
