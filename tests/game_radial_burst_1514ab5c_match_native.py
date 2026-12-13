"""SDK32 separate-TU burst ABI, defined descriptor bytes and source controls."""
from tools.tests.game_radial_burst_1514ab5c_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START
HEADER=r'''#include <ultra64.h>
typedef struct {
 f32 x,y,z;f32 velocityX,accelerationX,velocityZ,accelerationY,accelerationZ;
 s16 resource0,resource1,lifetime;u8 red,green,blue,alpha;s16 flags;
 u8 shade,secondaryAlpha,option,variant;u32 extra;u8 category,retainedPadding[3];
 f32 rate,retainedPhase,coefficient0,coefficient1;
} RadialBurstParams1514AB5C;
typedef char layout[(sizeof(void*)==4&&sizeof(s16)==2&&sizeof(f32)==4&&sizeof(RadialBurstParams1514AB5C)==72&&__builtin_offsetof(RadialBurstParams1514AB5C,variant)==0x2F&&__builtin_offsetof(RadialBurstParams1514AB5C,coefficient0)==0x40&&__builtin_offsetof(RadialBurstParams1514AB5C,lifetime)==0x24)?1:-1];
typedef union{u32 bits;f32 value;} FloatBits;
static inline u32 word(f32 f){FloatBits a;a.value=f;return a.bits;}
static inline f32 number(u32 v){FloatBits a;a.bits=v;return a.value;}
typedef struct{u32 target,n,args[6],answer;u8 packet[72];} Step;
typedef struct{u32 values[8],count,minimum,range,variant,mode,start,steps;} Row;
extern const Step steps[];extern const Row rows[];extern const u32 rowCount;
extern u32 rowIndex,stepIndex,createIndex;
void func_1514AB5C(f32,f32,f32,f32,s16,f32,f32,f32,f32,s16,s16,u8);
s32 func_150ADA20(void);f32 func_150ADA68(void);f32 func_151423D8(u8);
void*func_15149550(void*,s32,s32,s32,u8,s32);
typedef void(*Burst)(f32,f32,f32,f32,s16,f32,f32,f32,f32,s16,s16,u8);
__attribute__((noreturn)) void fail(void);
'''
PROVIDERS=r'''#include "native-v14.h"
static const Step*call(u32 target,u32 n,const u32*a){u32 i;const Row*r=&rows[rowIndex];if(stepIndex>=r->steps)fail();const Step*s=&steps[r->start+stepIndex++];if(s->target!=target||s->n!=n)fail();for(i=0;i<n;i++)if(a[i]!=s->args[i])fail();return s;}
s32 func_150ADA20(void){return(s32)call(0x150ADA20,0,0)->answer;}
f32 func_150ADA68(void){return number(call(0x150ADA68,0,0)->answer);}
f32 func_151423D8(u8 angle){u32 a[1]={angle};return number(call(0x151423D8,1,a)->answer);}
void*func_15149550(void*value,s32 kind,s32 a2,s32 a3,u8 opacity,s32 group){
 u32 a[6]={0,(u32)kind,(u32)a2,(u32)a3,opacity,(u32)group},i;const Step*s=call(0x15149550,6,a);
 RadialBurstParams1514AB5C*p=value;u8*b=value;
 for(i=0;i<72;i++)if(!(i>=0x35&&i<=0x37)&&!(i>=0x3C&&i<=0x3F)&&b[i]!=s->packet[i])fail();
 ++createIndex;if(rows[rowIndex].mode){p->y=90.f+(f32)createIndex;p->variant^=0x55;p->coefficient0=.125f*(f32)createIndex;p->resource0=(s16)(0x1234+createIndex);for(i=0;i<72;i++)if((i>=0x35&&i<=0x37)||(i>=0x3C&&i<=0x3F))b[i]=(u8)(createIndex*13+i);}
 return(void*)s->answer;
}
'''
DRIVER=r'''#include "native-v14.h"
u32 rowIndex,stepIndex,createIndex;
__attribute__((noreturn)) void fail(void){__asm__ volatile("int $0x80"::"a"(1),"b"(1));__builtin_unreachable();}
static Burst volatile callback=func_1514AB5C;
static int run(void){u32 route;for(rowIndex=0;rowIndex<rowCount;rowIndex++)for(route=0;route<2;route++){
 const Row*r=&rows[rowIndex];stepIndex=createIndex=0;
 Burst call=route?callback:func_1514AB5C;
 call(number(r->values[0]),number(r->values[1]),number(r->values[2]),number(r->values[3]),(s16)r->count,number(r->values[4]),number(r->values[5]),number(r->values[6]),number(r->values[7]),(s16)r->minimum,(s16)r->range,(u8)r->variant);
 if(stepIndex!=r->steps)return 2;
 }return 0;}
'''
def vectors():
    corpus=[Case(count=n,lifetime_range=r,minimum=m,mode=mode,variant=v)for n,r,m,mode,v in itertools.product((-32768,-1,0,1,3),(0,16,-2),(-32768,32767),(0,1),(0,128,255))]
    corpus +=[Case(variant=v,count=2,mode=v&1,seed=0x80000000)for v in range(256)]
    steps=[];rows=[]
    scalar=[(i,4)for i in range(0,32,4)]+[(32,2),(34,2),(36,2),(42,2),(48,4)]+[(i,4)for i in range(56,72,4)]
    for c in corpus:
        machine=check(streams()[1],c);_,calls,packets,_,_=reference(machine.initial,c);start=len(steps);counters={};pi=0
        for t,args in calls:
            counters[t]=counters.get(t,0)+1;answer=reply(c,t,counters[t],args);packet=bytearray(72)
            if t==CREATE:
                packet[:]=packets[pi];pi+=1
                for at,n in scalar:packet[at:at+n]=packet[at:at+n][::-1]
                args=(0,*args[1:])
            steps.append((t,len(args),list(args)+[0]*(6-len(args)),answer,packet))
        rows.append((c,start,len(calls)))
    arr=lambda xs:'{'+','.join('0x%Xu'%u32(x)for x in xs)+'}'
    code='#include "native-v14.h"\nconst Step steps[]={'+','.join('{0x%Xu,%du,%s,0x%Xu,%s}'%(t,n,arr(a),answer,arr(p))for t,n,a,answer,p in steps)+'};\n'
    code+='const Row rows[]={'+','.join('{%s,0x%Xu,0x%Xu,0x%Xu,0x%Xu,%du,%du,%du}'%(arr(c.values),u32(c.count),u32(c.minimum),u32(c.lifetime_range),c.variant,c.mode,start,n)for c,start,n in rows)+'};\nconst u32 rowCount=%du;\n'%len(corpus)
    (O/'native-vectors-v14.c').write_text(code);return len(corpus)

