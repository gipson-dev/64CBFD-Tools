"""Unchanged target C under SDK32, real bounded providers and hostile contracts."""
from tools.tests.game_mesh_centroid_rotation_151196d4_match_guest import *
import hashlib,re,subprocess
from tools.tests.test_game_projected_packet_draw import native_command
FIELDS={0x16:2,0x1c:4,0x28:4,0x54:2,0x84:4}
def mix(h,v):return U((h^v)*16777619)
def snapshot_hash(h,snap):
    mesh,vertices,alternate,scale=snap;i=0
    while i<160:
        n=FIELDS.get(i,1);h=mix(h,int.from_bytes(mesh[i:i+n],'big'));i+=n
    for data in(vertices,alternate):
        for j in range(0,len(data),16):
            for k in(0,2,4,6):h=mix(h,int.from_bytes(data[j+k:j+k+2],'big'))
            for k in range(8,16):h=mix(h,data[j+k])
    return mix(h,scale)
def signature(c,m,calls,obs):
    h=2166136261
    for(t,args),snap in zip(calls,obs):
        h=mix(h,t);h=mix(h,len(args))
        for v in args:h=mix(h,v)
        h=snapshot_hash(h,snap)
    h=mix(h,len(calls));return snapshot_hash(h,snapshot(m,c))
def definition(text,name):
    match=re.search(r'(?m)^[A-Za-z_]\w*(?:\s*\*+\s*|\s+)'+name+r'\([^;{}]*\)\s*\{',text);assert match,name
    opening=text.index('{',match.start());depth=0
    for token in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|[{}]',text[opening:]):
        if token[0]=='{':depth+=1
        elif token[0]=='}':
            depth-=1
            if not depth:return text[match.start():opening+token.end()]
    raise AssertionError(name)
