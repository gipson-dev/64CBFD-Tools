"""Run the SDK32 C body with live typed observers and effective wrong bodies."""
from tools.tests.game_directional_callback_emitter_150e68b0_match_guest import *
from tools.tests.game_directional_callback_emitter_150e68b0_match_interfaces import prefix,root
from tools.tests.test_game_projected_packet_draw import native_command
import os,shutil

def fmt(values):return ','.join('0x%Xu'%U(v)for v in values)

def prepare():
    rows=[];excluded_index=excluded_cast=0
    for c in corpus():
        if c.index&255>=4:excluded_index+=1;continue
        final,calls,observations=reference(c,fixture(c))
        if any(t==FACTORY for t,_ in calls):
            value=F(F(floating(c.floats[3])*70.)+30.)
            if not math.isfinite(value)or not -32768.<=value<32768.:excluded_cast+=1;continue
        obs=iter(observations);events=[];basis_called=any(t in BASES for t,_ in calls)
        for t,args in calls:
            a=list(args);values=[];mask=0;kind=0
            if t in TARGETS:a[0]=0
            elif t in ORIGINS:a[0]=0
            elif t in BASES:a=[0]*4
            elif t==COPY:a=[1,0,68]
            if t==FRNG or t in ORIGINS or t in BASES or t in(FACTORY,COPY):
                o=next(obs)
                if o[0]=='basis':kind=1;values=list(o[1]+o[2]+o[3]);mask=(1<<9)-1
                elif o[0]=='live':kind=2;values=list(o[1]);mask=(1<<len(values))-1
                else:
                    assert o[0]=='copy';kind=3;packet=o[1];values=list(struct.unpack('>15I',packet[:60]))+[int.from_bytes(packet[60:62],'big'),int.from_bytes(packet[62:64],'big'),packet[64]];mask=(1<<15)-1
                    if not basis_called:mask&=~((1<<6)|(1<<7))
            a+=[0]*(8-len(a));count=len(values);values+=[0]*(18-count)
            events.append('{'+fmt((t,len(args),kind,count,mask))+',{'+fmt(a)+'},{'+fmt(values)+'}}')
        events+=['{0,0,0,0,0,{0},{0}}']*(9-len(events))
        d=TABLE+(c.index&255)*16
        finals=[final[GATE],final[MODE],read(final,d),final[d+4],final[d+5],final[d+6],read(final,d+8,2),read(final,d+10,2),final[d+12],*(read(final,a)for a in CONSTANTS)]
        rows.append('{'+fmt((c.index,c.actor,c.gate,c.mode,c.origin,c.target,c.basis,c.threshold,c.size0,c.size1,c.kind,c.mutation,c.outcome,c.seed,len(calls)))+',{'+fmt(c.floats)+'},{'+fmt(c.target_point)+'},{'+fmt(c.origin_point)+'},{'+fmt(c.basis_values)+'},{'+fmt(finals)+'},{'+','.join(events)+'}}')
    support='''
struct Event{u32 target,argc,kind,count,floatMask,args[8],samples[18];};
struct TestCase{u32 index,actor,gate,mode,origin,target,basis,threshold,size0,size1,kind,mutation,outcome,seed,count;u32 floats[4],targetPoint[3],originPoint[3],basisValues[8],finals[12];struct Event events[9];};
static const struct TestCase cases[]={
'''+',\n'.join(rows)+'''\n};\n'''+r'''
typedef struct{u8 prefix[32];struct127 actor;u8 suffix[32];}ActorStorage;
typedef union{struct260 header;struct{u8 prefix[40];DirectionalEffectPayload113D60 payload;}view;u8 bytes[192];}OutputStorage;
static ActorStorage actors[2],expectedActors[2];static OutputStorage output;
static struct127*activeActor;static volatile u32 addressIndex;static u32 tag;
static const struct TestCase*active;static u32 error,callCount,floatCount;
static f32*liveTarget,*liveOrigin,*liveBasis;static u32 basisCalled;
u8 D_800C35EA,D_800C35E8;DirectionalEffectDescriptor113D60 D_800A1190[4];
f32 D_800A12F8,D_800A12FC,D_800A1300;
static f32 fromBits(u32 x){union{u32 u;f32 f;}v;v.u=x;return v.f;}
static u32 toBits(f32 x){union{u32 u;f32 f;}v;v.f=x;return v.u;}
static u32 sameBits(u32 a,u32 b){return a==b||((a&0x7fffffffu)>0x7f800000u&&(b&0x7fffffffu)>0x7f800000u);}
static void fill(void*p,u32 size,u32 seed){u32 i;for(i=0;i<size;i++)((u8*)p)[i]=(u8)(i*29+seed*11+90);}
static void setPoint(f32*p,const u32*v,u32 size){u32 i;for(i=0;i<size;i++)p[i]=fromBits(v[i]);}
static void finish(u32 t,u32 n){
 DirectionalEffectDescriptor113D60*d=&D_800A1190[active->index&255u];u32 mask=active->mutation;
 if((mask&1u)&&n==0){D_800C35EA=1;D_800C35E8=9;d->probability=1.f;}
 if((mask&2u)&&(t==0x150e6facu||t==0x150e70ccu))d->origin=-1;
 if((mask&4u)&&(t==0x150e6e34u||t==0x150e6ed8u||t==0x150e6f18u))d->basis=-1;
 if((mask&8u)&&liveTarget)liveTarget[n%3]+=(f32)(n+1)*.25f;
 if((mask&16u)&&liveOrigin)liveOrigin[n%3]-=(f32)(n+1)*.5f;
 if((mask&32u)&&(t==0x150e70ecu||t==0x150e71e4u)){d->size0=(s16)0x8001;d->size1=0x7ffe;d->kind=239;}
 if((mask&64u)&&t==0x151491f4u&&liveBasis)liveBasis[0]=-17.5f;
 if((mask&128u)&&t==0x150ada68u&&n>0){D_800A12F8=.5f;D_800A12FC=-.25f;D_800A1300=.25f;}
}
static u32 liveSamples(u32 t,u32*s){u32 n=0,i;
 if(liveTarget)for(i=0;i<3;i++)s[n++]=toBits(liveTarget[i]);
 if(t!=0x150e6e34u&&t!=0x150e6ed8u&&t!=0x150e6f18u&&liveOrigin)for(i=0;i<3;i++)s[n++]=toBits(liveOrigin[i]);
 if(liveBasis)for(i=0;i<8;i++)s[n++]=toBits(liveBasis[i]);return n;
}
static void observe(u32 t,u32 argc,const u32*a,u32 kind,u32 count,const u32*s){
 u32 i,n=callCount;const struct Event*e;if(n>=active->count){error=11;callCount++;return;}e=&active->events[n];
 if(t!=e->target||argc!=e->argc||kind!=e->kind||count!=e->count)error=11;
 for(i=0;i<argc;i++)if(a[i]!=e->args[i])error=11;
 for(i=0;i<count;i++)if(kind==3&&(i==6||i==7)&&!basisCalled)continue;else if((e->floatMask&(1u<<i))?!sameBits(s[i],e->samples[i]):s[i]!=e->samples[i])error=11;
 callCount++;
}
f32 func_150ADA68(void){u32 a[1]={0},s[18],n=callCount,c=liveSamples(0x150ada68u,s);observe(0x150ada68u,0,a,2,c,s);finish(0x150ada68u,n);if(floatCount>=4){error=11;return 0.f;}return fromBits(active->floats[floatCount++]);}
static void target(u32 t,f32*p,u8*a){u32 args[2]={0,a==(u8*)activeActor?0x30000u:0u},s[1]={0},n=callCount;liveTarget=p;setPoint(p,active->targetPoint,3);observe(t,2,args,0,0,s);finish(t,n);}
static void origin(u32 t,f32*p){u32 args[1]={0},s[18],n=callCount,c;liveOrigin=p;c=liveSamples(t,s);observe(t,1,args,2,c,s);setPoint(p,active->originPoint,3);finish(t,n);}
static void basis(u32 t,s32 a,s32 b,f32*d,f32*p){u32 args[4]={0,0,0,0},s[9],i,n=callCount;f32*o=(f32*)(u32)a;f32*q=(f32*)(u32)b;
 if((liveOrigin&&o!=liveOrigin)||(liveTarget&&q!=liveTarget)||o==q||o==d||q==d)error=11;
 liveOrigin=o;liveTarget=q;liveBasis=p;basisCalled=1;
 for(i=0;i<3;i++){s[i]=toBits(o[i]);s[3+i]=toBits(q[i]);s[6+i]=toBits(d[i]);}
 observe(t,4,args,1,9,s);setPoint(p,active->basisValues,8);finish(t,n);
}
void func_150E6FAC(f32*p,u8*a){target(0x150e6facu,p,a);}void func_150E70CC(f32*p,u8*a){target(0x150e70ccu,p,a);}
void func_150E6E34(f32*p){origin(0x150e6e34u,p);}void func_150E6ED8(f32*p){origin(0x150e6ed8u,p);}void func_150E6F18(f32*p){origin(0x150e6f18u,p);}
void func_150E70EC(s32 a,s32 b,f32*d,f32*p){basis(0x150e70ecu,a,b,d,p);}void func_150E71E4(s32 a,s32 b,f32*d,f32*p){basis(0x150e71e4u,a,b,d,p);}
void(*D_80088A20[3])(f32*)={func_150E6E34,func_150E6ED8,func_150E6F18};
void(*D_80088A2C[2])(f32*,u8*)={func_150E6FAC,func_150E70CC};
void(*D_80088A34[2])(s32,s32,f32*,f32*)={func_150E70EC,func_150E71E4};
struct260*func_151491F4(s16 a0,s8 a1,s8 a2,u8 a3,u8 a4,s32 a5,u8 a6,s32 a7){
 u32 args[8]={(u32)(s32)a0,(u32)(s32)a1,(u32)(s32)a2,a3,a4,(u32)a5,a6,(u32)a7},s[18],n=callCount,c=liveSamples(0x151491f4u,s);
 observe(0x151491f4u,8,args,2,c,s);finish(0x151491f4u,n);return active->outcome?&output.header:0;
}
static void packetSamples(u32*s,const DirectionalEffectPayload113D60*p){u32 i;
 for(i=0;i<8;i++)s[i]=(i>=6&&!basisCalled)?0:toBits(p->basis[i]);
 for(i=0;i<3;i++)s[8+i]=toBits(p->parameters[i]);s[11]=toBits(p->position.x);s[12]=toBits(p->position.y);s[13]=toBits(p->position.z);s[14]=toBits(p->scale);
 s[15]=(u16)p->size0;s[16]=(u16)p->size1;s[17]=p->kind;
}
void*memcpy(void*destination,const void*source,size_t size){u32 i,n=callCount,args[3]={destination==(void*)(output.bytes+40)?1u:0u,0,(u32)size},s[18];
 const DirectionalEffectPayload113D60*p=(const DirectionalEffectPayload113D60*)source;
 if(size!=68||(liveBasis&&(const void*)liveBasis!=source)){error=11;return destination;}
 packetSamples(s,p);observe(0x10022ec0u,3,args,3,18,s);
 for(i=0;i<size;i++)((u8*)destination)[i]=((const u8*)source)[i];finish(0x10022ec0u,n);return destination;
}
static s32 run(void){u32 n,i,j,which;const struct TestCase*c;DirectionalEffectDescriptor113D60*d;const struct Event*last;
 for(n=0;n<sizeof(cases)/sizeof(cases[0]);n++){
  c=&cases[n];active=c;addressIndex=n&1;which=addressIndex;activeActor=&actors[which].actor;
  for(i=0;i<2;i++){fill(&actors[i],sizeof(actors[i]),c->seed);expectedActors[i]=actors[i];}
  for(i=0;i<sizeof(output.bytes);i++)output.bytes[i]=(u8)((i+32)*29+c->seed*11+90);
  for(i=0;i<sizeof(D_800A1190);i++)((u8*)D_800A1190)[i]=0;
  d=&D_800A1190[c->index&255u];d->probability=fromBits(c->threshold);d->origin=(s8)c->origin;d->target=(s8)c->target;d->basis=(s8)c->basis;d->size0=(s16)c->size0;d->size1=(s16)c->size1;d->kind=(u8)c->kind;
  D_800C35EA=(u8)c->gate;D_800C35E8=(u8)c->mode;D_800A12F8=fromBits(0x3e19999au);D_800A12FC=fromBits(0x3e4ccccdu);D_800A1300=fromBits(0x3dcccccdu);
  error=callCount=floatCount=basisCalled=0;liveTarget=liveOrigin=liveBasis=0;
  func_150E68B0(c->actor?activeActor:0,(s32)0x89abcdefu,&tag,(u8)c->index);
  liveTarget=liveOrigin=liveBasis=0;
  if(error||callCount!=c->count)return 11;
  if(D_800C35EA!=c->finals[0]||D_800C35E8!=c->finals[1]||toBits(d->probability)!=c->finals[2]||(u8)d->origin!=c->finals[3]||(u8)d->target!=c->finals[4]||(u8)d->basis!=c->finals[5]||(u16)d->size0!=c->finals[6]||(u16)d->size1!=c->finals[7]||d->kind!=c->finals[8]||toBits(D_800A12F8)!=c->finals[9]||toBits(D_800A12FC)!=c->finals[10]||toBits(D_800A1300)!=c->finals[11])return 11;
  for(i=0;i<2;i++)for(j=0;j<sizeof(actors[i]);j++)if(((u8*)&actors[i])[j]!=((u8*)&expectedActors[i])[j])return 12;
  last=c->count?&c->events[c->count-1]:0;
  for(i=0;i<sizeof(output.bytes);i++)if(!(last&&last->kind==3&&i>=40&&i<108)&&output.bytes[i]!=(u8)((i+32)*29+c->seed*11+90))return 13;
  if(last&&last->kind==3){u32 s[18];packetSamples(s,&output.view.payload);for(i=0;i<18;i++)if((i==6||i==7)&&!basisCalled)continue;else if((last->floatMask&(1u<<i))?!sameBits(s[i],last->samples[i]):s[i]!=last->samples[i])return 11;}
 }
 return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
    return prefix(),root(),support,len(rows),excluded_index,excluded_cast

def compact_closed(paths):
    command=shutil.which('compact.exe')
    if not command or not os.environ.get('WSL_INTEROP'):return False
    for p in paths:
        before=sha(p);st=p.stat();win=subprocess.check_output(['wslpath','-w',str(p)],text=True).strip()
        q=subprocess.run([command,'/C','/A','/I','/Q',win],capture_output=True,text=True,errors='replace');assert q.returncode==0,(p,q.stdout,q.stderr)
        assert sha(p)==before and p.stat().st_size==st.st_size
        if p.stat().st_mtime_ns!=st.st_mtime_ns:os.utime(p,ns=(st.st_atime_ns,st.st_mtime_ns))
        assert p.stat().st_mtime_ns==st.st_mtime_ns
    return True

def build_run(head,body,support,label,opt):
    p=O/(label+'.c');exe=p.with_suffix('.bin');assert not p.exists()and not exe.exists();p.write_text(head+'\n'+body+'\n'+support)
    flags=native_command(opt)+['-fstrict-aliasing','-flto','-fno-builtin','-fmax-errors=3','-fno-diagnostics-show-caret','-o',str(exe),str(p)]
    q=subprocess.run(flags,cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3500:]
    q=subprocess.run([str(exe)],capture_output=True,text=True,timeout=60);assert not(q.stdout or q.stderr),q.stdout+q.stderr
    result=dict(profile=opt,exit=q.returncode,source_SHA256=sha(p),executable_SHA256=sha(exe));result['closed_outputs_losslessly_compressed']=compact_closed((p,exe));return result

def main():
    dest=O/'native-v23.json';assert not dest.exists()and json.loads((O/'guest-v21.json').read_bytes())['passed'];head,body,support,count,excluded_index,excluded_cast=prepare();profiles=[]
    for opt in('-O0','-O2','-O3'):
        r=build_run(head,body,support,'native-v23-'+opt[1:],opt);assert r['exit']==0,r;profiles.append(r);print(json.dumps(dict(stage='positive',cases=count,**r)),flush=True)
    stale_origin=body.replace('    void *record;','    void *record;\n    s8 savedOrigin;').replace('    if (descriptor->target != -1) {','    savedOrigin = descriptor->origin;\n    if (descriptor->target != -1) {').replace('    if (descriptor->origin != -1) {','    if (savedOrigin != -1) {').replace('D_80088A20[descriptor->origin]','D_80088A20[savedOrigin]')
    stale_basis=body.replace('    void *record;','    void *record;\n    s8 savedBasis;').replace('    if (descriptor->origin != -1) {','    savedBasis = descriptor->basis;\n    if (descriptor->origin != -1) {').replace('    if (descriptor->basis != -1) {','    if (savedBasis != -1) {').replace('D_80088A34[descriptor->basis]','D_80088A34[savedBasis]')
    position='    payload.position = origin.position;';assert body.count(position)==1
    late=body.replace('    void *record;','    void *record;\n    s16 savedCount;').replace(position,'').replace('    record = func_151491F4((s16)(func_150ADA68() * 70.0f + 30.0f),','    savedCount = (s16)(func_150ADA68() * 70.0f + 30.0f);\n'+position+'\n    record = func_151491F4(savedCount,')
    controls={
      'wrong_global_gate':body.replace('D_800C35EA == 1','D_800C35EA != 1'),
      'inclusive_probability':body.replace('< (descriptor =','<= (descriptor ='),
      'stale_origin_selector':stale_origin,'stale_basis_selector':stale_basis,
      'wrong_target_callback':body.replace('D_80088A2C[descriptor->target]','D_80088A2C[0]'),
      'wrong_origin_callback':body.replace('D_80088A20[descriptor->origin]','D_80088A20[0]'),
      'wrong_basis_callback':body.replace('D_80088A34[descriptor->basis]','D_80088A34[0]'),
      'wrong_direction_sign':body.replace('target.coordinates[0] - origin.coordinates[0]','target.coordinates[0] + origin.coordinates[0]'),
      'wrong_zero_gate':body.replace('== 0 && direction.coordinates[2]','== 0 || direction.coordinates[2]'),
      'wrong_default_basis':body.replace('payload.basis[5] = 0.0f','payload.basis[5] = 1.0f'),
      'wrong_parameter_constant':body.replace('* D_800A12F8','* D_800A12FC'),
      'wrong_radius':body.replace('* 100.0f','* 99.0f'),
      'late_position_snapshot':late,
      'wrong_size_header':body.replace('payload.size0 = descriptor->size0','payload.size0 = descriptor->size1'),
      'wrong_count_scale':body.replace('* 70.0f','* 69.0f'),
      'wrong_factory_context':body.replace('sizeof(payload), 255, 1);','sizeof(payload), 255, 0);'),
      'wrong_copy_destination':body.replace('(u8 *)record + 0x28','(u8 *)record + 0x2C'),
    }
    negatives=[]
    for label,wrong in controls.items():
        assert wrong!=body,label;r=build_run(head,wrong,support,'negative-v23-'+label,'-O2');assert r['exit']==11,(label,r);negatives.append(dict(control=label,**r));print(json.dumps(dict(stage='negative',control=label,exit=r['exit'])),flush=True)
    result=dict(passed=True,cases_per_profile=count,guest_only_invalid_array_indices=excluded_index,guest_only_invalid_float_to_s16=excluded_cast,profiles=profiles,effective_ordinary_exit11_controls=negatives,all_UBSan_flags_enabled=True,strict_aliasing_and_LTO=True,all_typed_callbacks_and_factory_and_memcpy_signatures=True,all_argument_and_live_point_and_defined_payload_observations=True,all_reserved_padding_and_uninitialized_basis_bytes_unspecified_in_native=True,actual_68_byte_memcpy_and_output_canaries_checked=True,actor_addresses_alternate_and_all_canaries_fixed=True,expired_stack_pointers_cleared_before_final_checks=True,source_SHA256=sha(SELECTED),source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('profiles','effective_ordinary_exit11_controls')}),flush=True)

if __name__=='__main__':main()
