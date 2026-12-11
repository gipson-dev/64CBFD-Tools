"""Run final C through the actual generic-table C parent in SDK32 native code."""
from tools.tests.game_scaled_point_endpoints_151b9408_match_model import *
from tools.tests.game_scaled_point_endpoints_151b9408_match_sdk import prefix
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command

def byte_values(blob):return ','.join(str(v)for v in blob)
def word_values(values):return ','.join('0x%08XUL'%U(v)for v in values)

def vectors():
    rows=[]
    for c in corpus():
        m=reference(c);initial=wire(fixture(c));assert m.observations[0][0]==initial and m.observations[1][0]==m.after_effects[0]
        blobs=(initial,m.after_effects[0],m.after_effects[1],wire(m.memory))
        rows.append('{{'+word_values(matrix_seed(c))+'},{'+word_values(point_values(c))+'},{'+word_values(m.observations[1][1])+'},0x%08XUL,'%m.calls[0][1][3]+','.join('{'+byte_values(blob)+'}'for blob in blobs)+'}')
    return 'static const struct Case cases[]={\n'+',\n'.join(rows)+'\n};\n',len(rows)

RUNTIME=r'''
struct StateStorage {AnisotropicMatrixState151B9310 value;u8 tail[0x1C];};
struct RenderStorage {struct226 value;u8 tail[16];};
struct SegmentStorage {ScaledSegmentEndpoints151B9408 value;u8 tail[20];};
struct RootStorage {ScaledPointOwner151B9408 value;u8 tail[28];};
static struct RootStorage rootStorage;
static struct StateStorage states[2];static struct RenderStorage renders[2];static struct SegmentStorage segments[2];
f32 D_800AA568;s32 D_800BE9E4;static u32 marker,calls,error;
enum{WIRE=1196};
struct Case {u32 matrix[16],point[3],pointMatrix[16],rotation;u8 initial[WIRE],first[WIRE],second[WIRE],final[WIRE];};
#include "native-v27-vectors.inc"
static const struct Case*active;
static f32 real(u32 b){union{u32 b;f32 f;}v;v.b=b;return v.f;}
static u32 word(f32 f){union{u32 b;f32 f;}v;v.f=f;return v.b;}
static u32 getBE(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void putBE(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static void flip(u8*p,u32 n){u32 i;u8 b;for(i=0;i<n/2;i++){b=p[i];p[i]=p[n-1-i];p[n-1-i]=b;}}
static void copy(u8*d,const u8*s,u32 n){u32 i;for(i=0;i<n;i++)d[i]=s[i];}
static u32 equal(const u8*a,const u8*b,u32 n){u32 i;for(i=0;i<n;i++)if(a[i]!=b[i])return 0;return 1;}
static u8*region(u32 i){switch(i){case 0:return(u8*)&rootStorage;case 1:return(u8*)&states[0];case 2:return(u8*)&states[1];case 3:return(u8*)&renders[0];case 4:return(u8*)&renders[1];case 5:return(u8*)&segments[0];case 6:return(u8*)&segments[1];case 7:return(u8*)&D_800AA568;case 8:return(u8*)&D_800BE9E4;default:return(u8*)&marker;}}
static const u32 sizes[]={64,400,400,64,64,96,96,4,4,4};
static void codec(u8*p,u32 regionIndex){
 static const u32 fields[]={0x18,0x1C,0x38,0x3C,0x40,0x170};u32 i;
 if(regionIndex==0)flip(p+0x20,4);
 else if(regionIndex==1||regionIndex==2){for(i=0;i<6;i++)flip(p+fields[i],4);}
 else if(regionIndex==3||regionIndex==4){for(i=0;i<3;i++)flip(p + 0xE + i*2,2);}
 else if(regionIndex==5||regionIndex==6){for(i=0;i<6;i++)flip(p+0x34+i*4,4);}
 else flip(p,4);
}
static void*address(u32 token){switch(token){case 0:return 0;case 0x30000:return&rootStorage.value;case 0x80000:return&states[0].value;case 0x80200:return&states[1].value;case 0x50000:return&renders[0].value;case 0x50100:return&renders[1].value;case 0x60000:return&segments[0].value;case 0x60100:return&segments[1].value;default:error=30;return 0;}}
static u32 token(const void*p){
 if(p==0)return 0;if(p==&rootStorage.value)return 0x30000;
 if(p==&states[0].value)return 0x80000;if(p==&states[1].value)return 0x80200;
 if(p==&renders[0].value)return 0x50000;if(p==&renders[1].value)return 0x50100;
 if(p==&segments[0].value)return 0x60000;if(p==&segments[1].value)return 0x60100;
 error=31;return 0xDEADBEEFUL;
}
static void load(const u8*w){u32 i,at=0;for(i=0;i<10;i++){u8*p=region(i);copy(p,w+at,sizes[i]);codec(p,i);at+=sizes[i];}
 rootStorage.value.renderRecord=(struct226*)address(getBE(w+0x14));
 rootStorage.value.links.state=(AnisotropicMatrixState151B9310*)address(getBE(w+0x18));
 rootStorage.value.links.segment=(ScaledSegmentEndpoints151B9408*)address(getBE(w+0x1C));
}
static void snapshot(u8*w){u32 i,at=0;for(i=0;i<10;i++){copy(w+at,region(i),sizes[i]);codec(w+at,i);at+=sizes[i];}
 putBE(w+0x14,token(rootStorage.value.renderRecord));putBE(w+0x18,token(rootStorage.value.links.state));putBE(w+0x1C,token(rootStorage.value.links.segment));
}
static void check(const u8*expected){u8 observed[WIRE];snapshot(observed);if(!equal(observed,expected,WIRE))error=32;}
void func_150A8050(f32 matrix[4][4],f32 x,f32 y,f32 z){u32 i;
 if(calls!=0||word(x)!=0||word(y)!=0||word(z)!=active->rotation)error=40;
 check(active->initial);for(i=0;i<16;i++)((f32*)matrix)[i]=real(active->matrix[i]);load(active->first);calls++;
}
void func_150A7960(f32 matrix[4][4],f32 x,f32 y,f32 z,f32*a,f32*b,f32*d){u32 i;
 if(calls!=1||word(x)!=0||word(y)!=0xC3160000UL||word(z)!=0||b!=a+1||d!=a+2)error=41;
 check(active->first);if(calls==1)for(i=0;i<16;i++)if(word(((f32*)matrix)[i])!=active->pointMatrix[i])error=42;
 load(active->second);*a=real(active->point[0]);*b=real(active->point[1]);*d=real(active->point[2]);calls++;
}
s32 func_151B9408(struct225 *);
EXTRA_CALLBACK
s32 (*D_8008B0F0[24])(void)={[7]=(s32(*)(void))(void(*)(void))REGISTERED_CALLBACK};
void func_1516972C(void*p){if(p!=(void*)&rootStorage.value)error=43;marker++;((u8*)p)[0]=0xFE;}
ACTUAL_PARENT
static s32 run(void){u32 i;typedef char pin_root[(sizeof(rootStorage)==64)?1:-1];typedef char pin_state[(sizeof(states[0])==400)?1:-1];typedef char pin_render[(sizeof(renders[0])==64)?1:-1];typedef char pin_segment[(sizeof(segments[0])==96)?1:-1];
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){active=&cases[i];calls=error=0;load(active->initial);func_151603FC((struct225*)&rootStorage.value);check(active->final);if(error)return(s32)error;if(calls!=2)return 44;}
 return 0;
}
void __attribute__((force_align_arg_pointer)) _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''

def main():
    dest=O/'native-v27.json';assert not dest.exists()
    for n in('owner-sdk-v18','guest-v24','linked-interface-v16'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    source=(O/'candidate-v17.c').read_text();root=definition(source,FN);head=prefix(source);caller=definition((B/'conker/src/game_18D770.c').read_text(),'func_151603FC')
    vector_text,count=vectors();include=O/'native-v27-vectors.inc';assert include.read_text()==vector_text
    base=RUNTIME.replace('ACTUAL_PARENT',caller);runtime_files={}
    def flags(opt):return native_command(opt)+['-Wno-unused-variable','-Wno-unused-local-typedefs','-fno-builtin','-fstrict-aliasing','-fsanitize=float-cast-overflow']+(['-flto']if opt!='-O0'else[])
    def runtime(label,opt,registered='func_151B9408',extra=''):
        p=O/('native-v27-runtime-'+label+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(head+'\n'+base.replace('REGISTERED_CALLBACK',registered).replace('EXTRA_CALLBACK',extra))
        q=subprocess.run(flags(opt)+['-Werror=lto-type-mismatch','-c','-o',str(obj),str(p)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
        assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-4500:];return obj
    def run(label,body,opt,rt):
        p=O/('native-v27-'+label+'.c');exe=p.with_suffix('.bin');assert not p.exists();p.write_text(head+'\n'+body+'\n')
        q=subprocess.run(flags(opt)+['-Werror=lto-type-mismatch','-o',str(exe),str(p),str(rt)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
        assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-4500:]
        q=subprocess.run([str(exe)],capture_output=True);assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-2000:]
        return q.returncode
    profiles=[]
    for opt in('-O0','-O2','-O3'):
        rt=runtime(opt[1:],opt);runtime_files[opt]=rt;exit_code=run(opt[1:],root,opt,rt);assert exit_code==0,(opt,exit_code)
        profiles.append(dict(profile=opt,cases=count,exit=exit_code));print(json.dumps(profiles[-1]),flush=True)
    changes={
      'wrong_point_y':('-150.0f','-149.0f'),
      'wrong_matrix_axis':('workspace.values[1][0] *= state->verticalScale','workspace.values[1][0] *= state->horizontalScale'),
      'wrong_endpoint_distance':('dx * 500.0f','dx * 499.0f'),
      'wrong_direction_sign':('dx = -(point[0] - state->xPosition)','dx = (point[0] - state->xPosition)'),
      'rounded_short_coordinate':('owner->renderRecord->unkE = (s32)point[0]','owner->renderRecord->unkE = (s32)(point[0] + 0.5f)'),
      'missing_null_gate':('if (segment != NULL)','if (1)'),
      'wrong_return_retires_parent':('    return 1;','    return 0;'),
      'live_state_after_rotation':('    workspace.values[3][0] = state->xPosition;','    state = owner->links.state;\n    workspace.values[3][0] = state->xPosition;'),
    }
    killed=[]
    for name,(before,after)in changes.items():
        assert root.count(before)==1,(name,root.count(before));code=run('bad_'+name,root.replace(before,after,1),'-O2',runtime_files['-O2']);assert code!=0,(name,'wrong source accepted')
        killed.append(dict(name=name,exit=code));print(json.dumps(killed[-1]),flush=True)
    dispatch=[]
    for name,registered,extra in(
      ('wrong_registered_callback','empty_callback','static s32 empty_callback(struct225*p){(void)p;return 1;}'),
      ('double_dispatch','double_callback','static s32 double_callback(struct225*p){func_151B9408(p);return func_151B9408(p);}')
    ):
        rt=runtime(name,'-O2',registered,extra);code=run('bad_'+name,root,'-O2',rt);assert code!=0,(name,'wrong dispatcher accepted');dispatch.append(dict(name=name,exit=code));print(json.dumps(dispatch[-1]),flush=True)
    report=dict(passed=True,cases_per_profile=count,profiles=profiles,actual_complete_C_parent_and_generic_table_cast_executed=True,two_translation_units=True,strict_aliasing_and_LTO_at_O2_O3=True,LTO_type_mismatch_warnings_fatal=True,UBSan_and_float_cast_overflow_traps_enabled=True,native_entry_stack_alignment_explicit=True,public_wire_bytes=WIRE_BYTES,all_record_state_render_endpoint_and_global_bytes_checked=True,all_provider_argument_matrix_and_memory_observations_checked=True,vectors_generated_from_original_MIPS_not_a_C_port=True,effective_wrong_bodies=killed,effective_dispatch_controls=dispatch,source_SHA256=sha(O/'candidate-v17.c'),vector_SHA256=sha(include),source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
