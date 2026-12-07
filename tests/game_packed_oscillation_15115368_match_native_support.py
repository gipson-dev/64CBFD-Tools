"""Exact selected C under SDK32, strict aliasing, UBSan and three optimizers."""
from tools.tests.game_packed_oscillation_15115368_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import re
FIELDS={0:4,8:4,0x10:2,0x12:2,0x14:2,0x38:4,0x3c:4,0x5a:2,0x5c:2,0x5e:2,0x7c:4,0x80:4,0x84:4}
def signature(m,c,calls):
    values=[];i=0
    while i<0xa0:
        n=FIELDS.get(i,1);values.append(read(m,STATE+i,n));i+=n
    values+=[read(m,TICKS),read(m,PLAYER+0x14),read(m,PLAYER+0x1c),len(calls)]
    for _,a in calls:values.append(a[0])
    h=2166136261
    for v in values:h=U((h^v)*16777619)
    return h
def harness():
    selected=(O/'selected-source-v28.c').read_text();a=selected.index('#include "structs.h"');b=selected.index('\ntypedef struct HeightState151155C0',a);target=selected[a:b]
    sine=(B/'conker/src/libultra/gu/sinf.c').read_text();sine=sine[sine.index('f32 sinf('):].replace('f32 sinf(','static f32 realSine(',1);assert 'raw = *(s32 *)&angle;'in sine;sine=sine.replace('raw = *(s32 *)&angle;','raw = (s32)word(angle);')
    rows=[]
    for c in itertools.chain(corpus(),real_cases()):
        m,calls,_=reference(fixture(c),c);rows.append([U(x)for x in c.__dict__.values()]+[signature(m,c,calls)])
    code=r'''#include <ultra64.h>
#include "structs.h"
typedef char Pointer32[sizeof(void*)==4?1:-1];
typedef char Signed32[sizeof(s32)==4?1:-1];
typedef char Float32[sizeof(f32)==4?1:-1];
typedef char PlayerSize[sizeof(struct127)==0x32c?1:-1];
struct127 D_800CC2D0[26];
s32 D_800BE9E4;
f32 D_800A2F90, D_800A2F94;
f32 D_80098D90[5],D_80085EB0,D_80085EB4,D_80085EB8,D_80085EBC,D_8002C920;
static u8 *state;
static const u32 rows[][19]=ROWS;
static const u32 *input;
static u32 calls,arguments[2],error;
static u32 word(f32 f){union{f32 f;u32 u;}v;v.f=f;return v.u;}
static f32 real(u32 u){union{f32 f;u32 u;}v;v.u=u;return v.f;}
static u32 load(const void*p,u32 n){const u8*s=p;u32 i,v=0;for(i=0;i<n;i++)v|=(u32)s[i]<<(8*i);return v;}
static void store(void*p,u32 v,u32 n){u8*d=p;u32 i;for(i=0;i<n;i++)d[i]=(u8)(v>>(8*i));}
SINE
static void effect(u32 ordinal){
    if(input[14]&1){store(state+0x3c,ordinal==1?0xff037f02u:0x7fff0000u,4);store(state+0x80,0x87654321u,4);D_800BE9E4=ordinal==1?-3:7;}
    if(input[14]&2){store(state+0x7c,ordinal==1?(u32)-321:777u,4);store(state+0x12,ordinal==1?(u32)-201:123u,2);}
    if(input[14]&4){state[0x4f]^=0x65;store(state+0x84,0x12345678u,4);}
}
__attribute__((noinline)) f32 sinf(f32 angle){
    f32 value;u32 ordinal=calls+1;static const f32 answers[4]={0.25f,-0.5f,-0.75f,0.125f};
    if(calls>=2){error=1;return 0;}arguments[calls++]=word(angle);
    value=input[15]?realSine(angle):answers[(input[17]+ordinal-1)%4];effect(ordinal);return value;
}
TARGET
static u32 hash(u32 h,u32 v){return(h^v)*16777619u;}
static u32 checksum(void){
    u32 h=2166136261u,i=0,n,j;static const u32 offsets[]={0,8,0x10,0x12,0x14,0x38,0x3c,0x5a,0x5c,0x5e,0x7c,0x80,0x84};
    static const u32 lengths[]={4,4,2,2,2,4,4,2,2,2,4,4,4};
    while(i<0xa0){n=1;for(j=0;j<13;j++)if(i==offsets[j]){n=lengths[j];break;}h=hash(h,load(state+i,n));i+=n;}
    h=hash(h,(u32)D_800BE9E4);h=hash(h,word(D_800CC2D0[0].x_position));h=hash(h,word(D_800CC2D0[0].z_position));h=hash(h,calls);
    for(i=0;i<calls;i++)h=hash(h,arguments[i]);return h;
}
static u32 run(void){
    u32 n,i,result;u32 parameters[6]={0,4096,3,0x22,0xffffffffu,0};
    __asm__ volatile("int $0x80":"=a"(result):"0"(90),"b"(parameters):"memory");if(result>=0xfffff000u)return 250;state=(u8*)result;
    {static const u32 coefficients[5]={0x3f800000,0xbe2aaaa6,0x3c088769,0xb94fb7fd,0x362edefa};for(i=0;i<5;i++)D_80098D90[i]=real(coefficients[i]);}
    D_80085EB0=real(0x3ea2f984);D_80085EB4=real(0x40490fdc);D_80085EB8=real(0x330885a3);D_80085EBC=0;D_8002C920=real(0x7f810000);
    for(n=0;n<sizeof(rows)/sizeof(rows[0]);n++){
        input=rows[n];calls=error=0;
        for(i=0;i<0xa0;i++)state[i]=(u8)(i*29+input[17]*11+90);
        store(state,word(13.25f),4);store(state+8,word(-8.5f),4);
        store(state+0x10,input[10],2);store(state+0x12,input[9],2);store(state+0x14,input[11],2);store(state+0x38,0x15115368,4);
        store(state+0x3c,((input[0]&255)<<24)|((input[2]&255)<<16)|((input[1]&255)<<8)|(input[3]&255),4);
        state[0x4f]=(u8)input[6];store(state+0x7c,input[8],4);store(state+0x80,input[4],4);store(state+0x84,input[7],4);
        D_800BE9E4=(s32)input[5];D_800A2F90=real(0x3f20c49c);D_800A2F94=250000.0f;D_800CC2D0[0].x_position=real(input[12]);D_800CC2D0[0].z_position=real(input[13]);
        func_15115368(state);
        if(error||checksum()!=input[18])return 1+n%240;
    }
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    code=code.replace('ROWS','{'+','.join('{'+','.join(hex(v)+'u'for v in row)+'}'for row in rows)+'}').replace('SINE',sine).replace('TARGET',target)
    return code,len(rows)
def main():
    assert not(O/'native-v30.json').exists();code,count=harness();source=O/'native-harness-v30.c';assert not source.exists();source.write_text(code);runs=[]
    for opt in('-O0','-O2','-O3'):
        exe=O/('native-v30-'+opt[1:]);command=native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(source),'-o',str(exe)];q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(exe.name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:]
        q=subprocess.run([str(exe)],cwd=R,capture_output=True);assert q.returncode==0,(opt,q.returncode,q.stderr)
        runs.append(dict(optimization=opt,cases=count,exit=0,command=command));print(json.dumps(dict(optimization=opt,cases=count,exit=0)),flush=True)
    changes={'initial-gate':('if (state[0x4F] & 4)','if (state[0x4F] & 8)'),'lead-clamp':('*(s32 *)(state + 0x80) = lead;','*(s32 *)(state + 0x80) = end;'),'sine-amplitude':('-3.0f * sinf','-2.0f * sinf'),'flag-clear':('state[0x4F] &= ~0x61;','state[0x4F] &= ~0x60;'),'second-argument-snapshot':('sinf(angle * 3.0f)','sinf((f32)*(s32 *)(state + 0x80) * 3.0f)')};controls=[]
    for label,(old,new)in changes.items():
        assert old in code,label;source=O/('native-negative-v30-'+label+'.c');exe=source.with_suffix('');assert not source.exists();source.write_text(code.replace(old,new));command=native_command('-O2')+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(source),'-o',str(exe)];q=subprocess.run(command,cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr[-2500:];q=subprocess.run([str(exe)],cwd=R,capture_output=True);assert q.returncode>0,(label,q.returncode);controls.append(dict(label=label,exit=q.returncode))
    result=dict(passed=True,cases_per_optimization=count,executions=count*3,runs=runs,SDK32_strict_aliasing_UBSan_LTO=True,real_SDK_sine_C_body=True,provider_bitcast_only_type_safe_union_adaptation=True,target_body_unchanged=True,effective_semantic_negatives=controls,whole_parent_or_hardware_FCSR_claimed=False,source_installed=False,matching_credit=0)
    (O/'native-v30.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
