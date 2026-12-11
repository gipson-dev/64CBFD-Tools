"""SDK32 C body at O0/O2/O3, independent wire vectors and effective wrong bodies."""
from tools.tests.game_radial_burst_emitter_151b9cb0_match_guest import *
from tools.tests.game_radial_burst_emitter_151b9cb0_match_interfaces import prefix,root
from tools.tests.test_game_projected_packet_draw import native_command
def fmt(vs):return ','.join('0x%XUL'%U(v)for v in vs)
def wire(m):
    return(m[RECORD],m[RECORD+1],m[RECORD+12],m[RECORD+20],m[RECORD+21],int(read(m,RECORD+16)!=0),*(U(H(read(m,RECORD+22+2*i,2)))for i in range(11)),*(read(m,POSITION+4*i)for i in range(3)),read(m,CLOCK),int(read(m,MARK)!=0))
def support():
    rows=[];excluded=0
    for original in corpus():
        c=replace(original,mutation=original.mutation&~16)
        if c.position and any(not math.isfinite(floating(v))or not -2147483648.<=floating(v)<2147483648. for v in c.xyz):excluded+=1;continue
        initial=fixture(c);final,calls,obs=reference(c,initial);events=[]
        # Convert observations through their numeric fields, never by copying
        # big-endian halfwords into a host-endian native structure.
        for(t,a),o in zip(calls,obs):
            m=dict(initial);record,position,ticks,mark=o
            for i,v in enumerate(record):m[RECORD+i]=v
            for i,v in enumerate(position):m[POSITION+i]=v
            put(m,CLOCK,ticks);put(m,MARK,mark)
            events.append('{'+fmt((t,len(a)))+',{'+fmt(a+(0,)*(17-len(a)))+'},{'+fmt(wire(m))+'}}')
        assert len(events)<=10;events+=['{0,0,{0},{0}}']*(10-len(events))
        rows.append('{'+fmt((c.seed,c.mutation,c.count,len(calls)))+',{'+fmt(wire(initial))+'},{'+fmt(wire(final))+'},{'+','.join(events)+'}}')
    fields='\n'.join(' r->%s=(s16)w[%d];'%(n,6+i)for i,n in enumerate(FIELDS))
    snapshots='\n'.join(' w[%d]=(u32)(s32)record.%s;'%(6+i,n)for i,n in enumerate(FIELDS))
    text=r'''
struct Event {u32 target,count,args[17],wire[22];};
struct Case {u32 seed,mutation,count,eventCount,initial[22],final[22];struct Event events[10];};
static const struct Case cases[]={
'''+',\n'.join(rows)+r'''
};
static RadialBurstEmitter1E6B40 record,expected;
static f32 position[3];static u32 marker,calls,error;
static const struct Case*active;
s32 D_800BE9E4;
static f32 fromBits(u32 u){union{u32 u;f32 f;}v;v.u=u;return v.f;}
static u32 toBits(f32 f){union{u32 u;f32 f;}v;v.f=f;return v.u;}
static void setFields(RadialBurstEmitter1E6B40*r,const u32*w){
 r->kind=(u8)w[0];r->owner=(u8)w[1];r->view=(u8)w[2];r->textureIndex=(u8)w[3];r->orientation=(u8)w[4];r->positionAddress=w[5]?(u32)position:0;
'''+fields+r'''
}
static void snapshot(u32*w){u32 i;w[0]=record.kind;w[1]=record.owner;w[2]=record.view;w[3]=record.textureIndex;w[4]=record.orientation;w[5]=(record.positionAddress!=0);
'''+snapshots+r'''
 for(i=0;i<3;i++)w[17+i]=toBits(position[i]);w[20]=(u32)D_800BE9E4;w[21]=marker;
}
static void finish(u32 target,u32 n){u32 mask=active->mutation;
 if(target==0x1516972cUL){marker=1;if(mask&32UL)record.kind=0xFE;return;}
 if((mask&1UL)&&n==0)record.burstCount=(s32)active->count>1?0:3;
 if(mask&2UL){record.textureIndex+=17;record.orientation+=19;record.owner+=23;record.view+=29;
  record.verticalBase=n&1?-32768:32767;record.verticalRange=n&1?32767:-32768;record.speedBase=-1;record.speedRange=17;record.packedHigh=-32768;record.size=32767;}
 if(mask&4UL){position[0]=-999.f;position[1]=999.f;position[2]=42.f;record.positionAddress=n&1?0:(u32)position;record.x=111;record.y=-222;record.z=333;}
 if(mask&8UL){D_800BE9E4=(s32)(0x80000000UL+n);record.remaining=n&1?32767:-32768;}
}
static void check(u32 target,u32 count,const u32*a){u32 i,w[22];const struct Event*e;
 if(calls>=active->eventCount){error=1;return;}e=&active->events[calls];if(target!=e->target||count!=e->count)error=2;
 for(i=0;i<count;i++)if(a[i]!=e->args[i])error=3;snapshot(w);for(i=0;i<22;i++)if(w[i]!=e->wire[i])error=4;finish(target,calls);calls++;
}
s32 func_151B9690(s32 a,s32 b,s16 x,s16 y,s16 z,s32 unused,f32 heading,s32 hr,s32 vb,s32 vr,s32 sb,s16 sr,s16 distance,s16 high,s16 size,u8 view,s32 owner){
 u32 args[17]={(u32)a,(u32)b,(u32)x,(u32)y,(u32)z,(u32)unused,toBits(heading),(u32)hr,(u32)vb,(u32)vr,(u32)sb,(u32)sr,(u32)distance,(u32)high,(u32)size,view,(u32)owner};check(0x151b9690UL,17,args);return(s32)0xDEADBEEFUL;
}
void func_1516972C(struct102*p){u32 a[1]={0x30000};if(p!=(struct102*)&record)error=5;check(0x1516972cUL,1,a);}
static int run(void){u32 n,i,w[22];u8*p=(u8*)&record,*q=(u8*)&expected;
 for(n=0;n<sizeof(cases)/sizeof(cases[0]);n++){
  active=&cases[n];calls=error=marker=0;
  for(i=0;i<sizeof(record);i++)p[i]=(u8)(i*29+active->seed*11+90);
  setFields(&record,active->initial);for(i=0;i<3;i++)position[i]=fromBits(active->initial[17+i]);D_800BE9E4=(s32)active->initial[20];
  for(i=0;i<sizeof(record);i++)q[i]=p[i];setFields(&expected,active->final);
  func_151B9CB0((struct102*)&record);if(error)return(int)(10+error);if(calls!=active->eventCount)return 20;
  snapshot(w);for(i=0;i<22;i++)if(w[i]!=active->final[i])return 21;
  for(i=0;i<sizeof(record);i++)if(p[i]!=q[i])return 22;
 }
 return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){int result=run();__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
'''
    return text,len(rows),excluded
