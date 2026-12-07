"""Unchanged target C, defined cosine representation adapter and SDK32 aliases."""
from tools.tests.game_text_coordinate_clamp_1516d0cc_match_guest_core import *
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
RFIELDS={0x28:4,0x38:4,0x3c:4,0x58:4,0x5c:4,0x60:4};BFIELDS={0x24:4,0x28:4,0x2c:4,0x30:4}
def mix(h,v):return U((h^v)*16777619)
def snap_hash(h,snap):
    record,b0,b1,pointer,r0,r1=snap
    for blob,fields in((record,RFIELDS),(b0,BFIELDS),(b1,BFIELDS)):
        i=0
        while i<len(blob):n=fields.get(i,1);h=mix(h,int.from_bytes(blob[i:i+n],'big'));i+=n
    for v in(pointer,r0,r1):h=mix(h,v)
    return h
def signature(c,m,calls,obs):
    h=2166136261
    for(t,args),snap in zip(calls,obs):
        h=mix(h,t);h=mix(h,len(args))
        for v in args:h=mix(h,v)
        h=snap_hash(h,snap)
    return snap_hash(mix(h,len(calls)),snapshot(m,c))
def harness():
    selected=(O/'selected-source-v32.c').read_text();target=definition(selected,'func_1516D0CC')
    types=[]
    for name in('TextClampRecord','TextClampBounds'):
        m=re.search(r'typedef struct\s*\{(?:(?!typedef struct).)*?\}\s*'+name+';',selected,re.S);assert m;types.append(m[0])
    provider=definition((B/'conker/src/libultra/gu/cosf.c').read_text(),'cosf').replace('f32 cosf(','static f32 realCosine(',1)
    old='raw = *(s32 *)&angle;';assert provider.count(old)==1
    provider=provider.replace(old,'{ union { f32 value; s32 bits; } representation; representation.value = angle; raw = representation.bits; }')
    cases=list(corpus());rows=[]
    for c in cases:
        m,calls,obs=reference(fixture(c),c);rows.append([U(v)for v in c.__dict__.values()]+[signature(c,m,calls,obs)])
    code=r'''#include <ultra64.h>
TYPES
typedef char ABI32[sizeof(void*)==4&&sizeof(TextClampRecord)==100&&sizeof(TextClampBounds)==52?1:-1];
typedef struct{u32 x,y,width,height,scale,angle,cosine,resolution0,resolution1,bounds,view,mutation,real,alias,phase,seed,null,wanted;}Case;
static const Case rows[]=ROWS;
static const u32 targetConstants[2]=TARGET_CONSTANTS;
static const u32 cosineConstants[9]=COS_CONSTANTS;
u16 D_80090562,D_80090582;f32 D_800A6DE4,D_800A6DE8;
f32 D_80085EA0,D_80085EA4,D_80085EA8,D_80085EAC,D_80098D70[5],D_8002C920;
s32 D_800BE628;
#define TEXT_CLAMP_BOUNDS ((TextClampBounds *)(u32)D_800BE628)
static TextClampRecord record;static TextClampBounds boxes[2];
static const Case*input;static u32 hashValue,calls,error;
static f32 real(u32 x){union{u32 u;f32 f;}v;v.u=x;return v.f;}
static u32 word(f32 x){union{u32 u;f32 f;}v;v.f=x;return v.u;}
static u32 load(const void*p,u32 n){const u8*b=p;u32 v=0,i;for(i=0;i<n;i++)v|=(u32)b[i]<<(8*i);return v;}
static u32 big(const void*p,u32 n){const u8*b=p;u32 v=0,i;for(i=0;i<n;i++)v=(v<<8)|b[i];return v;}
static void store(void*p,u32 v,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(v>>(8*i));}
static void fill(void*p,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(i*29+input->seed*11+90);}
static u32 mix(u32 h,u32 v){return(h^v)*16777619u;}
static u32 pointer(const void*p){if(p==boxes)return 0x60000;if(p==boxes+1)return 0x70000;error=91;return 0;}
static u32 field(u32 i,u32 bounds){return(bounds?(i==0x24||i==0x28||i==0x2c||i==0x30):(i==0x28||i==0x38||i==0x3c||i==0x58||i==0x5c||i==0x60))?4:1;}
static u32 snapshot(u32 h){u32 which,i,n,length;u8*p;
 for(which=0;which<3;which++){p=(u8*)(which?(void*)(boxes+which-1):(void*)&record);length=which?52:100;for(i=0;i<length;){n=field(i,which!=0);h=mix(h,load(p+i,n));i+=n;}}
 h=mix(h,pointer(TEXT_CLAMP_BOUNDS));h=mix(h,D_80090562);return mix(h,D_80090582);
}
static void observe(f32 angle){hashValue=mix(hashValue,0x15047c00);hashValue=mix(hashValue,1);hashValue=mix(hashValue,word(angle));hashValue=snapshot(hashValue);calls++;}
static void outputs(f32**x,f32**y){switch(input->alias){case 0:*x=&record.x;*y=&record.y;break;case 1:*x=*y=&record.x;break;case 2:*x=&record.scale;*y=&record.height;break;case 3:*x=&boxes[0].left;*y=&boxes[0].top;break;case 4:*x=&record.angle;*y=&record.y;break;default:*x=&record.y;*y=&record.x;break;}}
static void effect(void){f32*x,*y;outputs(&x,&y);
 if(input->mutation&1){record.width=48;record.height=13;record.scale=2;*x=-7.25f;*y=17.75f;}
 if(input->mutation&2)D_800BE628=(s32)(u32)(TEXT_CLAMP_BOUNDS==boxes?boxes+1:boxes);
 if(input->mutation&4){TEXT_CLAMP_BOUNDS->top=-12;TEXT_CLAMP_BOUNDS->bottom=37;TEXT_CLAMP_BOUNDS->left=-23;TEXT_CLAMP_BOUNDS->right=61;}
 if(input->mutation&8)record.angle=-2;
 if(input->mutation&16){D_80090562=7;D_80090582=11;}
}
PROVIDER_BODY
f32 cosf(f32 angle){observe(angle);if(input->real)return realCosine(angle);effect();return real(input->cosine);}
TARGET_BODY
static void prepare(void*p,u32 length,u32 bounds){u32 i,n;u8*b=p;for(i=0;i<length;){n=field(i,bounds);if(n>1)store(b+i,big(b+i,n),n);i+=n;}}
static void limits(TextClampBounds*b,u32 index){switch((input->bounds+index)%5){case 0:b->top=0;b->bottom=100;b->left=0;b->right=200;break;case 1:b->top=-50;b->bottom=50;b->left=-100;b->right=100;break;case 2:b->top=30;b->bottom=20;b->left=40;b->right=10;break;case 3:b->top=-1.e6f;b->bottom=1.e6f;b->left=-1.e6f;b->right=1.e6f;break;default:b->top=b->bottom=b->left=b->right=0;break;}}
static u32 run(void){u32 row,i;f32*x,*y;
 for(row=0;row<sizeof(rows)/sizeof(rows[0]);row++){input=rows+row;hashValue=2166136261u;calls=error=0;if(input->null||input->alias>5)return 94;
  fill(&record,100);fill(boxes,52);fill(boxes+1,52);prepare(&record,100,0);prepare(boxes,52,1);prepare(boxes+1,52,1);
  record.scale=real(input->scale);record.width=real(input->width);record.height=real(input->height);record.angle=real(input->angle);record.x=real(input->x);record.y=real(input->y);limits(boxes,0);limits(boxes+1,1);D_800BE628=(s32)(u32)(boxes+(input->view!=0));D_80090562=(u16)input->resolution0;D_80090582=(u16)input->resolution1;
  D_800A6DE4=real(targetConstants[0]);D_800A6DE8=real(targetConstants[1]);D_80085EA0=real(cosineConstants[0]);D_80085EA4=real(cosineConstants[1]);D_80085EA8=real(cosineConstants[2]);D_80085EAC=0;D_8002C920=real(cosineConstants[3]);for(i=0;i<5;i++)D_80098D70[i]=real(cosineConstants[4+i]);
  outputs(&x,&y);*x=real(input->x);*y=real(input->y);
  {void(*callback)(TextClampRecord*,f32*,f32*,f32*)=func_1516D0CC;callback(&record,x,y,&boxes[1].right);}
  hashValue=mix(hashValue,calls);hashValue=snapshot(hashValue);if(error||hashValue!=input->wanted)return 1+row%240;
 }return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    rows_text='{'+','.join('{'+','.join(hex(v)+'u'for v in row)+'}'for row in rows)+'}'
    coeff=[POOL[n]['words'][0]for n in('D_80085EA0','D_80085EA4','D_80085EA8','D_8002C920')]+POOL['D_80098D70']['words']
    for key,value in(('TYPES','\n'.join(types)),('ROWS',rows_text),('TARGET_CONSTANTS','{'+','.join(hex(v)+'u'for v in CONSTANTS)+'}'),('COS_CONSTANTS','{'+','.join(hex(v)+'u'for v in coeff)+'}'),('PROVIDER_BODY',provider),('TARGET_BODY',target)):code=code.replace(key,value)
    return code,len(cases)
def main():
    assert 'extern s32 D_800BE628;'in(O/'selected-source-v32.c').read_text()and 'extern s32  D_800BE628;'in(B/'conker/include/variables.h').read_text()
    assert not(O/'native-v33.json').exists();code,count=harness();source=O/'native-harness-v33.c';assert not source.exists();source.write_text(code);runs=[]
    def build_run(src,exe,opt):
        command=native_command(opt)+['-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch',str(src),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(exe.name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-4000:]
        q=subprocess.run([str(exe)],cwd=R,capture_output=True);return q.returncode,command
    for opt in('-O0','-O2','-O3'):
        status,command=build_run(source,O/('native-v33-'+opt[1:]),opt);assert status==0,(opt,status);runs.append(dict(optimization=opt,cases=count,exit=status,command=command));print(json.dumps(dict(optimization=opt,cases=count,exit=status)),flush=True)
    changes={'margin':('- margin;','- margin * 0.5f;'),'bottom-direction':('TEXT_CLAMP_BOUNDS->bottom < edges[EDGE_BOTTOM]','TEXT_CLAMP_BOUNDS->bottom > edges[EDGE_BOTTOM]'),'left-direction':('originalX - (edges[EDGE_LEFT]','originalX + (edges[EDGE_LEFT]'),'right-direction':('originalX + (TEXT_CLAMP_BOUNDS->right','originalX - (TEXT_CLAMP_BOUNDS->right'),'unused-angle':('record->angle + D_800A6DE4','*unusedAngle + D_800A6DE4'),'x-truncation':('*x = (f32)(s32)*x;','*x = *x;')};controls=[]
    for label,(old,new)in changes.items():
        assert code.count(old)==1,(label,code.count(old));f=O/('native-negative-v33-'+label+'.c');assert not f.exists();f.write_text(code.replace(old,new));status,_=build_run(f,f.with_suffix(''),'-O2');assert status>0,(label,status);controls.append(dict(label=label,exit=status))
    result=dict(passed=True,cases_per_optimization=count,native_executions=count*3,runs=runs,SDK32_strict_aliasing_UBSan_LTO=True,target_source_body_unchanged=True,canonical_SDK_viewport_address_word=True,actual_cosine_C_polynomial_and_range_logic=True,cosine_adapter_changes_only_incompatible_bit_read_to_defined_union=True,exact_float_output_and_unused_fourth_pointer_ABI=True,unused_angle_uses_separate_valid_native_object=True,ordinary_same_type_record_output_and_viewport_field_aliases=True,guest_only_null_invalid_cast_and_zero_resolution_cases_excluded=True,effective_negatives=controls,FCSR_hardware_or_arbitrary_NaN_payload_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (O/'native-v33.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