def harness():
    selected=(O/'selected-source-v16.c').read_text();target=selected[selected.index('extern f32 D_800A315C;'):selected.index('\ns32 func_15119938',selected.index('extern f32 D_800A315C;'))]
    prop=definition((B/'conker/src/game/generated_142560.c').read_text(),'func_151194D4').replace('void func_151194D4(','static void realProp(',1)
    angle=definition((B/'conker/src/game/done/game_75950.c').read_text(),'func_150484A0').replace('f32 func_150484A0(','static f32 realAngle(',1)
    trig=(B/'conker/src/game_75E60.c').read_text();cosine=definition(trig,'func_150489B0').replace('f32 func_150489B0(','static f32 realCos(',1);sine=definition(trig,'func_15048A40').replace('f32 func_15048A40(','static f32 realSin(',1)
    cases=list(corpus());rows=[]
    for c in cases:
        m,calls,obs=reference(fixture(c),c);rows.append([U(v)for v in c.__dict__.values()]+[angle_answer(c),signature(c,m,calls,obs)])
    table=[read(CONSTANTS,0x8009a020+4*i)for i in range(512)];pools=[read(CONSTANTS,0x80098de0+4*i)for i in range(7)]
    code=r'''#include <ultra64.h>
typedef char ABI32[sizeof(void*)==4&&sizeof(s32)==4&&sizeof(f32)==4&&sizeof(Vtx)==16&&sizeof(Gfx)==8?1:-1];
static const u32 rows[][11]=ROWS;
static u8 *state;static Vtx *vertices,*alternate,*angleBase;static Gfx *commands;
static const u32 *input;static u32 cap,calls,counts[4],hashValue,error;
f32 D_800A315C;static f32 table[512];
#define D_8009A020 (table+0)
#define D_8009A220 (table+128)
#define D_8009A420 (table+256)
#define D_8009A620 (table+384)
f32 D_80098DE0,D_80098DE4,D_80098DE8,D_80098DEC,D_80098DF0,D_80098DF4,D_80098DF8;
static f32 real(u32 x){union{u32 u;f32 f;}v;v.u=x;return v.f;}
static u32 word(f32 x){union{u32 u;f32 f;}v;v.f=x;return v.u;}
static u32 load(const void*p,u32 n){const u8*b=p;u32 v=0,i;for(i=0;i<n;i++)v|=(u32)b[i]<<(8*i);return v;}
static void store(void*p,u32 v,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(v>>(8*i));}
static u32 pointer(const void*p){u32 a=(u32)p;if(a>=(u32)vertices&&a<=(u32)vertices+cap*16)return 0x50000+a-(u32)vertices;if(a>=(u32)alternate&&a<=(u32)alternate+cap*16)return 0x60000+a-(u32)alternate;if(p==state)return 0x30000;if(p==commands)return 0x70000;error=91;return 0;}
static u32 mix(u32 h,u32 v){return(h^v)*16777619u;}
static u32 snapshot(u32 h){
 u32 i=0,j,n,v;static const u32 offsets[5]={0x16,0x1c,0x28,0x54,0x84},sizes[5]={2,4,4,2,4};Vtx*base;
 while(i<160){n=1;for(j=0;j<5;j++)if(i==offsets[j]){n=sizes[j];break;}v=load(state+i,n);if(i==0x1c||i==0x28)v=pointer(*(void**)(state+i));h=mix(h,v);i+=n;}
 for(j=0;j<2;j++){base=j?alternate:vertices;for(i=0;i<cap;i++){u32 k;for(k=0;k<8;k+=2)h=mix(h,load((u8*)(base+i)+k,2));for(k=8;k<16;k++)h=mix(h,((u8*)(base+i))[k]);}}
 return mix(h,word(D_800A315C));
}
static void observe(u32 t,u32 n,u32 a,u32 b,u32 c,u32 d){u32 args[4]={a,b,c,d},i;hashValue=mix(hashValue,t);hashValue=mix(hashValue,n);for(i=0;i<n;i++)hashValue=mix(hashValue,args[i]);hashValue=snapshot(hashValue);calls++;}
static void effect(u32 t){
 if(t==0){if(input[6]&1){store(state+0x16,input[1]>=32768?0:input[1]<3?input[1]:3,2);store(state+0x54,0x21,2);}}
 else if(t==1&&(input[6]&2)){*(Vtx**)(state+0x28)=alternate;store(state+0x16,input[1]<3?input[1]:3,2);}
 else if(t==2&&(input[6]&4)){D_800A315C=real(0x42a2f983);angleBase[0].v.ob[0]=32767;store(state+0x16,0,2);}
 else if(t==3&&(input[6]&8)){store(state+0x16,input[1]+1<12?input[1]+1:12,2);angleBase[1].v.flag=1;angleBase[1].v.ob[2]=-32768;}
}
void func_151194D4(u8*,s16*,s32,s32);f32 func_150489B0(u8);f32 func_15048A40(u8);
f32 sqrtf(f32 x){error=92;return 0;}f32 func_15048360(f32 x){error=93;return 0;}
PROP_BODY
ANGLE_BODY
COS_BODY
SIN_BODY
__attribute__((noinline)) void func_151194D4(u8*m,s16*p,s32 limit,s32 group){
 counts[0]++;observe(0x151194d4,4,pointer(m),pointer(p),(u32)limit,(u32)group);
 if(input[5]&1)realProp(m,p,limit,group);else{u8*v=(u8*)p+16;if((u32)v<(u32)vertices+cap*16&&load(v+6,2)==0)store(v+6,(u32)group,2);effect(0);}
}
__attribute__((noinline)) f32 func_150484A0(f32 x,f32 z){f32 value;counts[1]++;observe(0x150484a0,2,word(x),word(z),0,0);angleBase=*(Vtx**)(state+0x28);value=input[5]&4?realAngle(x,z):real(input[9]);effect(1);return value;}
__attribute__((noinline)) f32 func_15048A40(u8 a){f32 value;static const f32 answers[4]={0.5f,-0.25f,1.f,-1.f};counts[2]++;observe(0x15048a40,1,a,0,0,0);value=input[5]&2?realSin(a):answers[(input[8]+counts[2]-1)%4];effect(2);return value;}
__attribute__((noinline)) f32 func_150489B0(u8 a){f32 value;static const f32 answers[4]={1.f,0.f,-1.f,0.75f};counts[3]++;observe(0x150489b0,1,a,0,0,0);value=input[5]&2?realCos(a):answers[(input[8]+counts[3]-1)%4];effect(3);return value;}
TARGET_BODY
static void coordinates(u32 i,s32*x,s32*y,s32*z){
 u32 p=input[0];*y=(s32)(i%3);
 if(p==0){*x=20+10*(s32)i;*z=5*(s32)(i%2);}
 else if(p==1){*x=i%2?30:-30;*y=(s32)(i%2);*z=0;}
 else if(p==2){static const s32 xs[6]={-32768,32767,-32768,-1,0,32767},zs[6]={-32768,32767,32767,-1,0,-32768};*x=xs[i%6];*y=(s16)(i*7777);*z=zs[i%6];}
 else if(p==3){*x=(s32)i-3;*y=0;*z=3-(s32)i;}
 else if(p==4){*x=i%2?10:20;*y=0;*z=0;}
 else if(p==5){*x=21;*y=(s32)i;*z=21;}
 else if(p==6||p==7){*x=0;*y=(s32)i;*z=p==6?30:-30;}
 else if(p==8||p==9){*x=p==8?30:-30;*y=(s32)i;*z=0;}
 else{*x=32767;*y=0;*z=0;}
}
static u32 run(void){
 static const u32 tableWords[512]=TABLE;
 static const u32 poolWords[7]=POOLS;
 u32 parameters[6]={0,65536,3,0x22,0xffffffffu,0},result,i,j,row;u8*region;
 __asm__ volatile("int $0x80":"=a"(result):"0"(90),"b"(parameters):"memory");if(result>=0xfffff000u)return 250;
 region=(u8*)result;state=region;vertices=(Vtx*)(region+4096);alternate=(Vtx*)(region+20480);commands=(Gfx*)(region+40960);
 for(i=0;i<512;i++)table[i]=real(tableWords[i]);
 D_80098DE0=real(poolWords[0]);D_80098DE4=real(poolWords[1]);D_80098DE8=real(poolWords[2]);D_80098DEC=real(poolWords[3]);D_80098DF0=real(poolWords[4]);D_80098DF4=real(poolWords[5]);D_80098DF8=real(poolWords[6]);
 for(row=0;row<sizeof(rows)/sizeof(rows[0]);row++){
  Vtx*base;input=rows[row];cap=input[1]==601?608:16;calls=error=0;hashValue=2166136261u;for(i=0;i<4;i++)counts[i]=0;
  for(i=0;i<160;i++)state[i]=(u8)(i*29+input[8]*11+90);
  for(j=0;j<2;j++){base=j?alternate:vertices;for(i=0;i<16*cap;i++)((u8*)base)[i]=(u8)(i*29+input[8]*11+90);for(i=0;i<cap;i++){s32 x,y,z;u32 flag;coordinates(i,&x,&y,&z);base[i].v.ob[0]=(s16)x;base[i].v.ob[1]=(s16)y;base[i].v.ob[2]=(s16)z;flag=input[3]==1?(i%3==0?0x77:i%3==1?1:0xffff):(input[3]==2&&i?1:0);base[i].v.flag=(u16)flag;}}
  store(state+0x16,input[1],2);*(Gfx**)(state+0x1c)=commands;*(Vtx**)(state+0x28)=vertices;store(state+0x54,input[2],2);store(state+0x84,0x11223344,4);D_800A315C=real(0x4222f983);angleBase=vertices;
  for(i=0;i<256;i++)((u8*)commands)[i]=(u8)(i*29+input[8]*11+90);
  {static const u32 op[5]={1,5,5,5,0xdf},data[5]={0x04000000,0x00140a00,0x00281e14,0x00322814,0};for(i=0;i<5;i++){commands[i].words.w0=0;((u8*)&commands[i])[0]=(u8)op[i];commands[i].words.w1=data[i];}}
  {void(*callback)(u8*)=func_151196D4;callback(state);}
  hashValue=mix(hashValue,calls);hashValue=snapshot(hashValue);if(error||hashValue!=input[10])return 1+row%240;
 }
 return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    rows_text='{'+','.join('{'+','.join(hex(v)+'u'for v in row)+'}'for row in rows)+'}'
    for token,value in(('ROWS',rows_text),('TABLE','{'+','.join(hex(v)+'u'for v in table)+'}'),('POOLS','{'+','.join(hex(v)+'u'for v in pools)+'}'),('PROP_BODY',prop),('ANGLE_BODY',angle),('COS_BODY',cosine),('SIN_BODY',sine),('TARGET_BODY',target)):code=code.replace(token,value)
    return code,len(cases)
def main():
    assert not(O/'native-v18.json').exists();code,count=harness();source=O/'native-harness-v18.c';assert not source.exists();source.write_text(code);runs=[]
    def build_run(source,exe,opt):
        command=native_command(opt)+['-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-Wno-error=maybe-uninitialized',str(source),'-o',str(exe)];q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(exe.name+'-build.log')).write_text(q.stdout+q.stderr)
        assert q.returncode==0,q.stderr[-4000:];warnings=[line for line in q.stderr.splitlines()if'warning:'in line];assert all('vertex_base'in s and'uninitialized'in s for s in warnings),warnings
        q=subprocess.run([str(exe)],cwd=R,capture_output=True);return q.returncode,command,warnings
    for opt in('-O0','-O2','-O3'):
        status,command,warnings=build_run(source,O/('native-v18-'+opt[1:]),opt);assert status==0,(opt,status);runs.append(dict(optimization=opt,cases=count,exit=0,command=command,expected_valid_stream_warning=warnings));print(json.dumps(dict(optimization=opt,cases=count,exit=0)),flush=True)
    changes={'initial-flag':('*(s32 *)(mesh + 0x84) = 1;','*(s32 *)(mesh + 0x84) = 2;'),'threshold':('threshold = 100;','threshold = 101;'),'radius-equality':('threshold < (s32)','threshold <= (s32)'),'group-mask':('((group - 1) & 3)','((group - 1) & 1)'),'late-base-reload':('                cursor = vertices;','')};controls=[]
    for label,(old,new)in changes.items():
        assert old in code,label;bad=code.replace(old,new)
        if label=='late-base-reload':bad=bad.replace('cosine = func_150489B0(inverseAngle);','cosine = func_150489B0(inverseAngle);\n                    cursor = *(Vtx **)(mesh + 0x28);')
        f=O/('native-negative-v18-'+label+'.c');assert not f.exists();f.write_text(bad);status,_,_=build_run(f,f.with_suffix(''),'-O2');assert status>0,(label,status);controls.append(dict(label=label,exit=status))
    result=dict(passed=True,cases_per_optimization=count,native_executions=count*3,runs=runs,SDK32_strict_aliasing_UBSan_LTO=True,target_source_body_unchanged=True,typed_void_callback=True,actual_mesh_propagation_C_body=True,actual_cosine_and_sine_C_bodies=True,legal_shared_backing_for_quadrant_table_views=True,Gfx_opcode_first_byte_constructed_in_host_wire_layout=True,real_angle_source_axis_paths_only=True,non_axis_angle_math_stubs_reject=True,mutable_helper_contracts=True,effective_semantic_negatives=controls,source_installed=False,matching_credit=0)
    (O/'native-v18.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