def main():
    dest=O/'native-v20.json';assert not dest.exists()and json.loads((O/'guest-v16.json').read_bytes())['passed'];extra,count,excluded=support();results=[]
    def run(label,body,opt):
        p=O/('native-v20-'+label+'.c');exe=p.with_suffix('.bin');assert not p.exists();p.write_text(prefix()+body+extra)
        flags=native_command(opt)+['-fno-builtin','-fstrict-aliasing']+(['-flto']if opt!='-O0'else[])
        q=subprocess.run(flags+['-o',str(exe),str(p)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-4000:]
        q=subprocess.run([str(exe)],capture_output=True);assert not(q.stdout or q.stderr);return q.returncode
    for opt in('-O0','-O2','-O3'):
        code=run(opt[1:],root(),opt);assert code==0,(opt,code);results.append(dict(profile=opt,cases=count,exit=code))
    base=root();changes={
      'four_burst_count':('i < 4','i < 3'),
      'negative_odd_rounding':('record->verticalBase * 3 / 2','(record->verticalBase * 3 >> 1)'),
      'narrow_scaled_range':('record->verticalRange * 2','(s16)(record->verticalRange * 2)'),
      'cached_count':('    for (i = 0; i < parameters->burstCount; i++) {','    s32 cachedCount = parameters->burstCount;\n    for (i = 0; i < cachedCount; i++) {'),
      'live_coordinates':('record->textureIndex, record->orientation, x, y, z','record->textureIndex, record->orientation, record->x, record->y, record->z'),
      'narrow_timer_predicate':('if (remaining < 0)','if ((s16)remaining < 0)'),
      'signed_owner':('record->owner);','(s8)record->owner);'),
      'stale_timer':('    f32 *position = (f32 *)record->positionAddress;','    f32 *position = (f32 *)record->positionAddress;\n    s32 initialRemaining = record->remaining;')}
    killed=[]
    for name,(a,b)in changes.items():
        assert a in base,name;body=base.replace(a,b,1)
        if name=='stale_timer':body=body.replace('    remaining = record->remaining;','    remaining = initialRemaining;')
        code=run('bad_'+name,body,'-O2');assert code!=0,(name,'wrong body accepted');killed.append(dict(name=name,exit=code))
    row=dict(passed=True,cases_per_profile=count,profiles=results,UBSan_trap_enabled=True,strict_aliasing_and_LTO_at_O2_O3=True,all44_record_bytes_and_position_and_clock_and_marker_and_call_observations_checked=True,full_width_scaled_arguments_negative_odd_rounding_and_modular_timer_checked=True,coordinates_captured_and_count_and_parameter_reads_live_across_calls=True,opaque_return_ignored=True,invalid_float_conversions_excluded_to_guest=excluded,incoming_and_outgoing_argument_home_overwrites_guest_only=True,effective_wrong_bodies=killed,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
