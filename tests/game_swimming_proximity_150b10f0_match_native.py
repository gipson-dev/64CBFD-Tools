"""Unchanged semantic C, real distance C and typed hostile services on SDK32."""
from tools.tests.game_swimming_proximity_150b10f0_match_guest import *
import re,subprocess
from tools.tests.test_game_projected_packet_draw import native_command

def definition(text,name):
    match=re.search(r'(?m)^[A-Za-z_]\w*(?:\s*\*+\s*|\s+)'+name+r'\([^;{}]*\)\s*\{',text);assert match,name
    opening=text.index('{',match.start());depth=0
    for token in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|[{}]',text[opening:]):
        if token[0]=='{':depth+=1
        elif token[0]=='}':
            depth-=1
            if not depth:return text[match.start():opening+token.end()]
    raise AssertionError(name)

FIELDS={0x14:4,0x18:4,0x1c:4,0x40:4,0x7a:2,0x164:4,0x168:4,0x174:4,0x178:4}
def mix(h,v):return U((h^v)*16777619)
def snap_hash(h,snap):
    objects,time,pool=snap
    for record in range(3):
        i=0;blob=objects[record*812:(record+1)*812]
        while i<812:n=FIELDS.get(i,1);h=mix(h,int.from_bytes(blob[i:i+n],'big'));i+=n
    h=mix(h,time)
    for v in pool:h=mix(h,v)
    return h
def signature(c,m,calls,obs):
    h=2166136261
    for(t,args),snap in zip(calls,obs):
        h=mix(h,t);h=mix(h,len(args))
        for v in args:h=mix(h,v)
        h=snap_hash(h,snap)
    return snap_hash(mix(h,len(calls)),snapshot(m,c))