def main():
    dest=O/'native-v14.json';assert not dest.exists();count=vectors()
    whole=(O/'selected-v11.c').read_text();a,b=function_span(whole,FN);body=whole[a:b]
    for name,code in{'native-v14.h':HEADER,'native-providers-v14.c':PROVIDERS,'native-driver-v14.c':DRIVER+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)')}.items():p=O/name;assert not p.exists();p.write_text(code)
    controls={'count-gate':body.replace('count > 0','count >= 0'),'quarter-phase':body.replace('angle - 64','angle - 63'),'position-Z':body.replace('+ coordinateZ','+ y'),'resource':body.replace('0x6231','0x6232'),'lifetime':body.replace('lifetimeRange + 1','lifetimeRange + 2'),'scale':body.replace('22.6f','22.5f'),'variant':body.replace('params.variant = variant','params.variant = 1'),'opacity':body.replace('&params, 10, 0, 0, 255, 1','&params, 10, 0, 0, 254, 1')}
    profiles={};effective=[]
    for name,code,opt,lto in [('O0',body,'-O0',False),('O2-LTO',body,'-O2',True),('O3-LTO',body,'-O3',True)]+[(n,v,'-O2',True)for n,v in controls.items()]:
        p=O/('native-body-v14-'+name+'.c');exe=p.with_suffix('.exe');assert not p.exists();p.write_text('#include "native-v14.h"\n'+code+'\n')
        cmd=native_command(opt)+['-fstrict-aliasing','-Werror=lto-type-mismatch']+(['-flto']if lto else[])+[str(p),str(O/'native-providers-v14.c'),str(O/'native-driver-v14.c'),str(O/'native-vectors-v14.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/('native-compile-v14-'+name+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(name,q.stdout+q.stderr)
        q=subprocess.run([str(exe)],capture_output=True,text=True,timeout=30);assert not(q.stdout or q.stderr)
        if name in controls:assert code!=body and q.returncode!=0,name;effective.append(name)
        else:assert q.returncode==0,(name,q.returncode);profiles[name]=dict(vectors=count,calls=count*2,separate_TUs=4)
        print(json.dumps(dict(profile_or_control=name,exit=q.returncode)),flush=True)
    row=dict(passed=True,vectors=count,total_calls=count*6,profiles=profiles,effective_source_controls=effective,SDK32_descriptor_layout_and_twelve_argument_API=True,defined_descriptor_bytes_compared=65,unwritten_bytes_not_read_natively=7,provider_descriptor_mutations_persist=True,strict_aliases_UBSan_and_fatal_LTO_type_checks=True,original_guest_cross_checked_vectors=True,vectors_SHA256=sha(O/'native-vectors-v14.c'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
