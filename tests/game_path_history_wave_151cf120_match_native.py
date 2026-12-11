"""Run SDK32 C through the real typed dispatcher against original-MIPS vectors."""
from tools.tests.game_path_history_wave_151cf120_match_model import *
from tools.tests.game_path_history_wave_151cf120_match_sdk import prefix
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
def vectors():
    blobs={};rows=[]
    def name(blob):
        if blob not in blobs:blobs[blob]='wire_%d'%len(blobs)
        return blobs[blob]
    for c in corpus():
        m=reference(c);initial=name(wire(fixture(c)));final=name(wire(m.memory));calls=[]
        for i,((target,args),before,after)in enumerate(zip(m.calls,m.observations,m.after_effects)):
            assert target==SINE and len(args)==1
            calls.append('{0x%08XUL,0x%08XUL,%s,%s}'%(args[0],sine_value(c,i+1),name(before),name(after)))
        rows.append('{%s,%s,%d,{%s}}'%(initial,final,len(calls),','.join(calls)or'{0}'))
    output='\n'.join('static const u8 %s[WIRE]={%s};'%(label,','.join(map(str,blob)))for blob,label in blobs.items())
    output+='\nstatic const struct Case cases[]={\n'+',\n'.join(rows)+'\n};\n'
    return output,len(rows),len(blobs)
