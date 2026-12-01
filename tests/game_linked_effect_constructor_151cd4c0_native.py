from tools.experiments import game_linked_effect_constructor_151cd4c0_packet as target_packet
"""SDK32 source check on declared objects; native checks initialized fields only."""
import hashlib,json,subprocess,sys
from tools.tests import game_linked_effect_constructor_151cd4c0_guest as g
from tools.experiments import game_linked_effect_constructor_151cd4c0_compile as r
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
LABEL='complete-effect-first-explicit'
def body():
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(g.O/(LABEL+'-source.c')).read_text();a=text.index('/* Create the linked effect and copy');b=text.index('\n}',a)+2
    return text[a:b]
def fixture():
    rows=['{{%s},{%s},%d,%d,%d}'%(','.join(str(g.signed16(v))for v in c.values),','.join('0x%Xu'%g.u32(v)for v in c.args),c.success,c.alias,c.mutation)for c in g.cases()]
    return '#include <ultra64.h>\n#include "structs.h"\n'+r.DECLARATIONS+'''\nvoid *memcpy(void *,const void *,u32);
typedef char ABI[(sizeof(void*)==4&&sizeof(f32)==4&&sizeof(EffectSource151CD4C0)==10&&sizeof(EffectPayload151CD4C0)==80&&sizeof(EffectRequest151CD4C0)==28)?1:-1];
typedef struct {u8 prefix[0x98];void *payload;u8 gap[4];EffectSource151CD4C0 source;u8 tail[0x40];} NativeObject;
typedef char NativeOffset[__builtin_offsetof(NativeObject,payload)==0x98&&__builtin_offsetof(NativeObject,source)==0xA0?1:-1];
struct NativeCase{s16 values[5];u32 arguments[4],success,alias,mutation;};
static const struct NativeCase cases[]={ROWS};
static const struct NativeCase *current;
static NativeObject object;
static EffectSource151CD4C0 independent,*source;
static EffectPayload151CD4C0 copied;
static u32 calls,error;
f32 D_800AAFB4=0.5f,D_800AAFB8=1.0f,D_800AAFBC=0.1f;
static void rawcopy(void *d,const void*s,u32 n){u8*x=d;const u8*y=s;u32 i;for(i=0;i<n;i++)x[i]=y[i];}
static u32 word(const void*p){u32 v;rawcopy(&v,p,4);return v;}
static u32 fword(f32 f){return word(&f);}
u8 *func_15147A80(void *input,s32 size,s32 entry,s32 active,s32 first,s32 second,s32 resource,s32 value,void*optional,u8 channel,s32 context){
 EffectRequest151CD4C0*q=input;
 if(calls++||size!=80||entry!=28||active!=9||first!=9||second!=9||resource||value||optional||channel!=(u8)current->arguments[2]||(u32)context!=current->arguments[3])error=1;
 if(word(&q->position.unk0)!=fword(current->values[0])||word(&q->position.unk4)!=fword((s32)current->values[1]+current->values[4])||word(&q->position.unk8)!=fword(current->values[2])||q->lifetime!=300||q->parameter!=52||q->kind!=11||q->mode!=7||q->selector!=35||q->zero18)error=2;
 if(current->mutation){source->x=32767;source->y=-32768;D_800AAFB4=100.0f;}
 return current->success?(u8*)&object:NULL;
}
void *memcpy(void*dst,const void*src,u32 n){
 const EffectPayload151CD4C0*p=src;
 if(calls++!=1||dst!=&copied||n!=80)error=3;
 if(word(&p->width0)!=fword(current->values[3]*.125f)||word(&p->width1)!=fword(current->values[3]*.125f)||word(&p->width24)!=fword(current->values[3]*.875f)||word(&p->width28)!=fword(current->values[3]*.0625f)||word(&p->width34)!=fword(current->values[3]*.875f))error=4;
 if(word(&p->x)!=fword(current->values[0])||word(&p->y)!=fword(current->values[1])||word(&p->z)!=fword(current->values[2])||(u32)p->identity!=current->arguments[1]||p->variant!=(u8)current->arguments[0])error=5;
 if(word(&p->zero08)||word(&p->zero0C)||word(&p->zero20)||word(&p->zero2C)||word(&p->zero40)||word(&p->parameter10)!=0x3F000000u||word(&p->parameter14)!=0x3F800000u||word(&p->parameter30)!=0x3DCCCCCDu||word(&p->lower38)!=0xC6800000u||word(&p->lower3C)!=0xC6800000u)error=6;
 rawcopy(dst,src,n);return(void*)0xBAD00BADu;
}
'''.replace('ROWS',',\n'.join(rows))
RUN=r'''
int run(void){u32 i,j;u8*returned;
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  current=&cases[i];calls=error=0;
  for(j=0;j<sizeof(object);j++)((u8*)&object)[j]=(u8)(j*17+93);
  object.payload=&copied;
  source=current->alias?&object.source:&independent;
  source->x=current->values[0];source->y=current->values[1];source->z=current->values[2];source->width=current->values[3];source->height=current->values[4];
  D_800AAFB4=.5f;
  returned=func_151CD4C0((u8*)source,(u8)current->arguments[0],(s32)current->arguments[1],(u8)current->arguments[2],(s32)current->arguments[3]);
  if(error)return error;
  if(calls!=(current->success?2u:1u)||returned!=(current->success?(u8*)&object:NULL))return 7;
 }
 return 0;
}
'''
def main():
    target_packet.prepare()
    selected=body();header=fixture();results=[]
    variants=[('selected-O0',selected,'-O0',True),('selected-O2',selected,'-O2',True),('selected-O3',selected,'-O3',True)]
    for name,old,new in [('wrong-duplicate-width','payload.width34 = payload.width24;','payload.width34 = 0.0f;'),('wrong-selector','request.selector = 35;','request.selector = 34;'),('wrong-byte','payload.variant = variant;','payload.variant = 0;'),('wrong-context','NULL, channel, context);','NULL, channel, 0);')]:
        assert selected.count(old)==1;variants.append((name,selected.replace(old,new),'-O2',False))
    for name,text,opt,valid in variants:
        src=g.O/('replay-native-'+name+'.c');exe=src.with_suffix('');src.write_text(header+'\n'+text+'\n'+RUN+'\n'+START)
        command=native_command(opt)+['-fstrict-aliasing','-fno-inline','-fno-builtin','-Wno-unused-variable','-o',str(exe),str(src)]
        p=subprocess.run(command,cwd=g.R,capture_output=True,text=True);(g.O/('replay-native-'+name+'.compile.log')).write_text(p.stdout+p.stderr)
        assert p.returncode==0 and not(p.stdout or p.stderr),(name,p.stderr)
        q=subprocess.run([str(exe)],cwd=g.R,capture_output=True);assert(q.returncode==0)==valid,(name,q.returncode,q.stderr)
        results.append(dict(name=name,optimization=opt,exit=q.returncode,valid=valid))
    q=dict(cases_per_profile=sum(1 for _ in g.cases()),profiles=3,executions=3*sum(1 for _ in g.cases()),SDK32_declared_objects=True,strict_aliasing_no_inline_UBSan_traps=True,actual_body_SHA256=hashlib.sha256(selected.encode()).hexdigest(),initialized_request_payload_and_ABI_qualified=True,unwritten_bytes_private_addresses_and_hardware_state_not_claimed=True,effective_source_controls=4,results=results,source_installed=target_packet.installed(),matching_credit=0)
    (g.O/'replay-native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