def harness():
    selected=(O/'selected-source-v14.c').read_text();target=definition(selected,'func_150B10F0')
    distance=definition((B/'conker/src/game_83300.c').read_text(),'func_1505A6F8').replace('f32 func_1505A6F8(','static f32 realDistance(',1)
    cases=list(corpus());rows=[]
    for c in cases:
        m,calls,obs=reference(fixture(c),c);rows.append([U(v)for v in c.__dict__.values()]+[signature(c,m,calls,obs)])
    code=r'''#include <ultra64.h>
#include "structs.h"
typedef char ABI32[sizeof(void*)==4&&sizeof(struct127)==812?1:-1];
typedef struct{u32 first,second,height,water,yaw,angle,scale,mutation,phase,seed,real,alias,geometry,wanted;}Case;
static const Case rows[]=ROWS;
struct127 D_800CC2D0[2];static struct127 owner;
f32 D_800D1550[1];extern f32 D_800CC2E8;
__asm__(".globl D_800CC2E8\n.set D_800CC2E8,D_800CC2D0+24");
f32 D_8009F8A0,D_8009F8A4,D_8009F8A8,D_8009F8AC,D_8009F8B0,D_8009F8B4,D_8009F8B8;
static const u32 constants[7]=CONSTANTS;
static const Case*input;static u32 hashValue,calls,distanceCount,error;
static f32 real(u32 x){union{u32 u;f32 f;}v;v.u=x;return v.f;}
static u32 word(f32 x){union{u32 u;f32 f;}v;v.f=x;return v.u;}
static u32 load(const void*p,u32 n){const u8*b=p;u32 v=0,i;for(i=0;i<n;i++)v|=(u32)b[i]<<(8*i);return v;}
static u32 big(const void*p,u32 n){const u8*b=p;u32 v=0,i;for(i=0;i<n;i++)v=(v<<8)|b[i];return v;}
static void store(void*p,u32 v,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(v>>(8*i));}
static void fill(void*p,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(i*29+input->seed*11+90);}
static u32 pointer(const void*p){if(p==&owner)return 0x30000;if(p==D_800CC2D0)return 0x800cc2d0;if(p==D_800CC2D0+1)return 0x800cc5fc;error=91;return 0;}
static u32 mix(u32 h,u32 v){return(h^v)*16777619u;}
static u32 field(u32 i){return i==0x14||i==0x18||i==0x1c||i==0x40||i==0x164||i==0x168||i==0x174||i==0x178?4:i==0x7a?2:1;}
static u32 snapshot(u32 h){u32 record,i,n;u8*p;
 for(record=0;record<3;record++){p=(u8*)(record?D_800CC2D0+record-1:&owner);i=0;while(i<812){n=field(i);h=mix(h,load(p+i,n));i+=n;}}
 h=mix(h,word(D_800D1550[0]));for(i=0;i<7;i++)h=mix(h,constants[i]);return h;
}
static void observe(u32 t,u32 n,const u32*args){u32 i;hashValue=mix(hashValue,t);hashValue=mix(hashValue,n);for(i=0;i<n;i++)hashValue=mix(hashValue,args[i]);hashValue=snapshot(hashValue);calls++;}
static void effect(u32 t){
 if(input->mutation&1&&t==0x1505a6f8&&distanceCount==1){owner.y_position=-32;D_800CC2D0[0].y_position=7;D_800CC2D0[0].in_water=1;owner.pad174=word(17);owner.pad178=word(-19);}
 if(input->mutation&2&&t==0x1505a6f8&&distanceCount==2){owner.pad174=word(-27);owner.pad178=word(29);D_800CC2D0[0].x_position=31;D_800CC2D0[0].z_position=-37;}
 if(input->mutation&4&&t==0x1505a630){D_800CC2D0[0].y_position=43;D_800D1550[0]=.25f;}
 if(input->mutation&8&&t==0x1505a184){owner.unk40=-47;owner.pad174=word(53);D_800CC2D0[0].y_position=-59;}
 if(input->mutation&16&&t==0x1505e650){owner.immune=71;D_800CC2D0[0].unk164=73;}
}
f32 sqrtf(f32 value){f32 answer;__asm__("sqrtss %1,%0":"=x"(answer):"x"(value));return answer;}
DISTANCE_BODY
f32 func_1505A6F8(struct127*a,struct127*b){u32 args[2]={pointer(a),pointer(b)};observe(0x1505a6f8,2,args);distanceCount++;if(input->real)return realDistance(a,b);effect(0x1505a6f8);return real(distanceCount==1?input->first:input->second);}
u16 func_1505A630(f32 x,f32 z,s32 mode){u32 args[3]={word(x),word(z),(u32)mode};observe(0x1505a630,3,args);effect(0x1505a630);return(u16)input->angle;}
void func_1505A184(u16 angle,f32 magnitude,f32 pitch,f32*x,f32*z,f32*y){u32 args[6]={angle,word(magnitude),word(pitch),0x41000,0x41004,0x41008};observe(0x1505a184,6,args);if(!x||!z||!y||x==z||x==y||z==y)error=92;effect(0x1505a184);*x=2+(f32)(input->seed%4);*z=-3-(f32)(input->seed%3);*y=4+(f32)(input->seed%5);}
void func_1505E650(struct127*p,u16 animation,f32 rate,f32 a,f32 b,f32 c,s32 flag){u32 args[7]={pointer(p),animation,word(rate),word(a),word(b),word(c),(u32)flag};observe(0x1505e650,7,args);effect(0x1505e650);}
TARGET_BODY
static void prepare(struct127*p,u32 record){u32 i,n;u8*b=(u8*)p;for(i=0;i<812;){n=field(i);if(n>1)store(b+i,big(b+i,n),n);i+=n;}p->x_position=0;p->y_position=0;p->z_position=0;p->unk7A=0;(void)record;}
static void coordinates(f32*x,f32*z){switch(input->geometry){case 0:*x=3;*z=4;break;case 1:*x=0;*z=0;break;case 2:*x=600;*z=0;break;case 3:*x=1200;*z=0;break;case 4:*x=-300;*z=400;break;case 5:*x=real(0x7f800000);*z=0;break;default:*x=real(0x7fc00000);*z=0;break;}}
static u32 run(void){u32 row;f32 x,z;
 for(row=0;row<sizeof(rows)/sizeof(rows[0]);row++){input=rows+row;hashValue=2166136261u;calls=distanceCount=error=0;if(input->alias)return 94;
  fill(&owner,812);fill(D_800CC2D0,sizeof(D_800CC2D0));prepare(&owner,0);prepare(D_800CC2D0,1);prepare(D_800CC2D0+1,2);coordinates(&x,&z);
  owner.x_position=x;owner.z_position=z;owner.y_position=real(input->height);owner.unk7A=(u16)input->yaw;D_800CC2D0[0].in_water=(u8)input->water;D_800D1550[0]=real(input->scale);
  D_8009F8A0=real(constants[0]);D_8009F8A4=real(constants[1]);D_8009F8A8=real(constants[2]);D_8009F8AC=real(constants[3]);D_8009F8B0=real(constants[4]);D_8009F8B4=real(constants[5]);D_8009F8B8=real(constants[6]);
  {void(*callback)(struct127*)=func_150B10F0;callback(&owner);}
  hashValue=mix(hashValue,calls);hashValue=snapshot(hashValue);if(error||hashValue!=input->wanted)return 1+row%240;
 }return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    rows_text='{'+','.join('{'+','.join(hex(v)+'u'for v in row)+'}'for row in rows)+'}'
    for key,value in(('ROWS',rows_text),('CONSTANTS','{'+','.join(hex(v)+'u'for v in CONSTANTS)+'}'),('DISTANCE_BODY',distance),('TARGET_BODY',target)):code=code.replace(key,value)
    return code,len(cases)

def main():
    assert not(O/'native-v16.json').exists();code,count=harness();source=O/'native-harness-v16.c';assert not source.exists();source.write_text(code);runs=[]
    def build_run(src,exe,opt):
        command=native_command(opt)+['-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch',str(src),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(exe.name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-4000:]
        q=subprocess.run([str(exe)],cwd=R,capture_output=True);return q.returncode,command
    for opt in('-O0','-O2','-O3'):
        status,command=build_run(source,O/('native-v16-'+opt[1:]),opt);assert status==0,(opt,status);runs.append(dict(optimization=opt,cases=count,exit=status,command=command));print(json.dumps(dict(optimization=opt,cases=count,exit=status)),flush=True)
    changes={'first-equality':('actor) < D_8009F8A0','actor) <= D_8009F8A0'),'inner-equality':('distance < height &&','distance <= height &&'),'water-byte':('in_water == 1','in_water != 0'),'angle-wrap':('angle - 0x3000','angle - 0x3001'),'second-direction':('distance = func_1505A6F8(actor, &D_800CC2D0[0])','distance = func_1505A6F8(&D_800CC2D0[0], actor)'),'time-scale':('D_8009F8B4) * D_800D1550[0]','D_8009F8B4) * 1.0f')};controls=[]
    for label,(old,new)in changes.items():
        assert code.count(old)==1,(label,code.count(old));f=O/('native-negative-v16-'+label+'.c');assert not f.exists();f.write_text(code.replace(old,new));status,_=build_run(f,f.with_suffix(''),'-O2');assert status>0,(label,status);controls.append(dict(label=label,exit=status))
    result=dict(passed=True,cases_per_optimization=count,native_executions=count*3,runs=runs,SDK32_strict_aliasing_UBSan_LTO=True,target_source_body_unchanged=True,actual_distance_provider_C_body=True,other_helpers_typed_hostile_contracts=True,defined_union_float_bit_representations=True,player_Y_alias_is_same_native_object=True,exact_float_and_output_pointer_widths=True,guest_only_aliases_excluded=True,effective_negatives=controls,hardware_FCSR_or_NaN_payload_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (O/'native-v16.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
