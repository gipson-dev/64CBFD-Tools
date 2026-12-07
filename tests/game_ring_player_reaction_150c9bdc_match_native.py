"""Unchanged target and actual event-provider C under SDK32 and trapping UBSan."""
from tools.tests.game_ring_player_reaction_150c9bdc_match_guest import *
import hashlib,re,subprocess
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
def mix(h,v):return U((h^v)*16777619)
AFIELDS={0:4,0x14:4,0x1c:4,0x28:4,0x76:2,0x7a:2}
OFIELDS={0x10:4,0x18:4,0x44:4}
def snapshot_hash(h,snap):
    actors,own,desc,gate=snap
    for actor in range(26):
        i=0;blob=actors[actor*812:(actor+1)*812]
        while i<812:n=AFIELDS.get(i,1);h=mix(h,int.from_bytes(blob[i:i+n],'big'));i+=n
    i=0
    while i<84:n=OFIELDS.get(i,1);h=mix(h,int.from_bytes(own[i:i+n],'big'));i+=n
    for b in desc:h=mix(h,b)
    return mix(h,gate)
def signature(c,m,calls,obs):
    h=2166136261
    for(t,args),snap in zip(calls,obs):
        h=mix(h,t);h=mix(h,len(args))
        for v in args:h=mix(h,v)
        h=snapshot_hash(h,snap)
    h=mix(h,len(calls));return snapshot_hash(h,snapshot(m,c))
