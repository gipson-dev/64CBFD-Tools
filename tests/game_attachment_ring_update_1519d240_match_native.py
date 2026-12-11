"""SDK32 actual updater/factory/copy/dispatcher, bounded defined-C controls."""
from tools.tests.game_attachment_ring_update_1519d240_match_caller import *
from tools.tests.test_game_projected_packet_draw import native_command
def native_cases():
    seen=set()
    for c in corpus():
        if c.alias_dt:continue
        c=replace(c,phase=0)
        if c not in seen:seen.add(c);yield 0,c
    for c in parent_cases():
        c=replace(c,phase=0)
        if c not in seen:seen.add(c);yield 1,c
def row(m,p):
    result=[read(m,p+i*4)for i in range(7)]+[read(m,p+28,2),read(m,p+30,2),m[p+32],(m[p+33]<<16)|(m[p+34]<<8)|m[p+35]]
    hexes=lambda values:','.join('0x%Xu'%U(v)for v in values)
    return '{{'+hexes(result[:3])+'},{'+hexes(result[3:6])+'},'+hexes(result[6:])+'}'
def prepare():
    provider=(B/'conker/src/game/generated_174BF0.c').read_text();source=SELECTED.read_text();a=provider.index('typedef struct { s32 words[9]; } EffectOptional15147A80;');b=provider.index('void *func_15167A68(',a)
    head=prefix();old='void func_1516972C(struct102 *);';assert head.count(old)==1;head=head.replace(old,'',1)
    head+='\n'+provider[a:b]+definition(source,FN).split('{',1)[0]+';\nvoid func_15147740(u8*);void func_1516972C(u8*);\nextern s32(*D_8008A200[])(u8*);extern s32(*D_8008A23C[])(u8*);extern s32(*D_8008A284[])(u8*);\nvoid *func_15167A68(s32,s32,s32,s32,u8,u8);u8 *func_1515D480(s32);u8 *func_1515D440(void);extern s32 D_80082FA0;\n'
    cases=[];initials=[];finals=[];count=0;copy_cases=0;parent_count=0
    for mode,c in native_cases():
        initial=parent_fixture(c)if mode else fixture(c)
        if mode:expected,calls=parent_reference(initial,c);answer=0;parent_count+=1
        else:expected,answer,_=reference(initial,c);calls=[(ENTRY,(EFFECT,))]
        index=len(initials)
        for j in range(c.capacity):initials.append(row(initial,PARTICLES+j*36));finals.append(row(expected,PARTICLES+j*36))
        trace=0
        for t,args in calls:assert args==(EFFECT,);trace=(trace<<4)|{ENTRY:1,OTHER:2,DESTROY:3}[t]
        copy_only=not mode and c.tail==c.front and signed8(c.count)>0 and not(c.count<2 and c.flags&1)
        copy_cases+=copy_only
        values=[mode,c.capacity,c.front,c.tail,c.count,c.flags,c.ticks,c.dt,c.seed,index,read(initial,EFFECT+28,2),read(initial,EFFECT+30,2),initial[EFFECT+36],initial[EFFECT+47],initial[EFFECT+48],getattr(c,'other_result',1),answer,expected[EFFECT+44],expected[EFFECT+45],expected[PAYLOAD+6],read(expected,EFFECT+28,2),trace,copy_only]
        values+=[read(initial,EFFECT+84+i*4)for i in range(3)]+[read(expected,EFFECT+84+i*4)for i in range(3)]
        hexes=lambda values:','.join('0x%Xu'%U(v)for v in values)
        cases.append('{'+hexes(values[:23])+',{'+hexes(values[23:26])+'},{'+hexes(values[26:29])+'}}');count+=1
    golden='''typedef struct {u32 point[3],velocity[3],scale,remaining,delay,opacity,reserved;} EntryImage;
struct Case{u32 mode,capacity,front,tail,count,flags,ticks,dt,seed,entryStart,lifetime,headerFlags,action,first,second,otherResult,answer,finalCount,finalFront,finalFlags,finalLifetime,trace,copyOnly,initialPosition[3],finalPosition[3];};
static const EntryImage initialEntries[]={\n'''+',\n'.join(initials)+'\n};\nstatic const EntryImage finalEntries[]={\n'+',\n'.join(finals)+'\n};\nstatic const struct Case cases[]={\n'+',\n'.join(cases)+'\n};\n'
    observers=r'''
GOLDEN
f32 D_800BE9A4;s32 D_800BE9E4,D_80082FA0;
s32(*D_8008A200[15])(u8*);s32(*D_8008A23C[18])(u8*);s32(*D_8008A284[8])(u8*);
static u8 *buffer;static const struct Case*c;static u32 error,trace,allocations,copyChecks;
static void put32(void*p,u32 v){u8*b=p;u32 i;for(i=0;i<4;i++)b[i]=(u8)(v>>(i*8));}
static u32 get32(const void*p){const u8*b=p;u32 v=0,i;for(i=0;i<4;i++)v|=(u32)b[i]<<(i*8);return v;}
static void put16(void*p,u32 v){u8*b=p;b[0]=(u8)v;b[1]=(u8)(v>>8);}
static u32 get16(const void*p){const u8*b=p;return(u32)b[0]|((u32)b[1]<<8);}
static void fill(void*p,u32 n,u32 offset){u32 i;for(i=0;i<n;i++)((u8*)p)[i]=(u8)((i+offset)*13+c->seed*19+90);}
static void*allocate(u32 n){u32 args[6]={0,n,3,0x22,0xffffffffu,0},answer;__asm__ volatile("int $0x80":"=a"(answer):"0"(90),"b"(args):"memory");return(void*)answer;}
void bzero(void*p,int n){int i;for(i=0;i<n;i++)((u8*)p)[i]=0;}
u8*func_1515D480(s32 n){(void)n;error=18;return NULL;}
u8*func_1515D440(void){error=18;return NULL;}
void *func_15167A68(s32 kind,s32 context,s32 size,s32 one,u8 channel,u8 final){
 allocations++;if(kind!=34||context||((u32)size!=256+c->capacity*36)||one!=1||channel||final!=1)error=18;return buffer;
}
static s32 observedRoot(u8*p){if(p!=buffer)error=16;trace=(trace<<4)|1;return func_1519D240(p);}
static s32 other(u8*p){if(p!=buffer)error=16;trace=(trace<<4)|2;return(s32)c->otherResult;}
void func_1516972C(u8*p){if(p!=buffer)error=16;trace=(trace<<4)|3;}
static void imageWrite(AttachmentParticle1519D240*p,const EntryImage*r){u32 i;
 for(i=0;i<3;i++){put32(&p->position.v[i],r->point[i]);put32(&p->velocity[i],r->velocity[i]);}
 put32(&p->scale,r->scale);p->remaining=(s16)r->remaining;p->delay=(s16)r->delay;p->opacity=(u8)r->opacity;
 for(i=0;i<3;i++)p->reserved21[i]=(u8)(r->reserved>>(8*(2-i)));
}
static s32 imageEqual(AttachmentParticle1519D240*p,const EntryImage*r){u32 i;
 for(i=0;i<3;i++)if(get32(&p->position.v[i])!=r->point[i]||get32(&p->velocity[i])!=r->velocity[i])return 0;
 if(get32(&p->scale)!=r->scale||(u16)p->remaining!=r->remaining||(u16)p->delay!=r->delay||p->opacity!=r->opacity)return 0;
 for(i=0;i<3;i++)if(p->reserved21[i]!=(u8)(r->reserved>>(8*(2-i))))return 0;return 1;
}
static s32 run(void){u32 n,i,j,mxcsrBefore,mxcsrAfter;OwnerEffectRequest1519D030 request;u8*result;OwnerEffectPayload1519D030*payload;AttachmentParticle1519D240*entries;u8 headerBefore[160],payloadBefore[96],canary[32];s32 answer;
 buffer=allocate(8192);if((u32)buffer>=0xfffff000u)return 19;
 for(i=0;i<15;i++)D_8008A200[i]=other;D_8008A200[3]=observedRoot;
 for(i=0;i<18;i++)D_8008A23C[i]=other;for(i=0;i<8;i++)D_8008A284[i]=other;
 for(n=0;n<sizeof(cases)/sizeof(cases[0]);n++){
  c=&cases[n];error=trace=allocations=0;fill(buffer,8192,32);
  for(i=0;i<sizeof(request);i++)((u8*)&request)[i]=0;request.count=(u8)c->capacity;
  result=func_15147A80(&request,96,36,3,3,3,0,0,NULL,0,0);
  if(error||result!=buffer||allocations!=1)return 18;
  payload=(OwnerEffectPayload1519D030*)((EffectCore15147A80*)buffer)->payload;entries=(AttachmentParticle1519D240*)((EffectCore15147A80*)buffer)->end;
  if((u8*)payload!=buffer+160||(u8*)entries!=buffer+256)return 18;
  fill(payload,96,32);payload->binding.flags=(u8)c->flags;put32(&payload->firstScale,0x3fc00000u);put32(&payload->field30,0x3f000000u);put32(&payload->field34,0xbe000000u);
  {static const s16 factor[5]={-3,-1,0,1,32767};payload->field46=factor[c->seed%5];}
  for(i=0;i<c->capacity;i++)imageWrite(&entries[i],&initialEntries[c->entryStart+i]);
  buffer[37]=(u8)c->capacity;buffer[44]=(u8)c->count;buffer[45]=(u8)c->front;buffer[46]=(u8)c->tail;buffer[36]=(u8)c->action;buffer[47]=(u8)c->first;buffer[48]=(u8)c->second;
  put16(buffer+28,c->lifetime);put16(buffer+30,c->headerFlags);
  for(i=0;i<3;i++)put32(&((EffectCore15147A80*)buffer)->position[i],c->initialPosition[i]);
  put32(&D_800BE9A4,c->dt);put32(&D_800BE9E4,c->ticks);
  for(i=0;i<160;i++)headerBefore[i]=buffer[i];for(i=0;i<96;i++)payloadBefore[i]=((u8*)payload)[i];for(i=0;i<32;i++)canary[i]=((u8*)entries)[c->capacity*36+i];
  __asm__ volatile("stmxcsr %0":"=m"(mxcsrBefore));mxcsrBefore&=~63u;__asm__ volatile("ldmxcsr %0"::"m"(mxcsrBefore));
  if(c->mode){func_15147740(buffer);answer=0;}else answer=observedRoot(buffer);
  __asm__ volatile("stmxcsr %0":"=m"(mxcsrAfter));
  if(!c->mode&&(u32)answer!=c->answer)return 11;
  if(buffer[44]!=c->finalCount||buffer[45]!=c->finalFront||get16(buffer+28)!=c->finalLifetime)return 12;
  if(payload->binding.flags!=c->finalFlags)return 13;
  for(i=0;i<3;i++)if(get32(&((EffectCore15147A80*)buffer)->position[i])!=c->finalPosition[i])return 14;
  for(i=0;i<c->capacity;i++)if(!imageEqual(&entries[i],&finalEntries[c->entryStart+i]))return 14;
  for(i=0;i<160;i++)if(i!=44&&i!=45&&!(i>=84&&i<96)&&!(c->mode&&(i==28||i==29))&&buffer[i]!=headerBefore[i])return 15;
  for(i=0;i<96;i++)if(i!=6&&((u8*)payload)[i]!=payloadBefore[i])return 15;
  for(i=0;i<32;i++)if(((u8*)entries)[c->capacity*36+i]!=canary[i])return 15;
  if(error||trace!=c->trace)return 16;
  if(c->copyOnly){copyChecks++;if(mxcsrBefore!=mxcsrAfter)return 17;}
  for(j=256+c->capacity*36+32;j<8192;j++)if(buffer[j]!=(u8)((j+32)*13+c->seed*19+90))return 15;
 }
 return copyChecks?0:17;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=(u32)run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    return head,definition(source,FN),definition(provider,'func_15147A80'),definition((B/'conker/src/libultra/libc/string.c').read_text(),'memcpy'),definition(provider,'func_15147740'),observers.replace('GOLDEN',golden),dict(cases=count,parent_cases=parent_count,copy_only_MXCSR_cases=copy_cases,golden_SHA256=hashlib.sha256(golden.encode()).hexdigest())
def build_run(parts,label,opt,reuse=None):
    head,root,factory,copy,parent,observers,meta=parts;header=O/'native-contract-v20.h'
    if header.exists():assert header.read_text()==head
    else:header.write_text(head)
    flags=native_command(opt)+['-fno-builtin','-fstrict-aliasing','-flto','-Wlto-type-mismatch','-fmax-errors=3','-fno-diagnostics-show-caret'];objects=[];support={}
    for role,text in(('root',root),('factory',factory),('copy',copy),('parent',parent),('observers',observers)):
        if reuse and role!='root':objects.append(reuse[role]);continue
        p=O/(label+'-'+role+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text('#include "'+header.name+'"\n'+text+'\n')
        q=subprocess.run(flags+['-c',str(p),'-o',str(obj)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
        assert q.returncode==0 and not(q.stdout or q.stderr),(role,q.stdout+q.stderr);objects.append(obj)
        if role!='root':support[role]=obj
    exe=O/(label+'.bin');assert not exe.exists();q=subprocess.run(flags+[str(p)for p in objects]+['-o',str(exe)],cwd=R,capture_output=True,text=True);(O/(label+'-link.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],capture_output=True,text=True,timeout=45);assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit=q.returncode,executable_SHA256=sha(exe),**meta),support
def main():
    dest=O/'native-v20.json';assert not dest.exists()and json.loads((O/'guest-v15.json').read_bytes())['passed']and json.loads((O/'caller-v19.json').read_bytes())['passed']
    parts=prepare();results=[];support=None
    for opt in('-O0','-O2','-O3'):
        result,objects=build_run(parts,'native-v20-'+opt[1:],opt);assert result['exit']==0,result;results.append(result)
        if opt=='-O2':support=objects
    changes={
      'early_count_gate':('count < 2 &&','count < 1 &&'),
      'opacity':('particle->opacity = 255;','particle->opacity = 254;'),
      'x_drag':('particle->velocity[0] *= payload->field30;','particle->velocity[0] *= payload->field34;'),
      'y_acceleration':('particle->velocity[1] += payload->firstScale *','particle->velocity[1] += payload->field30 *'),
      'z_drag':('particle->velocity[2] *= payload->field30;','particle->velocity[2] *= 1.0f;'),
      'x_motion':('entries[cursor].velocity[0] *','entries[cursor].velocity[1] *'),
      'delay_direction':('(u32)delay - (u32)D_800BE9E4','(u32)delay + (u32)D_800BE9E4'),
      'scale_growth':('particle->scale += D_800BE9A4 * payload->field34;','particle->scale += D_800BE9A4 * payload->field30;'),
      'retired_flag':('payload->binding.flags &= ~2;','payload->binding.flags &= ~4;'),
      'retired_count':('(*(s8 *)(effect + 0x2C))--;','(*(s8 *)(effect + 0x2C)) += 0;'),
      'retired_lifetime':('entries[front].remaining = 0;','entries[front].remaining = 1;'),
      'copy_z':('= entries[front].position.v[2];','= entries[front].position.v[0];'),
      'return_status':('    return 1;','    return 2;')}
    controls=[]
    for name,(old,new)in changes.items():
        variant=list(parts);assert variant[1].count(old)==1,(name,variant[1].count(old));variant[1]=variant[1].replace(old,new,1)
        result,_=build_run(tuple(variant),'negative-v20-'+name,'-O2',support);assert 11<=result['exit']<=19,(name,result);controls.append(dict(name=name,**result))
    result=dict(passed=True,profiles=results,ordinary_defined_C_negative_controls=len(controls),controls=controls,actual_five_translation_units=True,actual_updater_factory_SDK_copy_and_dispatcher_C_bodies=True,registered_updater_called_behind_typed_argument_observer=True,other_callbacks_destructor_allocator_and_bzero_are_typed_boundaries=True,actual_factory_float_position_array_preserved=True,no_incompatible_vector_or_static_byte_array_fixture_views=True,copy_only_bitpatterns_preserve_actual_MXCSR=True,strict_aliasing_LTO_and_trap_UBSan=True,O2_support_objects_reused_for_controls_with_identical_sources=True,no_signal_timeout_or_invalid_access_control_credit=True,guest_only_alias_and_stack_phase_variations_excluded=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='controls'}),flush=True)
if __name__=='__main__':main()
