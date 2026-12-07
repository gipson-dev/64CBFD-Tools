"""SDK32 replay of the unchanged body against independent guest-model signatures."""
from tools.tests.game_linked_actor_position_150b17dc_match_guest import *
import re,subprocess
from tools.tests.test_game_projected_packet_draw import native_command
FIELDS={0:4,0x14:4,0x18:4,0x1c:4,0x20:4,0x24:4,0x3c:4,0x40:4,0x7a:2,0xb8:4,0x16c:4,0x170:4,0x21c:2}
def definition(text,name):
    m=re.search(r'(?m)^[A-Za-z_]\w*(?:\s*\*+\s*|\s+)'+name+r'\([^;{}]*\)\s*\{',text);assert m
    a=text.index('{',m.start());depth=0
    for token in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|[{}]',text[a:]):
        if token[0]=='{':depth+=1
        elif token[0]=='}':
            depth-=1
            if not depth:return text[m.start():a+token.end()]
    raise AssertionError(name)
def mix(h,v):return U((h^v)*16777619)
def snap_hash(h,snap):
    objects,keys,step,bias,constant0,constant1=snap
    for r in range(len(objects)//812):
        blob=objects[r*812:(r+1)*812];i=0
        while i<812:n=FIELDS.get(i,1);h=mix(h,int.from_bytes(blob[i:i+n],'big'));i+=n
    for v in(*keys,step,bias,constant0,constant1):h=mix(h,v)
    return h
def signature(c,m,calls,obs):
    h=2166136261
    for(t,args),snap in zip(calls,obs):
        h=mix(h,t);h=mix(h,len(args))
        for v in args:h=mix(h,v)
        h=snap_hash(h,snap)
    return snap_hash(mix(h,len(calls)),snapshot(m,c))
def harness():
    target=definition((O/'selected-source-v11.c').read_text(),'func_150B17DC')
    cases=[c for c in corpus()if c.geometry not in(3,4)and c.sine&0x7f800000!=0x7f800000];rows=[]
    for c in cases:
        m,calls,obs=reference(fixture(c),c);rows.append([U(v)for v in c.__dict__.values()]+[signature(c,m,calls,obs)])
    code=r'''#include <ultra64.h>
#include "structs.h"
typedef char ABI32[sizeof(void*)==4&&sizeof(struct127)==812?1:-1];
typedef char Offsets[__builtin_offsetof(struct127,x_position)==0x14&&__builtin_offsetof(struct127,gravity)==0x24&&__builtin_offsetof(struct127,unk7A)==0x7a&&__builtin_offsetof(struct127,unk7E)==0x7e&&__builtin_offsetof(struct127,in_water)==0xad&&__builtin_offsetof(struct127,unkB8)==0xb8&&__builtin_offsetof(struct127,unk13C)==0x13c&&__builtin_offsetof(struct127,unk1E5)==0x1e5&&__builtin_offsetof(struct127,unk21C)==0x21c?1:-1];
typedef struct{u32 mode,tick,counter,step,bias,hit,realm,mutation,sine,angle,phase,seed,real_selector,geometry,wanted;}Case;
static const Case rows[]=ROWS;
static const u32 constants[2]=CONSTANTS;
struct127 D_800CC2D0[26];static struct127 owner;
f32 D_8009F8C4,D_8009F8C8;u8 D_800C3E78,D_800BE9A0;
static const Case*input;static u32 hashValue,calls,error;static s32*indexOutput;
static f32 real(u32 v){union{u32 u;f32 f;}x;x.u=v;return x.f;}
static u32 word(f32 v){union{u32 u;f32 f;}x;x.f=v;return x.u;}
static u32 load(const void*p,u32 n){const u8*b=p;u32 i,v=0;for(i=0;i<n;i++)v|=(u32)b[i]<<(8*i);return v;}
static u32 big(const void*p,u32 n){const u8*b=p;u32 i,v=0;for(i=0;i<n;i++)v=(v<<8)|b[i];return v;}
static void store(void*p,u32 v,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(v>>(8*i));}
static void fill(void*p,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(i*29+input->seed*11+90);}
static struct127*linked(void){return D_800CC2D0+input->hit;}
static struct127*actor(void){return input->realm==0?&owner:input->realm==1?linked():input->realm==2?D_800CC2D0:D_800CC2D0+(input->hit+1)%26;}
static u32 pointer(const void*p){u32 i;if(p==&owner)return 0x30000;for(i=0;i<26;i++)if(p==D_800CC2D0+i)return 0x800cc2d0+812*i;error=91;return 0;}
static u32 mix(u32 h,u32 v){return(h^v)*16777619u;}
static u32 field(u32 i){return i==0||i==0x14||i==0x18||i==0x1c||i==0x20||i==0x24||i==0x3c||i==0x40||i==0xb8||i==0x16c||i==0x170?4:i==0x7a||i==0x21c?2:1;}
static u32 snapshot(u32 h){u32 r,i,n;struct127*p;
 for(r=0;r<27;r++){p=r?D_800CC2D0+r-1:&owner;if(r&&p!=D_800CC2D0&&p!=actor()&&p!=linked())continue;
  for(i=0;i<812;){n=field(i);h=mix(h,load((u8*)p+i,n));i+=n;}}
 for(i=0;i<26;i++)h=mix(h,(u32)D_800CC2D0[i].interaction_state);
 h=mix(h,D_800BE9A0);h=mix(h,D_800C3E78);h=mix(h,word(D_8009F8C4));return mix(h,word(D_8009F8C8));
}
static void observe(u32 t,u32 n,const u32*args){u32 i;hashValue=mix(hashValue,t);hashValue=mix(hashValue,n);for(i=0;i<n;i++)hashValue=mix(hashValue,args[i]);hashValue=snapshot(hashValue);calls++;}
static void effect(u32 t){struct127*p=actor(),*q=linked();
 if(input->mutation&1&&t==0x1505eeb0&&!input->real_selector){p->unk1E5=(u8)(input->mode+1);p->unk7E=255;p->unk21C=65535;D_800BE9A0=200;}
 if(input->mutation&2&&t==0x15056b08){p->unk1E5=input->seed&1?2:0;p->unk7E=137;p->unk21C=12345;p->y_position=71;q->x_position=-73;D_800BE9A0=63;}
 if(input->mutation&4&&t==0x150ad78c){q->unkB8=-79;p->y_position=83;p->unk7E=151;D_800BE9A0=7;}
 if(input->mutation&8&&t==0x1505a770){p->y_position=-19;q->unkB8=3.25f;D_800C3E78=255;}
 if(input->mutation&16&&t==0x1505a184){p->x_position=97;p->y_position=-101;p->z_position=103;q->unk7A=0xff80;D_800BE9A0=255;p->unk7E=250;}
 if(input->mutation&32&&t==0x1505a630){p->x_position=-107;p->gravity=109;p->unk1E5=113;}
}
struct127*func_1505EEB0(s32 key,s32*out){u32 args[2]={(u32)key,0x4100c};s32 i=0;struct127*p=D_800CC2D0;
 observe(0x1505eeb0,2,args);if(!out||((u32)out&3))error=92;indexOutput=out;
 if(input->real_selector){if(key!=p->interaction_state){do{i++;p++;}while(i<25&&key!=p->interaction_state);}*out=i;return p;}
 effect(0x1505eeb0);*out=(s32)input->hit;return linked();
}
s32 func_15056B08(s32 value){u32 args[1]={pointer((void*)(u32)value)};observe(0x15056b08,1,args);effect(0x15056b08);return(s32)0xa5000002u;}
f32 func_150AD78C(f32 phase){u32 args[1]={word(phase)};observe(0x150ad78c,1,args);effect(0x150ad78c);return real(input->sine);}
void func_1505A770(struct127*p){u32 args[1]={pointer(p)};observe(0x1505a770,1,args);effect(0x1505a770);}
void func_1505A184(u16 yaw,f32 radius,f32 pitch,f32*x,f32*z,f32*y){u32 args[6]={yaw,word(radius),word(pitch),0x41000,0x41004,0x41008};
 observe(0x1505a184,6,args);if(!x||!z||!y||x==z||x==y||z==y||(void*)x==(void*)indexOutput||(void*)z==(void*)indexOutput||(void*)y==(void*)indexOutput)error=93;
 effect(0x1505a184);*x=2+(f32)(input->seed%4);*z=-3-(f32)(input->seed%3);*y=4+(f32)(input->seed%5);
}
u16 func_1505A630(f32 dx,f32 dz,s32 mode){u32 args[3]={word(dx),word(dz),(u32)mode};observe(0x1505a630,3,args);effect(0x1505a630);return(u16)input->angle;}
TARGET_BODY
static void prepare(struct127*p){u32 i,n;u8*b=(u8*)p;for(i=0;i<812;){n=field(i);if(n>1)store(b+i,big(b+i,n),n);i+=n;}}
static void coordinates(struct127*p){switch(input->geometry){case 0:p->x_position=7;p->y_position=-9;p->z_position=11;break;
 case 1:p->x_position=real(0x80000000);p->y_position=0;p->z_position=real(0x80000000);break;
 case 2:p->x_position=1e20f;p->y_position=-1e20f;p->z_position=1e20f;break;
 default:p->x_position=real(1);p->y_position=real(0x80000001);p->z_position=real(0x80000001);break;}}
static u32 run(void){u32 row,i;struct127*p;
 for(row=0;row<sizeof(rows)/sizeof(rows[0]);row++){input=rows+row;hashValue=2166136261u;calls=error=0;indexOutput=0;
  fill(D_800CC2D0,sizeof(D_800CC2D0));fill(&owner,sizeof(owner));prepare(&owner);
  for(i=0;i<26;i++){p=D_800CC2D0+i;prepare(p);p->interaction_state=-(s32)i-1;p->x_position=(f32)i+3;p->y_position=2*(f32)i-7;p->z_position=-(f32)i-11;p->y_velocity=1;p->gravity=-.5f;p->unkB8=1.25f;p->unk7A=(u16)(i*2345);}
  if(input->hit<25)linked()->interaction_state=10;p=actor();coordinates(p);p->unk1E5=(u8)input->mode;p->unk7E=(u8)input->tick;p->unk21C=(u16)input->counter;
  D_800BE9A0=(u8)input->step;D_800C3E78=(u8)input->bias;D_8009F8C4=real(constants[0]);D_8009F8C8=real(constants[1]);
  {void(*callback)(struct127*)=func_150B17DC;callback(p);}
  hashValue=mix(hashValue,calls);hashValue=snapshot(hashValue);
  if(error||hashValue!=input->wanted){u32 debug[4]={row,input->wanted,hashValue,error};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(debug),"d"(16):"memory");return 1+row%240;}
 }return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    data='{'+','.join('{'+','.join(hex(v)+'u'for v in row)+'}'for row in rows)+'}'
    for key,value in(('ROWS',data),('CONSTANTS','{'+','.join(hex(v)+'u'for v in CONSTANTS)+'}'),('TARGET_BODY',target)):code=code.replace(key,value)
    return code,len(cases)
def main():
    assert not(O/'native-v14.json').exists()and json.loads((O/'guest-v13.json').read_bytes())['passed']
    code,count=harness();source=O/'native-harness-v14.c';assert not source.exists();source.write_text(code);runs=[]
    def build_run(src,exe,opt):
        command=native_command(opt)+['-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch',str(src),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(exe.name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-4000:]
        q=subprocess.run([str(exe)],cwd=R,capture_output=True);(O/(exe.name+'-run.bin')).write_bytes(q.stdout+q.stderr)
        return q.returncode,command,struct.unpack('<4I',q.stdout)if len(q.stdout)==16 else q.stdout[:64].hex()
    for opt in('-O0','-O2','-O3'):
        status,command,debug=build_run(source,O/('native-v14-'+opt[1:]),opt);assert status==0,(opt,status,debug)
        runs.append(dict(optimization=opt,cases=count,exit=status,command=command));print(json.dumps(dict(optimization=opt,cases=count,exit=status)),flush=True)
    changes={'mode-gate':('actor->unk1E5 == 2','actor->unk1E5 == 3'),'counter-divisor':('actor->unk21C / 5','actor->unk21C / 6'),
        'height-offset':('actor->y_position - 170.0f','actor->y_position - 171.0f'),'phase-step':('D_800BE9A0 << 8','D_800BE9A0 << 7'),
        'angle-direction':('D_800CC2D0[0].x_position - actor->x_position','actor->x_position - D_800CC2D0[0].x_position'),
        'heading-wrap':('actor->unk7A + 0x4000','actor->unk7A + 0x4001')};controls=[]
    for label,(old,new)in changes.items():
        assert code.count(old)==1,(label,code.count(old));f=O/('native-negative-v14-'+label+'.c');assert not f.exists();f.write_text(code.replace(old,new))
        status,_,debug=build_run(f,f.with_suffix(''),'-O2');assert status>0 and isinstance(debug,tuple),(label,status,debug);controls.append(dict(label=label,exit=status,debug=debug))
    q=dict(passed=True,cases_per_optimization=count,native_executions=count*3,runs=runs,SDK32_strict_aliasing_trapping_UBSan_LTO=True,
        exact_target_source_body=True,signature_and_all_used_struct_widths_and_offsets_checked=True,
        independent_guest_model_expected_call_and_state_signatures=True,original_selector_contract_replayed_in_native_C=True,
        all_six_typed_helper_boundaries_and_three_distinct_float_outputs=True,actor_linked_and_player_aliases_included=True,
        nonfinite_payload_extensions_kept_guest_only=True,defined_union_float_representations=True,effective_negatives=controls,
        hardware_FCSR_or_NaN_payload_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (O/'native-v14.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
