"""SDK32 execution of the complete sequenced selector and effective wrong bodies."""
from tools.tests.game_actor_effect_selector_15070f60_match_guest import *
from tools.tests.game_actor_effect_selector_15070f60_match_interfaces import prefix
from tools.tests.test_game_projected_packet_draw import native_command
import os,shutil


def fmt(xs):return ','.join('0x%Xu'%U(v)for v in xs)


def prepare():
    rows=[];excluded=0;original_words=variants()[0]
    for c in corpus():
        machine=Machine(original_words,c);end,calls,observations=reference(c,fixture(c),machine.before)
        if calls:
            memory=fixture(c);live={};home=STACK+c.phase-152
            for n,(target,args)in enumerate(calls[:8]):publish(live,target,args);helper_effect(memory,c,target,n,args,home,live)
            if any(not math.isfinite(floating(v))or not -2147483648.<=floating(v)<2147483648. for v in vector(memory,live['point'])):
                excluded+=1;continue
        events=[];obs=iter(observations)
        for target,args in calls:
            a=list(args);samples=[];floatmask=argmask=0
            if target==TRANSFORM:
                _,v,matrix=next(obs);samples=list(v);a[:2]=[0,0];floatmask=7;assert matrix==a[2]
            elif target==BURST:
                _,first,second,parameters,position=next(obs);samples=list(first+second+parameters+position);floatmask=(1<<11)-1;argmask=1<<7;a[0]=1 if a[0]==ACTOR else 2
                for i in(2,3,4,8):a[i]=0
            elif target==FACTORY:
                _,h,position,point=next(obs);samples=[h[0],h[1],int.from_bytes(h[2:4],'big'),h[4],*position,*point];floatmask=7<<7;a[:2]=[0,0]
            elif target in(FIRST_EFFECT,SECOND_EFFECT):
                _,point,h,position,parameters,first=next(obs);samples=list(point+h+position+parameters+first);floatmask=7|(31<<10);argmask=14;a[0]=0
            a+=[0]*(14-len(a));samples+=[0]*(20-len(samples))
            events.append('{'+fmt((target,len(args),floatmask,argmask))+',{'+fmt(a)+'},{'+fmt(samples)+'}}')
        events+=['{0,0,0,0,{0},{0}}']*(12-len(events))
        finals=[1 if read(end,CURRENT)==ACTOR else 2,end[ACTOR+116],1 if read(end,ACTOR+468)==MATRIX else 0,*vector(end,FIRST),*vector(end,SECOND),read(end,BIAS)]
        rows.append('{'+fmt((c.opcode,c.flags,c.matrix,c.mutation,c.outcome,c.seed,len(calls)))+',{'+fmt(c.first)+'},{'+fmt(c.second)+'},{'+fmt(c.randoms)+'},{'+fmt(c.floats)+'},'+fmt((c.bias,))+',{'+fmt(c.position)+'},{'+fmt(finals)+'},{'+','.join(events)+'}}')
    support='''
struct Event{u32 target,argc,floatMask,argMask,args[14],samples[20];};
struct TestCase{u32 opcode,flags,matrix,mutation,outcome,seed,count;u32 first[3],second[3],randoms[4],floats[3],bias,position[3],finals[10];struct Event events[12];};
static const struct TestCase cases[]={
'''+',\n'.join(rows)+'''\n};\n'''+r'''
typedef struct{u8 prefix[32];struct127 actor;u8 tail[32];}ActorStorage;
typedef union{struct255 alignment;u8 bytes[0x440];}MatrixStorage;
static ActorStorage instances[2],expected[2];static MatrixStorage matrices[2];
static struct127*actorA,*actorB;static volatile u32 addressIndex;static const struct TestCase*active;
static u32 error,callCount,rngCount,floatCount;static f32*retained,*firstPoint,*retainedParameters;
static Header*retainedHeader;static Header2*retainedPosition;static struct225 result;
struct127*D_800D154C;struct17 D_80099BA0,D_80099BAC;f32 D_80099F2C;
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
  D_80099BA0.unk0=1.25f;D_80099BA0.unk4=-2.5f;D_80099BA0.unk8=3.75f;
  D_80099BAC.unk0=-4.25f;D_80099BAC.unk4=5.5f;D_80099BAC.unk8=-6.75f;D_80099F2C=100.5f;
 }
 if((active->mutation&4)&&retained)retained[n%3]+=(f32)(n+1)*.25f;
 if((active->mutation&8)&&n==5)D_80099F2C=-37.5f;
 if((active->mutation&16)&&target==0x15102b38u){retained[0]=-7.75f;retained[1]=9.5f;retained[2]=11.25f;}
 if((active->mutation&32)&&n==8){retained[0]=123.5f;retained[1]=-321.5f;retained[2]=222.5f;}
 if((active->mutation&64)&&n==4&&firstPoint){firstPoint[0]=-8.f;firstPoint[1]=13.f;firstPoint[2]=21.f;}
 if((active->mutation&128)&&n==7&&retainedParameters){retainedParameters[0]=-19.5f;retainedParameters[1]=27.25f;}
 if((active->mutation&256)&&target==0x151d5404u&&retainedHeader&&retainedPosition){retainedHeader->unk0=7;retainedHeader->unk2=23;retainedPosition->unk0=13;retainedPosition->unk4=-17;retainedPosition->unk8=19;}
}
static void observe(u32 t,u32 argc,const u32*args,const u32*samples,u32 count){
 u32 i,n=callCount;const struct Event*e;if(n>=active->count){error=11;return;}e=&active->events[n];if(t!=e->target||argc!=e->argc)error=11;
 for(i=0;i<argc;i++)if((e->argMask&(1u<<i))?!sameBits(args[i],e->args[i]):args[i]!=e->args[i])error=11;
 for(i=0;i<count;i++)if((e->floatMask&(1u<<i))?!sameBits(samples[i],e->samples[i]):samples[i]!=e->samples[i])error=11;
 mutate(t,n);callCount++;
}
s32 func_150ADA20(void){u32 a[1]={0};observe(0x150ada20u,0,a,a,0);if(rngCount>=4){error=11;return 0;}return(s32)active->randoms[rngCount++];}
f32 func_150ADA68(void){u32 a[1]={0};observe(0x150ada68u,0,a,a,0);if(floatCount>=3){error=11;return 0;}return fromBits(active->floats[floatCount++]);}
void func_15143134(f32*input,f32*output,u8*matrix){u32 i,s[3],a[3]={0,0,matrixAddress(matrix)};for(i=0;i<3;i++)s[i]=toBits(input[i]);firstPoint=input;retained=output;for(i=0;i<3;i++)output[i]=fromBits(active->position[i]);observe(0x15143134u,3,a,s,3);}
void*func_15102B38(struct127*owner,u8 kind,struct17*first,struct17*second,f32*parameters,s16 n,u8 p,f32 value,struct17*position,u8 alpha,s32 zero,s16 minus,u8 ff,s32 context){
 u32 a[14]={owner==actorA?1u:owner==actorB?2u:0u,kind,0,0,0,(u32)(s32)n,p,toBits(value),0,alpha,(u32)zero,(u32)(s32)minus,ff,(u32)context};u32 s[11];
 if((void*)first!=(void*)firstPoint||(void*)position!=(void*)retained||first==second||first==position||second==position)error=11;
 retainedParameters=parameters;pointSamples(s,first);pointSamples(s+3,second);s[6]=toBits(parameters[0]);s[7]=toBits(parameters[1]);pointSamples(s+8,position);
 observe(0x15102b38u,14,a,s,11);return active->outcome?&result:0;
}
struct225*func_151602C0(Header*h,Header2*p,s32 count,s32 a3,s32 a4,s32 a5,u8 a6,u8 a7,s32 a8,u8 a9,s32 context){
 u32 a[11]={0,0,(u32)count,(u32)a3,(u32)a4,(u32)a5,a6,a7,(u32)a8,a9,(u32)context};
 u32 s[10]={(u8)h->unk0,(u8)h->unk1,(u16)h->unk2,(u8)h->unk4,(u32)p->unk0,(u32)p->unk4,(u32)p->unk8,0,0,0};retainedHeader=h;retainedPosition=p;
 if(!retained){error=11;return 0;}s[7]=toBits(retained[0]);s[8]=toBits(retained[1]);s[9]=toBits(retained[2]);observe(0x151602c0u,11,a,s,10);return active->outcome?&result:0;
}
static void effectSamples(u32*s,struct17*p){u32 i;
 if((void*)p!=(void*)retained||!retainedHeader||!retainedPosition||!retainedParameters||!firstPoint){error=11;for(i=0;i<15;i++)s[i]=0;return;}
 pointSamples(s,p);s[3]=(u8)retainedHeader->unk0;s[4]=(u8)retainedHeader->unk1;s[5]=(u16)retainedHeader->unk2;s[6]=(u8)retainedHeader->unk4;
 s[7]=(u32)retainedPosition->unk0;s[8]=(u32)retainedPosition->unk4;s[9]=(u32)retainedPosition->unk8;
 s[10]=toBits(retainedParameters[0]);s[11]=toBits(retainedParameters[1]);for(i=0;i<3;i++)s[12+i]=toBits(firstPoint[i]);
}
void func_151D5404(struct17*p,f32 a1,f32 a2,f32 a3,s32 a4,s32 a5,s32 a6,s32 a7){u32 a[8]={0,toBits(a1),toBits(a2),toBits(a3),(u32)a4,(u32)a5,(u32)a6,(u32)a7},s[15];effectSamples(s,p);observe(0x151d5404u,8,a,s,15);}
void func_151D5334(struct17*p,f32 a1,f32 a2,f32 a3,s32 a4,s32 a5,s32 a6){u32 a[7]={0,toBits(a1),toBits(a2),toBits(a3),(u32)a4,(u32)a5,(u32)a6},s[15];effectSamples(s,p);observe(0x151d5334u,7,a,s,15);}
static s32 run(void){u32 n,i,j,selected;const struct TestCase*c;struct127*expectedA;
 for(n=0;n<sizeof(cases)/sizeof(cases[0]);n++){
  c=&cases[n];active=c;addressIndex=n&1;selected=addressIndex;actorA=&instances[selected].actor;actorB=&instances[selected^1].actor;
  for(i=0;i<2;i++){fill(&instances[i],sizeof(instances[i]),c->seed);fill(&matrices[i],sizeof(matrices[i]),c->seed);}
  actorA->unk74=(u8)c->flags;actorA->unk1D4=c->matrix?(struct255*)matrices[0].bytes:0;actorB->unk74=1;actorB->unk1D4=(struct255*)matrices[1].bytes;
  expected[0]=instances[0];expected[1]=instances[1];D_800D154C=actorA;setVector(&D_80099BA0,c->first);setVector(&D_80099BAC,c->second);D_80099F2C=fromBits(c->bias);
  error=callCount=rngCount=floatCount=0;retained=firstPoint=retainedParameters=0;retainedHeader=0;retainedPosition=0;func_15070F60((u8)c->opcode);
  retained=firstPoint=retainedParameters=0;retainedHeader=0;retainedPosition=0;
  if(error||callCount!=c->count||rngCount!=(c->count?4u:0u)||floatCount!=(c->count?3u:0u))return 11;
  if(D_800D154C!=(c->finals[0]==1?actorA:actorB))return 11;expectedA=&expected[selected].actor;expectedA->unk74=(u8)c->finals[1];expectedA->unk1D4=c->finals[2]?(struct255*)matrices[0].bytes:0;
  for(i=0;i<2;i++)for(j=0;j<sizeof(instances[i]);j++)if(((u8*)&instances[i])[j]!=((u8*)&expected[i])[j])return 12;
  for(i=0;i<2;i++)for(j=0;j<sizeof(matrices[i]);j++)if(((u8*)&matrices[i])[j]!=(u8)(j*29+c->seed*11+90))return 13;
  {u32 actual[7];pointSamples(actual,&D_80099BA0);pointSamples(actual+3,&D_80099BAC);actual[6]=toBits(D_80099F2C);for(i=0;i<7;i++)if(!sameBits(actual[i],c->finals[3+i]))return 11;}
 }
 return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
    return prefix(),definition(SELECTED.read_text(),FN),support,len(rows),excluded


def compact_closed(paths):
    command=shutil.which('compact.exe')
    if not command or not os.environ.get('WSL_INTEROP'):return False
    # Only this test's completed output files are compressed. This preserves
    # every path/content/mtime; no production, baseline or context is touched.
    for p in paths:
        before=sha(p);st=p.stat();win=subprocess.check_output(['wslpath','-w',str(p)],text=True).strip()
        q=subprocess.run([command,'/C','/A','/I','/Q',win],capture_output=True,text=True,errors='replace');assert q.returncode==0,(p,q.stdout,q.stderr)
        assert sha(p)==before and p.stat().st_size==st.st_size
        if p.stat().st_mtime_ns!=st.st_mtime_ns:os.utime(p,ns=(st.st_atime_ns,st.st_mtime_ns))
        assert p.stat().st_mtime_ns==st.st_mtime_ns
    return True


def build_run(head,root,support,label,opt):
    p=O/(label+'.c');exe=p.with_suffix('.bin');assert not p.exists()and not exe.exists();p.write_text(head+'\n'+root+'\n'+support)
    args=native_command(opt)+['-fstrict-aliasing','-flto','-fno-builtin','-fmax-errors=3','-fno-diagnostics-show-caret','-o',str(exe),str(p)]
    q=subprocess.run(args,cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3500:]
    q=subprocess.run([str(exe)],capture_output=True,text=True,timeout=60);assert not(q.stdout or q.stderr)
    row=dict(profile=opt,exit=q.returncode,source_SHA256=sha(p),executable_SHA256=sha(exe));row['closed_outputs_losslessly_compressed']=compact_closed((p,exe));return row


def main():
    dest=O/'native-v23.json';assert not dest.exists()and json.loads((O/'callers-v21.json').read_bytes())['passed'];head,root,support,count,excluded=prepare();profiles=[]
    for opt in('-O0','-O2','-O3'):
        row=build_run(head,root,support,'native-v23-'+opt[1:],opt);assert row['exit']==0,row;profiles.append(row);print(json.dumps(dict(stage='positive',cases=count,**row)),flush=True)
    late=root.replace('    s32 mode;','    s32 mode;\n    u32 finalRandom;').replace('        integerPosition.unk0 =','        finalRandom = (u32)func_150ADA20();\n        integerPosition.unk0 =').replace('(u32)func_150ADA20() % 201U','finalRandom % 201U')
    a=root.index('        func_151D5404(');z=root.index('\n',root.index('        func_151D5334(',a));lines=root[a:z].splitlines();assert len(lines)==2
    controls={'wrong_selector_mask':root.replace('choice != 0','(choice & 1) != 0'),'inverted_gate':root.replace('!= 0xF) {','== 0xF) {'),'wrong_matrix_stride':root.replace('<< 6','<< 5'),'first_scale':root.replace('* 180.0f','* 179.0f'),'first_bias':root.replace('+ 150.0f','+ 149.0f'),'second_scale':root.replace('* 2.0f','* 3.0f'),'second_bias':root.replace('+ 2.5f','+ 2.0f'),'first_rng_range':root.replace('% 5U + 5U','% 4U + 5U'),'second_rng_range':root.replace('% 156U','% 155U'),'burst_scale':root.replace('4000.0f','3999.0f'),'header_kind':root.replace('header.unk0 = 3','header.unk0 = 2'),'timer_range':root.replace('% 5U + 3U','% 4U + 3U'),'factory_range':root.replace('% 201U','% 200U'),'late_integer_snapshot':late,'wrong_coordinate':root.replace('(s32)position.point.unk8','(s32)position.point.unk4'),'first_point_scale':root.replace('506.0f','505.0f'),'second_point_kind':root.replace('0.000987166888f, 5,','0.000987166888f, 4,'),'reordered_point_submissions':root[:a]+'\n'.join(reversed(lines))+root[z:]}
    negatives=[]
    for label,body in controls.items():
        assert body!=root;row=build_run(head,body,support,'native-v23-bad-'+label,'-O2');assert row['exit']==11,(label,row);negatives.append(dict(control=label,**row));print(json.dumps(dict(stage='ordinary_negative',control=label,exit=row['exit'])),flush=True)
    result=dict(passed=True,cases_per_profile=count,guest_only_invalid_coordinate_cast_cases=excluded,profiles=profiles,effective_normal_exit11_controls=len(negatives),negative_controls=negatives,strict_aliasing_LTO_and_all_UBSan_traps_enabled=True,actual_SDK_actor_point_arrays_Header6_Header2_12_and_volatile_byte_argument=True,all12_calls_arguments_order_live_values_and_header_initialized_fields_observed=True,all512_legal_retained_object_mutation_combinations=True,two_live_actor_addresses_and_full_actor_matrix_canaries=True,no_dereference_of_expired_stack_objects=True,NaN_float_observations_compared_as_NaNs_other_bits_exact=True,opaque_typed_helpers_not_deep_implementations=True,closed_output_compression_preserves_all_test_source_and_binary_hashes=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='negative_controls'}),flush=True)


if __name__=='__main__':main()
