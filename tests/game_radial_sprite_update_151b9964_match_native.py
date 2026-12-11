"""Independent SDK32 native checks, including effective wrong source bodies."""
from tools.tests.game_radial_sprite_update_151b9964_match_model import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command

SELECTED=O/'candidate-v72.c'

def fmt(values):return ','.join(str(U(v))+'UL' for v in values)
def bytes_c(values):return ','.join(str(v) for v in values)
def wire(m):
    return data(m,RECORD,80)+b''.join(struct.pack('>I',read(m,a)) for a in (CLOCK,DECAY,WIDTH,HEIGHT,MARK))

def support():
    rows=[]
    for c in corpus():
        initial=fixture(c);final,calls,observations=reference(c);events=[]
        for (target,args),obs in zip(calls,observations):
            record,ticks,decay,width,height,mark=obs
            snapshot_bytes=record+b''.join(struct.pack('>I',v) for v in (ticks,decay,width,height,mark))
            events.append('{'+fmt((target,len(args)))+',{'+fmt(args+(0,)*(14-len(args)))+'},{'+bytes_c(snapshot_bytes)+'}}')
        assert len(events)<=5
        events+=['{0,0,{0},{0}}']*(5-len(events))
        rows.append('{'+fmt((c.seed,c.mutation,c.sine,c.cosine,len(calls)))+',{'+fmt(c.random)+'},{'+bytes_c(wire(initial))+'},{'+bytes_c(wire(final))+'},{'+','.join(events)+'}}')
    text=r'''
struct Event {u32 target,count,args[14];u8 wire[100];};
struct Case {u32 seed,mutation,sine,cosine,eventCount,random[3];u8 initial[100],final[100];struct Event events[5];};
static const struct Case cases[]={
'''+',\n'.join(rows)+r'''
};
static struct {RadialSprite1E6B40 record;u8 tail[16];} storage;
static const struct Case*active;
static u32 calls,error,marker,randomCalls;
s32 D_800BE9E4;
f32 D_800AA584,D_800AA588,D_800AA58C;
typedef char pin_storage[(sizeof(storage)==80)?1:-1];
typedef char pin_record[(sizeof(RadialSprite1E6B40)==64)?1:-1];
static f32 fromBits(u32 u){union{u32 u;f32 f;}v;v.u=u;return v.f;}
static u32 toBits(f32 f){union{u32 u;f32 f;}v;v.f=f;return v.u;}
static u32 getBE(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void putBE(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static void flip(u8*p,u32 n){u32 i;u8 b;for(i=0;i<n/2;i++){b=p[i];p[i]=p[n-1-i];p[n-1-i]=b;}}
static void endianRecord(u8*p){static const u32 words[]={16,20,24};static const u32 halves[]={28,30,32,34,36,38,40,42,48,50,52,54,56};u32 i;
 for(i=0;i<3;i++)flip(p+words[i],4);for(i=0;i<13;i++)flip(p+halves[i],2);
}
static void snapshot(u8*w){u32 i;const u8*p=(const u8*)&storage;for(i=0;i<80;i++)w[i]=p[i];endianRecord(w);
 putBE(w+80,(u32)D_800BE9E4);putBE(w+84,toBits(D_800AA584));putBE(w+88,toBits(D_800AA588));putBE(w+92,toBits(D_800AA58C));putBE(w+96,marker);
}
static void effect(u32 target,u32 ordinal){RadialSprite1E6B40*r=&storage.record;u32 mask=active->mutation;marker++;
 if(target==0x15048A40UL||target==0x150489B0UL){
  if(mask&1UL){r->randomByte+=113;r->radius=-1000;r->width=314;r->height=-271;}
  if(mask&2UL){r->orientation=2;r->renderSettings=(s32)0x8123fffeUL;r->y=-1;}
 }
 if(target==0x150ADA20UL&&(mask&4UL)){r->renderSettings=0x7fff1234L;r->x=(s32)ordinal*73-200;r->y=1234;r->z=500-(s32)ordinal*91;}
 if(mask&8UL)D_800BE9E4=(s32)(0x80000001UL+ordinal);
 if(mask&16UL){D_800AA588=ordinal&1UL?0.25f:-0.5f;D_800AA58C=ordinal&1UL?-0.25f:0.5f;D_800AA584=0.5f;}
 if(mask&32UL){r->owner+=17;r->view+=23;}
}
static void check(u32 target,u32 count,const u32*a,u32 ordinal){u32 i;u8 w[100];const struct Event*e;
 if(calls>=active->eventCount){error=1;return;}e=&active->events[calls];if(e->target!=target||e->count!=count)error=2;
 for(i=0;i<count;i++)if(a[i]!=e->args[i])error=3;snapshot(w);for(i=0;i<100;i++)if(w[i]!=e->wire[i])error=4;
 effect(target,ordinal);calls++;
}
f32 func_15048A40(u8 angle){u32 a[1]={angle};check(0x15048A40UL,1,a,0);return fromBits(active->sine);}
f32 func_150489B0(u8 angle){u32 a[1]={angle};check(0x150489B0UL,1,a,0);return fromBits(active->cosine);}
s32 func_150ADA20(void){u32 n=randomCalls++;check(0x150ADA20UL,0,(const u32*)0,n);if(n>=3){error=5;return 0;}return(s32)active->random[n];}
void func_15171D4C(f32 x,f32 y,f32 z,s16 lifetime,u16 color,u8 image,f32 angle,s32 radius,s32 scale,s32 flags,s32 step,s32 alternate,u8 view,s32 owner){
 u32 a[14]={toBits(x),toBits(y),toBits(z),(u32)lifetime,color,image,toBits(angle),(u32)radius,(u32)scale,(u32)flags,(u32)step,(u32)alternate,view,(u32)owner};check(0x15171D4CUL,14,a,0);
}
u16 func_10010F88(s32 sound,u16 volume,s16 pitch,u8 priority,s32 flags,s16 x,s16 y,s16 z,s16 near,s16 far){
 u32 a[10]={(u32)sound,volume,(u32)pitch,priority,(u32)flags,(u32)x,(u32)y,(u32)z,(u32)near,(u32)far};check(0x10010F88UL,10,a,0);return 0xBEEF;
}
static int run(void){u32 n,i;u8 w[100],*p=(u8*)&storage;
 for(n=0;n<sizeof(cases)/sizeof(cases[0]);n++){
  active=&cases[n];calls=error=randomCalls=0;for(i=0;i<80;i++)p[i]=active->initial[i];endianRecord(p);
  D_800BE9E4=(s32)getBE(active->initial+80);D_800AA584=fromBits(getBE(active->initial+84));D_800AA588=fromBits(getBE(active->initial+88));D_800AA58C=fromBits(getBE(active->initial+92));marker=getBE(active->initial+96);
  func_151B9964((struct102*)&storage.record);if(error)return(int)(10+error);if(calls!=active->eventCount)return 20;
  snapshot(w);for(i=0;i<100;i++)if(w[i]!=active->final[i])return 21;
 }
 return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){int result=run();__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
'''
    return text,len(rows)

