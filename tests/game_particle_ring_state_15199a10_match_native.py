"""SDK32 source, real typed providers/parent, mutable contracts and strict FP."""
from tools.tests.game_particle_ring_state_15199a10_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import re
def cases():return[c for c in corpus()if not c.alias]+list(connected_cases())
def definition(text,name):
    m=re.search(r'(?m)^[A-Za-z_]\w*(?:\s*\*+\s*|\s+)'+name+r'\([^;{}]*\)\s*\{',text);assert m,name
    opening=text.index('{',m.start());depth=0
    for at in range(opening,len(text)):
        if text[at]=='{':depth+=1
        elif text[at]=='}':
            depth-=1
            if not depth:return text[m.start():at+1]
    raise AssertionError(name)
def fields():
    out=[]
    def add(region,offset,size,pointer=0):out.append((region,offset,size,pointer))
    add(0,0x1e,2)
    for i in range(3):add(0,0x54+4*i,4)
    for p in(0x94,0x98):add(0,p,4,1)
    for r in(1,6):
        add(r,0,4,1)
        for p in(0x20,0x30):add(r,p,4)
        add(r,0x130,2);add(r,0x148,4,1);add(r,0x158,4);add(r,0x15c,4)
    for r in(2,7):
        for i in range(8):
            for p in range(0,28,4):add(r,40*i+p,4)
    add(3,0x84,2);add(4,0x14,4,1)
    for p in(14,16,18):add(5,p,2)
    add(8,0,4);return sorted(out)
FIELDS=fields()
def signature(m,c,calls,value):
    vals=[];field={(r,p):(n,ptr)for r,p,n,ptr in FIELDS}
    for r,(base,size)in enumerate(REGIONS):
        p=0
        while p<size:
            if(r,p)in field:n,ptr=field[r,p];vals.append(read(m,base+p,n));p+=n
            else:vals.append(m[base+p]);p+=1
    vals +=[read(m,TIME),read(m,TIMER),0 if c.parent else value]
    calls=[(t,a)for t,a in calls if t!=ENTRY];vals.append(len(calls))
    for t,a in calls:vals +=[t,len(a),*a]
    h=2166136261
    for v in vals:h=U((h^v)*16777619)
    return h
