"""Compile SDK32 resampling and its real typed caller at O0/O2/O3."""
from tools.tests.game_framebuffer_resampler_150ce450_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
def signature(m,c,calls):
    vals=[read(m,STRIDE),m[RECORD+14]]
    for i in list(range(0x10))+[0x14,0x15,0x16,0x17]+list(range(0x28,0x30)):vals.append(m[DATA+i])
    vals +=[read(m,DATA+i)for i in(0x10,0x18,0x1c,0x20,0x24)]
    vals +=[read(m,DATA+0x30+2*i,2)for i in range(1120)]
    vals +=[read(m,PIXELS+2*i,2)for i in range(512)]
    copies=[a for t,a in calls if t==COPY];vals.append(len(copies))
    for a in copies:vals +=[U(a[0]-framebuffer(c)),U(a[1]-framebuffer(c)),a[2]]
    h=2166136261
    for v in vals:h=U((h^v)*16777619)
    return h
def cases():return[c for c in corpus()if 0<=c.x0<640 and 0<=c.x1<640 and 0<=c.y0<480 and 0<=c.y1<480]
def harness():
    source=(O/'operand-v5-byte-addresses.c').read_text();body=source[source.index('typedef struct {\n    u8 retained00[0x10];'):source.index('\n/* Retarget an embedded owner reference')]
    prior=(B/'conker/src/game/generated_18D250.c').read_text();a=prior.index('typedef struct FrameEffectNode1515FDA0');b=prior.index('/* Run both framebuffer effect lists',a);types=prior[a:b]
    a=prior.index('void func_1515FDA0(');b=prior.index('\nvoid *func_1515FF74',a);caller=prior[a:b]
    rows=[]
    for c in cases():
        m,events=reference(fixture(c),c);rows.append([U(v)for v in c.__dict__.values()]+[signature(m,c,events)])
    h=r'''#include <ultra64.h>
#include <string.h>
TYPES
BODY
CALLER
s32 D_800BE620;
FrameEffectList1515FDA0 D_800DCF20[2];
s8 D_800DD190;
void *D_800DD198[16];
u8 D_800C35EA;
void (*D_8008B0D8[3])(FrameEffectNode1515FDA0 *,void *);
s32 func_15181CC8(s32 x){return x==0;}
s32 func_1517EF00(s32 x){return x;}
static struct {
    FrameEffectNode1515FDA0 header;
    u8 gap14[4];
    FrameRemapPayload150CE450 payload;
} object;
static u16 pixels[512];
static u16 *active;
static u32 calls[64],callCount,error;
static const u32 *input;
typedef char Pointer32[sizeof(void*)==4?1:-1];
typedef char PayloadSize[sizeof(FrameRemapPayload150CE450)==0x8f0?1:-1];
typedef char PayloadOffset[__builtin_offsetof(__typeof__(object),payload)==24?1:-1];
typedef char XOffset[__builtin_offsetof(FrameRemapPayload150CE450,sourceX)==0x30?1:-1];
typedef char YOffset[__builtin_offsetof(FrameRemapPayload150CE450,sourceY)==0x530?1:-1];
void *memcpy(void *destination,const void *source,size_t n){
    u8 *d=destination;const u8 *s=source;u32 i;
    if(n>16 || callCount>=16 || d+n>s){error=1;return destination;}
    calls[callCount*3]=(u32)d-(u32)active;calls[callCount*3+1]=(u32)s-(u32)active;calls[callCount*3+2]=n;callCount++;
    for(i=0;i<n;i++)d[i]=s[i];
    if(callCount==1 && input[10]==1)object.payload.firstY=((u32)d-(u32)active)/(2*D_800BE620);
    if(callCount==1 && input[10]==2)D_800BE620=D_800BE620==16?8:16;
    return destination;
}
static u32 mix(u32 h,u32 v){return(h^v)*16777619u;}
static u32 checksum(void){
    u32 h=2166136261u,i;u8 *p=(u8*)&object.payload;
    h=mix(h,D_800BE620);h=mix(h,object.header.flags);
    for(i=0;i<0x10;i++)h=mix(h,p[i]);
    for(i=0x14;i<0x18;i++)h=mix(h,p[i]);
    for(i=0x28;i<0x30;i++)h=mix(h,p[i]);
    h=mix(h,object.payload.step);h=mix(h,object.payload.firstX);h=mix(h,object.payload.firstY);h=mix(h,object.payload.lastX);h=mix(h,object.payload.lastY);
    for(i=0;i<640;i++)h=mix(h,(u16)object.payload.sourceX[i]);
    for(i=0;i<480;i++)h=mix(h,(u16)object.payload.sourceY[i]);
    for(i=0;i<512;i++)h=mix(h,pixels[i]);
    h=mix(h,callCount);for(i=0;i<3*callCount;i++)h=mix(h,calls[i]);return h;
}
static const u32 rows[][14]=ROWS;
static u32 run(void){
    u32 n,i,seed;u8 *p;
    D_8008B0D8[0]=func_150CE450;
    for(n=0;n<sizeof(rows)/sizeof(rows[0]);n++){
        input=rows[n];seed=input[12];p=(u8*)&object;
        for(i=0;i<sizeof(object);i++)p[i]=(i*29+seed*7+90)&255;
        p=(u8*)&object.payload;for(i=0;i<sizeof(object.payload);i++)p[i]=((i+24)*29+seed*7+90)&255;
        object.header.next=0;object.header.flags=input[9];object.header.callbackIndex=0;
        object.payload.firstX=(s32)input[0];object.payload.lastX=(s32)input[1];object.payload.firstY=(s32)input[2];object.payload.lastY=(s32)input[3];object.payload.step=input[4];object.payload.enabled=input[5];
        for(i=0;i<640;i++)object.payload.sourceX[i]=(s16)(seed*31+i*7);
        for(i=0;i<480;i++)object.payload.sourceY[i]=(s16)(seed*31+(i+640)*7);
        for(i=0;i<512;i++)pixels[i]=(seed*4099+i*113)&65535;
        D_800BE620=input[6];active=input[7]?(u16*)object.payload.sourceX:pixels;callCount=0;error=0;
        D_800DCF20[0].head=&object.header;D_800DCF20[1].head=0;D_800DD190=0;D_800C35EA=0;for(i=0;i<16;i++)D_800DD198[i]=0;
        if(input[8])func_1515FDA0(active);else func_150CE450(&object.header,active);
        if(error || checksum()!=input[13])return 1+(n%250);
    }
    return 0;
}
void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    return h.replace('TYPES',types).replace('BODY',body).replace('CALLER',caller).replace('ROWS','{'+','.join('{'+','.join(str(v)+'u'for v in row)+'}'for row in rows)+'}')
def main():
    assert not(O/'native-v7.json').exists();code=harness();source=O/'native-harness-v7.c';assert not source.exists();source.write_text(code);runs=[]
    for opt in('-O0','-O2','-O3'):
        exe=O/('native-v7-'+opt[1:]);command=native_command(opt)+['-fstrict-aliasing',str(source),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(exe.name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:]
        q=subprocess.run([str(exe)],cwd=R,capture_output=True);assert q.returncode==0,(opt,q.returncode,q.stderr)
        runs.append(dict(optimization=opt,cases=len(cases()),exit0=True,command=command));print(json.dumps(runs[-1]),flush=True)
    mutations={'fixed-point-threshold':('fraction >= 0x10000','fraction > 0x10000'),'source-index-update':('sample = index;','sample = index + 1;'),'enabled-bit':('payload->enabled & 1','payload->enabled & 2'),'row-reuse':('yMap[row + 1] == yMap[row]','yMap[row + 1] != yMap[row]')}
    controls=[]
    for label,(old,new)in mutations.items():
        assert old in code;src=O/('native-negative-v7-'+label+'.c');src.write_text(code.replace(old,new));exe=src.with_suffix('');command=native_command('-O2')+['-fstrict-aliasing',str(src),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr[-3000:];q=subprocess.run([str(exe)],cwd=R,capture_output=True);assert q.returncode!=0,('Ineffective control',label);controls.append(label)
    result=dict(passed=True,cases_per_optimization=len(cases()),native_executions=3*len(cases()),runs=runs,SDK_32bit=True,strict_aliasing_and_UBSan=True,original_C_caller_and_compatible_callback_type=True,effective_controls=controls,source_installed=False,matching_credit=0)
    (O/'native-v7.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