def main():
    dest=O/'native-v74.json';assert not dest.exists() and json.loads((O/'owner-sdk-v73.json').read_bytes())['passed']
    source=SELECTED.read_text();a=source.index('typedef struct {');z=source.index('/* Animate the sprite')
    prefix='#include <ultra64.h>\n#include "structs.h"\n'+source[a:z]
    root=definition(source,FN);extra,count=support();include=O/'native-v26-vectors.inc';assert include.read_text()==extra
    caller=O/'native-v74-actual-caller.c';assert not caller.exists()
    interface=(O/'actual-callback-interface-v72.h').read_text()
    contract='#include <ultra64.h>\n'+interface+'\nvoid func_151B9964(SpriteFrameState *);\nvoid (*D_8008C9C8[22])(SpriteFrameState *)={func_151B9964};\nvoid invoke_actual_sprite_callback(SpriteFrameState *p){D_8008C9C8[0](p); }\n'
    caller.write_text(contract)
    prefix+='\nvoid invoke_actual_sprite_callback(SpriteFrameState *);\n'
    def run(label,body,opt,caller_path=caller):
        p=O/('native-v74-'+label+'.c');exe=p.with_suffix('.bin');assert not p.exists()
        p.write_text(prefix+body+'\n#define func_151B9964(p) invoke_actual_sprite_callback((SpriteFrameState *)(p))\n#include "'+include.name+'"\n')
        flags=native_command(opt)+['-fno-builtin','-fstrict-aliasing']+(['-flto']if opt!='-O0'else[])
        q=subprocess.run(flags+['-Werror=lto-type-mismatch','-o',str(exe),str(p),str(caller_path)],cwd=R,capture_output=True,text=True)
        p.with_suffix('.log').write_text(q.stdout+q.stderr)
        assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-4000:]
        q=subprocess.run([str(exe)],capture_output=True);assert not(q.stdout or q.stderr)
        return q.returncode
    profiles=[]
    for opt in ('-O0','-O2','-O3'):
        code=run(opt[1:],root,opt);assert code==0,(opt,code)
        profiles.append(dict(profile=opt,cases=count,exit=code));print(json.dumps(profiles[-1]),flush=True)
    changes={
        'wrong_phase_step':('((u32)D_800BE9E4 << 1)','((u32)D_800BE9E4 << 0)'),
        'live_second_angle':('func_150489B0((u8)value)','func_150489B0(record->randomByte)'),
        'live_second_radius':('record->height = (s32)((func_150489B0((u8)value) + 3.0f) * radius','record->height = (s32)((func_150489B0((u8)value) + 3.0f) * record->radius'),
        'live_ground_after_RNG':('func_15171D4C(record->x, (&groundY)[0], record->z','func_15171D4C(record->x, (s16)record->renderSettings, record->z'),
        'missing_third_RNG':('                func_150ADA20();','                (void)0;'),
        'particle_threshold_64_inclusive':('& 0xFF) < 64','& 0xFF) <= 64'),
        'sound_threshold_15_inclusive':('& 0xFF) < 15','& 0xFF) <= 15'),
        'fade_threshold_64_inclusive':('if (settings < 64)','if (settings <= 64)'),
    }
    killed=[]
    for name,(old,new)in changes.items():
        assert old in root,name
        code=run('bad_'+name,root.replace(old,new,1),'-O2')
        assert code!=0,(name,'wrong body accepted')
        killed.append(dict(name=name,exit=code));print(json.dumps(killed[-1]),flush=True)
    dispatch_controls=[]
    for name,source in (
      ('wrong_registered_callback',contract.replace('void (*D_8008C9C8[22])','static void empty_callback(SpriteFrameState *p){(void)p;}\nvoid (*D_8008C9C8[22])').replace('={func_151B9964}','={empty_callback}')),
      ('double_dispatch',contract.replace('D_8008C9C8[0](p);','D_8008C9C8[0](p);D_8008C9C8[0](p);'))):
        wrong=O/('native-v74-'+name+'-caller.c');assert not wrong.exists();wrong.write_text(source)
        exit_code=run('bad_'+name,root,'-O2',wrong);assert exit_code!=0,(name,'wrong dispatch accepted')
        dispatch_controls.append(dict(name=name,exit=exit_code));print(json.dumps(dispatch_controls[-1]),flush=True)
    row=dict(passed=True,cases_per_profile=count,profiles=profiles,UBSan_trap_enabled=True,
             strict_aliasing_and_LTO_at_O2_O3=True,all80_record_bytes_and_clock_constants_marker_and_call_observations_checked=True,
             captured_byte_and_radius_and_ground_lifetimes_and_live_coordinates=True,
             effective_wrong_bodies=killed,source_SHA256=sha(SELECTED),
             actual_registry_type_and_two_translation_unit_indirect_calls=True,LTO_type_mismatch_warnings_fatal=True,effective_dispatch_controls=dispatch_controls,private_fault_object_and_image_gates_pending=True,
             source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