def harness():
    text=(O/'selected-source-v17.c').read_text();target=text[text.index('typedef struct {\n    f32 x, y, z;\n} KinematicVector;'):text.index('\ns32 func_15199C34')]
    alias='typedef struct { f32 x, y, z; u8 opaque[28]; } SoundPoint40;\n'+text[text.index('typedef struct PointSoundOwner {'):text.index('\nvoid func_1000F91C(',text.index('typedef struct PointSoundOwner {'))]
    step=definition(text,'func_1519BE1C').replace('func_1519BE1C','realStep')
    initial=definition(text,'func_1519C910').replace('func_1519C910','realInitial')
    final=definition(text,'func_1519BFBC').replace('func_1519BFBC','realFinal')
    parent=definition((B/'conker/src/game/generated_174BF0.c').read_text(),'func_15147740')
    rows=[]
    for c in cases():
        m,calls,value=reference(fixture(c),c);rows.append([U(v)for v in c.__dict__.values()]+[signature(m,c,calls,value)])
    code=r'''#include <ultra64.h>
TYPES
extern f32 D_800BE9A4;
extern s32 D_800BE9E4;
extern s32 (*D_8008A200[])(u8 *);
extern s32 (*D_8008A23C[])(u8 *);
extern s32 (*D_8008A284[])(u8 *);
void func_1516972C(u8 *);
void func_1000F91C(u16,u16,s16,u8,s32,s16,s16,s16,s16,s16);
TARGET
STEP
INITIAL
FINAL
PARENT
f32 D_800BE9A4;
s32 D_800BE9E4;
s32 (*D_8008F8C4[1])(u8 *);
void (*D_8008F8BC[1])(PointSoundOwner *);
s32 (*D_8008A200[15])(u8 *);
s32 (*D_8008A23C[18])(u8 *);
s32 (*D_8008A284[8])(u8 *);
typedef char Pointer32[sizeof(void*)==4?1:-1];
typedef char VectorSize[sizeof(KinematicVector)==12?1:-1];
typedef char PointSize[sizeof(RingPoint15199A10)==40?1:-1];
typedef char StatePointOffset[__builtin_offsetof(PointSoundOwner,points)==0x94?1:-1];
typedef char StateAudioOffset[__builtin_offsetof(PointSoundOwner,audio)==0x98?1:-1];
static u8 *region[9];
static const u32 logical_base[9]={0x60000,0x70000,0x80000,0x90000,0xa0000,0xb0000,0xc0000,0xd0000,0xe0000};
static const u32 length[9]={0xa0,0x160,320,0x90,0x20,0x20,0x160,320,4};
static const u32 *input;
static u32 logwords[256],logsize,callcount,steps,error;
static u32 word(f32 x){union {f32 f;u32 u;} b;b.f=x;return b.u;}
static u32 load(const void *p,u32 n){const u8 *s=p;u32 i,v=0;for(i=0;i<n;i++)v|=(u32)s[i]<<(8*i);return v;}
static void store(void *p,u32 v,u32 n){u8 *d=p;u32 i;for(i=0;i<n;i++)d[i]=(v>>(8*i))&255;}
static void fp(void *p,f32 x){store(p,word(x),4);}
static u32 norm(u32 x){
    u32 i,b;if(!x)return 0;
    for(i=0;i<9;i++){b=(u32)region[i];if(x>=b && x<b+length[i])return logical_base[i]+x-b;}
    error=1;return 0xdeadbeefu;
}
static void record(u32 target,const u32 *a,u32 n,u32 pointerMask){
    u32 i;if(logsize+2+n>256){error=1;return;}callcount++;logwords[logsize++]=target;logwords[logsize++]=n;
    for(i=0;i<n;i++)logwords[logsize++]=(pointerMask&(1u<<i))?norm(a[i]):a[i];
}
static void effect(u32 target){
    if(input[12])return;
    if(target==0x11001000){
        store(region[8],0x12340000u|input[14],4);
        if(input[9]==1){store(region[0]+0x98,(u32)region[6],4);store(region[0]+0x94,(u32)region[7],4);region[0][0x2d]=0;region[0][0x2e]=255;region[0][0x2c]=2;}
        if(input[9]==5){region[0][0x25]=2;region[0][0x2d]=1;region[0][0x2e]=0;region[0][0x2c]=3;}
    }
    if(target==0x1519be1c && steps==1){
        if(input[9]==2)region[0][0x2d]=(input[1]+1)%input[0];
        if(input[9]==3){fp(region[1]+0x20,1.5f);fp(region[1]+0x30,-2.5f);D_800BE9A4=0.25f;}
        if(input[9]==6){region[0][0x2c]=255;region[1][0x150]^=0x11;}
    }
    if(target==0x11002000){
        store(region[8],0x56780000u|input[14],4);
        if(input[9]==4){region[0][0x2c]=0;region[0][0x2d]=0;region[1][0x150]|=0x11;store(region[0]+0x98,(u32)region[6],4);store(region[0]+0x94,(u32)region[7],4);}
    }
}
__attribute__((noinline)) void func_1519BE1C(KinematicVector *p,KinematicVector *v,f32 acc,f32 dt){
    u32 args[4]={(u32)p,(u32)v,word(acc),word(dt)};record(0x1519be1c,args,4,3);steps++;realStep(p,v,acc,dt);effect(0x1519be1c);
}
static s32 initialModel(u8 *p){u32 args[1]={(u32)p};record(0x11001000,args,1,1);effect(0x11001000);return input[5]==0?0:input[5]==2?-1:1;}
static s32 initialOriginal(u8 *p){u32 args[1]={(u32)p};record(0x1519c910,args,1,1);return realInitial(p);}
static void finalModel(PointSoundOwner *p){u32 args[1]={(u32)p};record(0x11002000,args,1,1);effect(0x11002000);}
static void finalOriginal(PointSoundOwner *p){u32 args[1]={(u32)p};record(0x1519bfbc,args,1,1);realFinal(p);}
void func_1000F91C(u16 a,u16 b,s16 c,u8 d,s32 e,s16 x,s16 y,s16 z,s16 f,s16 g){
    u32 args[10]={a,b,(s32)c,d,e,(s32)x,(s32)y,(s32)z,(s32)f,(s32)g};record(0x1000f91c,args,10,0);store(region[8],0xab000000u|a,4);
}
void func_1516972C(u8 *p){u32 args[1]={(u32)p};record(0x1516972c,args,1,1);store(region[8],0xfa000000u|input[14],4);}
static s32 badCallback(u8 *p){error=1;return 0;}
typedef struct {u32 region,offset,size,pointer;} Field;
static const Field fields[]=FIELDS;
static u32 mix(u32 h,u32 v){return(h^v)*16777619u;}
static u32 checksum(u32 answer){
    u32 h=2166136261u,r,p,k=0,v,i;
    for(r=0;r<9;r++)for(p=0;p<length[r];){
        if(k<sizeof(fields)/sizeof(fields[0]) && fields[k].region==r && fields[k].offset==p){v=load(region[r]+p,fields[k].size);if(fields[k].pointer)v=norm(v);h=mix(h,v);p+=fields[k].size;k++;}
        else{h=mix(h,region[r][p]);p++;}
    }
    h=mix(h,word(D_800BE9A4));h=mix(h,D_800BE9E4);h=mix(h,answer);h=mix(h,callcount);
    for(i=0;i<logsize;i++)h=mix(h,logwords[i]);return h;
}
static const u32 rows[][16]=ROWS;
static u32 run(void){
    u32 mmapargs[6]={0,0x4000,3,0x22,0xffffffffu,0},mapped,n,r,i,j,v,k,id,answer,seed;u8 *p;
    __asm__ volatile("int $0x80":"=a"(mapped):"0"(90),"b"(mmapargs):"memory");if(mapped>=0xfffff001u || !mapped)return 253;
    for(r=0;r<9;r++)region[r]=(u8*)mapped+1024*r;
    D_8008A200[12]=func_15199A10;
    for(i=0;i<15;i++)if(i!=12)D_8008A200[i]=badCallback;
    for(i=0;i<18;i++)D_8008A23C[i]=badCallback;
    for(i=0;i<8;i++)D_8008A284[i]=badCallback;
    for(n=0;n<sizeof(rows)/sizeof(rows[0]);n++){
        input=rows[n];seed=input[14];logsize=callcount=steps=error=0;
        for(r=0;r<9;r++)for(i=0;i<length[r];i++)region[r][i]=(i*29+seed*11+90)&255;
        for(k=0;k<sizeof(fields)/sizeof(fields[0]);k++){v=0;for(j=0;j<fields[k].size;j++)v=(v<<8)|(((fields[k].offset+j)*29+seed*11+90)&255);store(region[fields[k].region]+fields[k].offset,v,fields[k].size);}
        p=region[0];store(p+0x1e,input[4],2);p[0x24]=255;p[0x25]=input[0];p[0x2c]=input[3];p[0x2d]=input[1];p[0x2e]=input[2];p[0x2f]=12;p[0x30]=0;store(p+0x94,(u32)region[2],4);store(p+0x98,(u32)region[1],4);
        id=(0x8001u+seed*31)&65535;store(region[3]+0x84,id,2);
        for(r=1;r<=6;r+=5){
            p=region[r];store(p,(u32)region[3],4);fp(p+0x20,seed%3==0?0.0f:seed%3==1?-9.8f:3.1415927f);fp(p+0x30,((s32)(seed%5)-2)*0.375f);
            p[0x38]=input[6];p[0x48]=(s32)input[5]<0?255:0;p[0x150]=seed%4==0?0:seed%4==1?1:seed%4==2?16:255;
            store(p+0x130,input[8]?0x1234:0,2);store(p+0x148,input[7]?(u32)region[4]:0,4);store(p+0x158,input[5]==1?id:id+1,4);store(p+0x15c,input[5]==2?id:id+2,4);
        }
        store(region[4]+0x14,(u32)region[5],4);
        for(r=2;r<=7;r+=5)for(i=0;i<8;i++){
            for(j=0;j<3;j++)fp(region[r]+40*i+4*j,((s32)(seed*3%37)-16)+(s32)i*4+j*0.125f);
            for(j=0;j<3;j++)fp(region[r]+40*i+12+4*j,((s32)(seed%7)-3)+i*0.25f-j*0.125f);
            fp(region[r]+40*i+24,((s32)(seed%11)-5)+i*0.5f);
        }
        D_800BE9A4=seed%5==0?0.0f:seed%5==1?0.125f:seed%5==2?-0.5f:seed%5==3?1.0f:4.0f;D_800BE9E4=1;store(region[8],0x13579bdfu,4);
        D_8008F8C4[0]=input[12]?initialOriginal:initialModel;D_8008F8BC[0]=input[12]?finalOriginal:finalModel;
        if(input[11]){func_15147740(region[0]);answer=0;}else answer=func_15199A10(region[0]);
        if(error || checksum(answer)!=input[15])return 1+n%250;
    }
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    for name,value in(('TYPES',alias),('TARGET',target),('STEP',step),('INITIAL',initial),('FINAL',final),('PARENT',parent)):
        code=code.replace(name,value)
    code=code.replace('FIELDS','{'+','.join('{'+','.join(str(v)+'u'for v in row)+'}'for row in FIELDS)+'}')
    code=code.replace('ROWS','{'+','.join('{'+','.join(str(v)+'u'for v in row)+'}'for row in rows)+'}')
    return code
def main():
    assert not(O/'native-v18.json').exists();source=O/'native-harness-v18.c';assert not source.exists();code=harness();source.write_text(code);runs=[]
    for opt in('-O0','-O2','-O3'):
        exe=O/('native-v18-'+opt[1:]);command=native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(source),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(exe.name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-4000:]
        q=subprocess.run([str(exe)],cwd=R,capture_output=True);assert q.returncode==0,(opt,q.returncode,q.stderr)
        row=dict(optimization=opt,cases=len(cases()),exit0=True,command=command);runs.append(row);print(json.dumps({k:v for k,v in row.items()if k!='command'}),flush=True)
    mutations={'initial-flag-clear':('descriptor[0x150] &= ~0x10','descriptor[0x150] &= ~0x20'),'ring-wrap':('cursor = state[0x25] - 1','cursor = state[0x25]'),'rate-update':('point->value18 +=','point->value18 -='),'attachment-gate':('state + 0x2C) >= 2','state + 0x2C) > 2'),'head-output-snapshot':('= points[*(s8 *)(state + 0x2D)].position','= (*(RingPoint15199A10 **)(state + 0x94))[*(s8 *)(state + 0x2D)].position')};controls=[]
    # The current source names the old value18 field width.
    if 'point->width +=' in code:
        mutations['rate-update'] = ('point->width +=', 'point->width -=')
    for label,(old,new)in mutations.items():
        assert old in code;src=O/('native-negative-v18-'+label+'.c');assert not src.exists();src.write_text(code.replace(old,new));exe=src.with_suffix('');command=native_command('-O2')+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(src),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr[-3000:];q=subprocess.run([str(exe)],cwd=R,capture_output=True);assert q.returncode!=0,('Ineffective control',label);controls.append(dict(label=label,returncode=q.returncode))
    result=dict(passed=True,cases_per_optimization=len(cases()),executions=3*len(cases()),runs=runs,SDK32=True,strict_aliasing_UBSan_and_LTO_types=True,original_C_parent_and_three_actual_C_provider_bodies=True,typed_observing_adapters=True,source_body_unchanged=True,guest_only_aliases_excluded=True,audio_and_release_services_opaque=True,effective_semantic_controls=controls,source_installed=False,matching_credit=0)
    (O/'native-v18.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