def harness():
    selected=(O/'selected-source-v10.c').read_text();target=definition(selected,'func_150C9BDC')
    match=re.search(r'typedef struct\s*\{(?:(?!typedef struct).)*?\}\s*RingUpdate150C8A68;',selected,re.S);assert match;ring=match[0]
    provider=definition((B/'conker/src/game_83300.c').read_text(),'func_1505D024').replace('s32 func_1505D024(','static s32 realEvent(',1).replace('    s32 pad;\n','')
    rows=[];cases=list(corpus())
    for c in cases:
        m,calls,obs=reference(fixture(c),c);rows.append([U(v)for v in c.__dict__.values()]+[signature(c,m,calls,obs)])
    code=r'''#include <ultra64.h>
#include "structs.h"
RING_TYPE
typedef char ABI32[sizeof(void*)==4&&sizeof(struct127)==812&&sizeof(RingUpdate150C8A68)==84?1:-1];
typedef struct {u32 state,kind,immune,height,geometry,radius,slot,active,mutation,real,peer,peerflag,gate,stunned,health,previous,phase,seed,realm,origin,wanted;}Case;
static const Case rows[]=ROWS;
struct127 D_800CC2D0[26];extern s32 D_800D121C;
__asm__(".globl D_800D121C\n.set D_800D121C,D_800CC2D0+20300\n.globl D_800D1292\n.set D_800D1292,D_800CC2D0+20418\n.globl D_800D1296\n.set D_800D1296,D_800CC2D0+20422\n.globl D_800D1340\n.set D_800D1340,D_800CC2D0+20592");
extern s16 D_800D1292,D_800D1296;extern u8 D_800D1340;
u8 D_800C35EA;struct127 *D_800D154C;
static union{struct252 value;u8 bytes[64];}descriptorBacking;
#define D_8009A9F8 (descriptorBacking.value)
static RingUpdate150C8A68 owner;static const Case*input;static u32 hashValue,calls,error;
static f32 real(u32 x){union{u32 u;f32 f;}v;v.u=x;return v.f;}
static u32 load(const void*p,u32 n){const u8*b=p;u32 v=0,i;for(i=0;i<n;i++)v|=(u32)b[i]<<(8*i);return v;}
static u32 big(const void*p,u32 n){const u8*b=p;u32 v=0,i;for(i=0;i<n;i++)v=(v<<8)|b[i];return v;}
static void fill(void*p,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(i*29+input->seed*11+90);}
static u32 pointer(const void*p){u32 v=(u32)p;if(v>=(u32)D_800CC2D0&&v<(u32)D_800CC2D0+sizeof(D_800CC2D0))return 0x800cc2d0+v-(u32)D_800CC2D0;if(p==&D_8009A9F8)return 0x8009a9f8;if(p==&owner)return 0x30000;error=91;return 0;}
static u32 mix(u32 h,u32 v){return(h^v)*16777619u;}
static u32 snapshot(u32 h){u32 actor,i,n;u8*p;
 for(actor=0;actor<26;actor++){p=(u8*)(D_800CC2D0+actor);i=0;while(i<812){n=i==0||i==0x14||i==0x1c||i==0x28?4:i==0x76||i==0x7a?2:1;h=mix(h,load(p+i,n));i+=n;}}
 p=(u8*)&owner;i=0;while(i<84){n=i==0x10||i==0x18||i==0x44?4:1;h=mix(h,load(p+i,n));i+=n;}
 for(i=0;i<64;i++)h=mix(h,descriptorBacking.bytes[i]);return mix(h,D_800C35EA);
}
static void observe(u32 t,u32 n,const u32*args){u32 i;hashValue=mix(hashValue,t);hashValue=mix(hashValue,n);for(i=0;i<n;i++)hashValue=mix(hashValue,args[i]);hashValue=snapshot(hashValue);calls++;}
static void effect(struct127*p){u32 index=(u32)(p-D_800CC2D0);struct127*next;
 if(input->mutation&1){p->interaction_state=-2;if(index<24){next=p+1;next->interaction_state=1;next->id=1;next->immune=0;next->unk28=0;next->x_position=owner.x;next->z_position=owner.z;}}
 if(input->mutation&2){owner.x=100;owner.z=-50;owner.radius=50;}
 if(input->mutation&4){D_800CC2D0[input->peer].unk65^=255;p->id=0x53;}
}
struct252 *func_1505C1A4(struct127*p){error=92;return &D_8009A9F8;}
s32 func_1505C1E4(void*a,struct127*b,void*c,s32 d,s32 e,s32 f,s32 g){error=93;return 0;}
u8 func_1505B9C4(void*a,struct127*b,struct252*c,struct252*d,u8 e,s32 f,u8 g){u32 args[7]={pointer(a),pointer(b),pointer(c),pointer(d),e,(u32)f,g};observe(0x1505b9c4,7,args);effect(b);return 0x57;}
PROVIDER_BODY
s32 func_1505D024(struct127*p,s32 event,u16 angle,s32 value){u32 args[4]={pointer(p),(u32)event,angle,(u32)value};observe(0x1505d024,4,args);if(input->real)return realEvent(p,event,angle,value);effect(p);return 0x24681357;}
f32 sqrtf(f32 value){f32 answer;__asm__("sqrtss %1,%0":"=x"(answer):"x"(value));return answer;}
TARGET_BODY
static void coordinates(f32*x,f32*z){switch(input->geometry){case 0:*x=3;*z=4;break;case 1:*x=0;*z=0;break;case 2:*x=100;*z=0;break;case 3:*x=0;*z=250;break;case 4:*x=-300;*z=400;break;case 5:*x=1.e10f;*z=-1.e10f;break;case 6:*x=real(0x7fc00000);*z=0;break;case 7:*x=real(0x7f800000);*z=real(0xff800000);break;default:*x=1000;*z=0;break;}}
static u32 run(void){u32 row,i;f32 x,z;
 for(row=0;row<sizeof(rows)/sizeof(rows[0]);row++){input=rows+row;hashValue=2166136261u;calls=error=0;if(input->realm)return 94;
  fill(D_800CC2D0,sizeof(D_800CC2D0));fill(&owner,sizeof(owner));fill(descriptorBacking.bytes,64);D_800C35EA=(u8)input->gate;coordinates(&x,&z);
  for(i=0;i<26;i++){struct127*p=D_800CC2D0+i;u32 active=i==25||input->active==2||(input->active==1&&i==input->slot);u16 original76=(u16)big((u8*)p+0x76,2);
   p->interaction_state=active?(s32)input->state:0;p->id=(u8)(input->active==2?(i%2?1:0x53):input->kind);p->x_position=x;p->z_position=z;p->unk28=real(input->height);p->immune=(u8)input->immune;p->unk13C=(u8)((input->seed+i)&1);p->unk124=(u8)input->peer;p->unk65=(u8)input->peerflag;p->stunned=(u8)input->stunned;p->health=(u8)input->health;p->unk76=original76;p->unk7A=(u16)(0x8000+((input->seed+i*277)&0x7fff));
  }
  owner.x=real(input->origin);owner.z=0;owner.radius=real(input->radius);
  {void(*callback)(RingUpdate150C8A68*,f32)=func_150C9BDC;callback(&owner,real(input->previous));}
  hashValue=mix(hashValue,calls);hashValue=snapshot(hashValue);if(error||hashValue!=input->wanted)return 1+row%240;
 }
 return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    rows_text='{'+','.join('{'+','.join(hex(v)+'u'for v in row)+'}'for row in rows)+'}'
    for key,value in(('RING_TYPE',ring),('ROWS',rows_text),('PROVIDER_BODY',provider),('TARGET_BODY',target)):code=code.replace(key,value)
    return code,len(cases)
def main():
    assert not(O/'native-v16.json').exists();code,count=harness();source=O/'native-harness-v16.c';assert not source.exists();source.write_text(code);runs=[]
    def build_run(src,exe,opt):
        command=native_command(opt)+['-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch',str(src),'-o',str(exe)];q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(exe.name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-4000:]
        q=subprocess.run([str(exe)],cwd=R,capture_output=True);return q.returncode,command
    for opt in('-O0','-O2','-O3'):
        status,command=build_run(source,O/('native-v16-'+opt[1:]),opt);assert status==0,(opt,status);runs.append(dict(optimization=opt,cases=count,exit=status,command=command));print(json.dumps(dict(optimization=opt,cases=count,exit=status)),flush=True)
    changes={'height-equality':('player->unk28 < 20.0f','player->unk28 <= 20.0f'),'outer-equality':('gap < 250.0f','gap <= 250.0f'),'event-mask':('func_1505D024(player, 0x6000E','func_1505D024(player, 0x6000F'),'last-player':('player != (struct127 *)&D_800D121C','player != D_800CC2D0 + 24'),'peer-flag':('D_800CC2D0[player->unk124].unk65 != 0','D_800CC2D0[player->unk124].unk65 == 0'),'wrong-previous-radius':('gap = owner->radius - innerRadius','gap = previousRadius - innerRadius')};controls=[]
    for label,(old,new)in changes.items():
        assert old in code;bad=code.replace(old,new);f=O/('native-negative-v16-'+label+'.c');assert not f.exists();f.write_text(bad);status,_=build_run(f,f.with_suffix(''),'-O2');assert status>0,(label,status);controls.append(dict(label=label,exit=status))
    result=dict(passed=True,cases_per_optimization=count,native_executions=count*3,runs=runs,SDK32_strict_aliasing_UBSan_LTO=True,target_source_body_unchanged=True,actual_event_provider_C_body=True,provider_only_unused_pad_declaration_removed=True,unselected_provider_branches_reject=True,exact_typed_service_ABI=True,global_handler_angles_alias_26th_actor=True,wire_initialization_preserves_numeric_halfwords_and_untouched_bytes=True,typed_two_argument_void_callback=True,previousRadius_not_used_by_target=True,SSE_single_sqrt_RNE=True,guest_only_aliases_excluded=True,effective_negatives=controls,hardware_FCSR_or_NaN_payload_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (O/'native-v16.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