RUNTIME=r'''
struct RootStorage {u8 retained00[0x1C];s16 lifetime;u16 flags;u8 retained20[0x74];PathHistoryRecord151CF120*records;PathHistoryState151CF120*state;u8 tail[4];};
struct StateStorage {PathHistoryState151CF120 value;u8 tail[24];};
static struct RootStorage rootStorage;
static struct StateStorage states[2];static PathHistoryRecord151CF120 records[2][25];
f32 D_800AB014,D_800AB018,D_800AB01C,D_800BE9A4;s32 D_800BE9E4;static u32 marker,calls,error,retired;
enum{WIRE=2308};
struct Invocation {u32 argument,result;const u8*before,*after;};
struct Case {const u8*initial,*final;u32 count;struct Invocation call[25];};
#include "native-v32-vectors.inc"
static const struct Case*active;
static f32 real(u32 b){union{u32 b;f32 f;}v;v.b=b;return v.f;}
static u32 word(f32 f){union{u32 b;f32 f;}v;v.f=f;return v.b;}
static u32 getBE(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void putBE(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static void flip(u8*p,u32 n){u32 i;u8 b;for(i=0;i<n/2;i++){b=p[i];p[i]=p[n-1-i];p[n-1-i]=b;}}
static void copy(u8*d,const u8*s,u32 n){u32 i;for(i=0;i<n;i++)d[i]=s[i];}
static u32 equal(const u8*a,const u8*b,u32 n){u32 i;for(i=0;i<n;i++)if(a[i]!=b[i])return 0;return 1;}
static u8*region(u32 i){switch(i){case 0:return(u8*)&rootStorage;case 1:return(u8*)&states[0];case 2:return(u8*)&states[1];case 3:return(u8*)&records[0];case 4:return(u8*)&records[1];case 5:return(u8*)&D_800AB014;case 6:return(u8*)&D_800AB018;case 7:return(u8*)&D_800AB01C;case 8:return(u8*)&D_800BE9A4;default:return(u8*)&marker;}}
static const u32 sizes[]={160,64,64,1000,1000,4,4,4,4,4};
static void codec(u8*p,u32 part){u32 i,j;static const u32 fields[]={0,4,8,12,20};
 if(part==0){flip(p+0x1C,2);flip(p+0x1E,2);}
 else if(part==1||part==2){flip(p+0x20,4);flip(p+0x24,4);}
 else if(part==3||part==4){for(i=0;i<25;i++)for(j=0;j<5;j++)flip(p+i*40+fields[j],4);}
 else flip(p,4);
}
static void*address(u32 t){switch(t){case 0x30000:return&rootStorage;case 0x80000:return&states[0].value;case 0x80200:return&states[1].value;case 0x50000:return records[0];case 0x51000:return records[1];default:error=30;return 0;}}
static u32 token(const void*p){if(p==&rootStorage)return 0x30000;if(p==&states[0].value)return 0x80000;if(p==&states[1].value)return 0x80200;if(p==records[0])return 0x50000;if(p==records[1])return 0x51000;error=31;return 0xDEADBEEFUL;}
static void load(const u8*w){u32 i,at=0;for(i=0;i<10;i++){copy(region(i),w+at,sizes[i]);codec(region(i),i);at+=sizes[i];}
 rootStorage.records=(PathHistoryRecord151CF120*)address(getBE(w+0x94));rootStorage.state=(PathHistoryState151CF120*)address(getBE(w+0x98));
}
static void snapshot(u8*w){u32 i,at=0;for(i=0;i<10;i++){copy(w+at,region(i),sizes[i]);codec(w+at,i);at+=sizes[i];}
 putBE(w+0x94,token(rootStorage.records));putBE(w+0x98,token(rootStorage.state));
}
static void check(const u8*expected){u8 observed[WIRE];snapshot(observed);if(!equal(observed,expected,WIRE))error=32;}
f32 sinf(f32 phase){const struct Invocation*v;
 if(calls>=active->count){error=40;calls++;return 0.0f;}
 v=&active->call[calls++];if(word(phase)!=v->argument)error=41;check(v->before);load(v->after);return real(v->result);
}
s32 func_151CF120(u8*);
EXTRA_CALLBACK
s32 (*D_8008A200[15])(u8*);s32 (*D_8008A23C[18])(u8*);
s32 (*D_8008A284[8])(u8*)={[3]=REGISTERED_CALLBACK};
void func_1516972C(u8*p){if(p!=(u8*)&rootStorage)error=42;retired++;}
ACTUAL_PARENT
static s32 run(void){u32 i;
 typedef char pin_root[(sizeof(rootStorage)==160)?1:-1];typedef char pin_state[(sizeof(states[0])==64)?1:-1];typedef char pin_record[(sizeof(records[0])==1000)?1:-1];
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){active=&cases[i];calls=error=retired=0;D_800BE9E4=1;load(active->initial);func_15147740((u8*)&rootStorage);check(active->final);if(error)return(s32)error;if(retired)return 43;if(calls!=active->count)return 44;}
 return 0;
}
void __attribute__((force_align_arg_pointer)) _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
def main():
    version=26;dest=O/('native-v32-source%d.json'%version);assert not dest.exists()
    for n in('owner-sdk-v22','guest-v35','linked-interface-v5'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    path=O/('candidate-v%d.c'%version);source=path.read_text();root=definition(source,FN);head=prefix(source)
    assert hashlib.sha256(head.encode()).hexdigest()==json.loads((O/'owner-sdk-v22.json').read_bytes())['SDK_prefix_SHA256']
    caller=definition((B/'conker/src/game/generated_174BF0.c').read_text(),'func_15147740')
    vector_text,count,blob_count=vectors();include=O/'native-v32-vectors.inc'
    if include.exists():assert include.read_text()==vector_text
    else:include.write_text(vector_text)
    base=RUNTIME.replace('ACTUAL_PARENT',caller);runtime_files={};tag='native-v32-source%d-'%version
    def flags(opt):return native_command(opt)+['-Wno-unused-local-typedefs','-fno-builtin','-fstrict-aliasing','-fsanitize=float-cast-overflow']+(['-flto']if opt!='-O0'else[])
    def runtime(label,opt,registered='func_151CF120',extra=''):
        p=O/(tag+'runtime-'+label+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(head+'\n'+base.replace('REGISTERED_CALLBACK',registered).replace('EXTRA_CALLBACK',extra))
        q=subprocess.run(flags(opt)+['-Werror=lto-type-mismatch','-c','-o',str(obj),str(p)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
        assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-4500:];return obj
    def run(label,body,opt,rt):
        p=O/(tag+label+'.c');exe=p.with_suffix('.bin');assert not p.exists();p.write_text(head+'\n'+body+'\n')
        q=subprocess.run(flags(opt)+['-Werror=lto-type-mismatch','-o',str(exe),str(p),str(rt)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
        assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-4500:]
        q=subprocess.run([str(exe)],capture_output=True,timeout=45);assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-2000:];return q.returncode
    profiles=[]
    for opt in('-O0','-O2','-O3'):
        rt=runtime(opt[1:],opt);runtime_files[opt]=rt;code=run(opt[1:],root,opt,rt);assert code==0,(opt,code)
        profiles.append(dict(profile=opt,cases=count,exit=code));print(json.dumps(profiles[-1]),flush=True)
    replacements={
      'exclusive_first_wave':('            current = &records[waveIndex];','            if (waveIndex == (*(s8 *)(base + 0x2D))) break;\n            current = &records[waveIndex];'),
      'wrong_length_limit':('limit = state->lengthLimit;','limit = state->wavePhase;'),
      'wrong_fraction_sign':('(accumulated - limit) / length','(limit - accumulated) / length'),
      'wrong_wave_operation':('sinf(phase) * amplitude','sinf(phase) + amplitude'),
      'wrong_return_retires_parent':('    return 1;','    return 0;'),
      'live_state_final_update':('state->wavePhase +=','(*(PathHistoryState151CF120 **)(base + 0x98))->wavePhase +='),
      'live_records_after_provider':('current = &records[waveIndex];','current = &(*(PathHistoryRecord151CF120 **)(base + 0x94))[waveIndex];'),
      'wrong_phase_step':('phase += length * phaseScale','phase += length * (phaseScale + phaseScale)'),
    }
    killed=[]
    for name,(a,b)in replacements.items():
        assert a in root,name;code=run('bad_'+name,root.replace(a,b),'-O2',runtime_files['-O2']);assert code!=0,(name,'Wrong C accepted');killed.append(dict(name=name,exit=code));print(json.dumps(killed[-1]),flush=True)
    dispatch=[]
    for name,registered,extra in(('wrong_registration','empty_callback','static s32 empty_callback(u8*p){(void)p;return 1;}'),('double_dispatch','double_callback','static s32 double_callback(u8*p){func_151CF120(p);return func_151CF120(p);}')):
        rt=runtime(name,'-O2',registered,extra);code=run('bad_'+name,root,'-O2',rt);assert code!=0,(name,'Wrong dispatcher accepted');dispatch.append(dict(name=name,exit=code));print(json.dumps(dispatch[-1]),flush=True)
    row=dict(passed=True,source_version=version,cases_per_profile=count,profiles=profiles,actual_complete_C_parent_and_typed_table_executed=True,two_translation_units=True,strict_aliasing_and_LTO_at_O2_O3=True,LTO_type_mismatch_warnings_fatal=True,UBSan_and_float_cast_overflow_traps_enabled=True,native_entry_stack_alignment_explicit=True,public_wire_bytes=WIRE_BYTES,all_2308_public_bytes_and_each_provider_argument_and_memory_observation_checked=True,native_root_has_actual_typed_lifetime_flags_and_child_pointer_fields=True,vectors_generated_from_original_MIPS_not_a_C_port=True,unique_wire_blobs=blob_count,effective_wrong_bodies=killed,effective_dispatch_controls=dispatch,source_SHA256=sha(path),vector_SHA256=sha(include),source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
