"""Run actual selected C on SDK32 objects against original-ISA-checked rows."""
from dataclasses import asdict
import hashlib,itertools,json,resource,subprocess
from tools.experiments import game_path_effect_samples_1519cdb0_compile as r
from tools.experiments import game_path_effect_samples_1519cdb0_packet as target_packet
from tools.tests import game_path_effect_samples_1519cdb0_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
HEADER=r'''#include <ultra64.h>
#include "structs.h"
#include <string.h>
void *memcpy(void *d,const void *s,size_t n){u8 *out=d;const u8 *in=s;size_t i;for(i=0;i<n;i++)out[i]=in[i];return d;}
struct127 D_800CC2D0[26];
typedef struct {u8 pad00[16];f32 position[3];u8 pad1C[9];u8 count25;u8 pad26[6];s8 count,stop,head;u8 pad2F[0x65];u8 *records,*context;u8 pad9C[4];} Actor;
typedef struct {u8 *owner;u8 pad04[0x148];f32 step;u8 pad150[0x30];} Context;
typedef struct {f32 position[3];u8 pad0C[16];f32 length;u8 pad20[8];} Record;
typedef char ABI[(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(struct127)==812&&sizeof(Actor)==160&&sizeof(Context)==0x180&&sizeof(Record)==40&&__builtin_offsetof(Actor,context)==0x98&&__builtin_offsetof(Context,step)==0x14C&&__builtin_offsetof(Record,length)==0x1C)?1:-1];
typedef struct {u32 a[8];} Call;
typedef struct {s32 count,head,stop;u32 scale,step; s32 effect;u32 mutation,seed,calls;Call call[8];} Row;
static Actor actor,wanted;
static Context context,wantedContext;
static Record records[8],wantedRecords[8];
static struct127 wantedTable[26];
static const Row *item;
static u32 error,ordinal,mark;
static u32 word(f32 f){u32 n;__builtin_memcpy(&n,&f,4);return n;}
static f32 floating(u32 n){f32 f;__builtin_memcpy(&f,&n,4);return f;}
static void put16(u8 *p,u16 v){__builtin_memcpy(p,&v,2);}
s32 func_1505D1C4(f32 x,f32 y,f32 z,s32 effect,s32 ownerIndex,u16 ownerId,s32 a6,s32 a7){
 u32 a[8]={word(x),word(y),word(z),(u32)effect,(u32)ownerIndex,ownerId,(u32)a6,(u32)a7};u32 i;
 if(ordinal>=item->calls){error=1;return 0;}
 for(i=0;i<8;i++)if(a[i]!=item->call[ordinal].a[i])error=2;
 mark=ordinal+1;
 if(item->mutation&1){actor.records=(u8*)0x61000u;actor.context=(u8*)0x62000u;actor.head=-1;context.step=100.0f;}
 if(item->mutation&2){context.owner=(u8*)&D_800CC2D0[(item->seed+ordinal+1)%26];actor.stop=0;}
 ordinal++;return (s32)0xDEADBEEFu;
}
'''
HARNESS=r'''
static int equal(const void *a,const void *b,u32 n){const u8*x=a,*y=b;u32 i;for(i=0;i<n;i++)if(x[i]!=y[i])return 0;return 1;}
int run(void){u32 k,i,j;
 for(k=0;k<sizeof(rows)/sizeof(rows[0]);k++){
  item=&rows[k];
  for(i=0;i<sizeof(actor);i++)((u8*)&actor)[i]=(u8)(i*29+item->seed*37+91);
  for(i=0;i<sizeof(context);i++)((u8*)&context)[i]=(u8)(i*29+item->seed*37+91);
  for(i=0;i<sizeof(records);i++)((u8*)records)[i]=(u8)(i*29+item->seed*37+91);
  for(i=0;i<sizeof(D_800CC2D0);i++)((u8*)D_800CC2D0)[i]=(u8)(i*13+item->seed);
  for(i=0;i<26;i++){u16 values[5]={0,1,32767,32768,65535};put16((u8*)&D_800CC2D0[i]+0x76,values[i%5]);}
  actor.position[0]=3.5f;actor.position[1]=-5.0f;actor.position[2]=7.0f;
  actor.count25=8;actor.count=(s8)item->count;actor.head=(s8)item->head;actor.stop=(s8)item->stop;
  actor.records=(u8*)records;actor.context=(u8*)&context;
  context.owner=(u8*)&D_800CC2D0[item->seed%26];context.step=floating(item->step);
  for(i=0;i<8;i++){
   f32 lengths[4]={.125f,.5f,1.0f,2.0f};
   for(j=0;j<3;j++)records[i].position[j]=((f32)i-3.0f)*(f32)(j+1)+.125f*(f32)(item->seed%4);
   records[i].length=lengths[(i+item->seed)%4];
  }
  wanted=actor;wantedContext=context;
  __builtin_memcpy(wantedRecords,records,sizeof(records));__builtin_memcpy(wantedTable,D_800CC2D0,sizeof(D_800CC2D0));
  if(item->calls && (item->mutation&1)){wanted.records=(u8*)0x61000u;wanted.context=(u8*)0x62000u;wanted.head=-1;wantedContext.step=100.0f;}
  if(item->calls && (item->mutation&2)){wantedContext.owner=(u8*)&D_800CC2D0[(item->seed+item->calls)%26];wanted.stop=0;}
  error=ordinal=mark=0;
  func_1519CDB0((u8*)&actor,floating(item->scale),item->effect);
  if(error||ordinal!=item->calls||mark!=item->calls)return 1;
  if(!equal(&actor,&wanted,sizeof(actor))||!equal(&context,&wantedContext,sizeof(context)))return 2;
  if(!equal(records,wantedRecords,sizeof(records))||!equal(D_800CC2D0,wantedTable,sizeof(D_800CC2D0)))return 3;
 }
 return 0;
}
'''
def cases():
    for seed,(head,stop,scale,mutation) in enumerate(itertools.product(range(8),range(8),(0.,.2,.25,.5,1.,4.),range(4))):
        yield g.Case(head=head,stop=stop,scale=g.bits(scale),mutation=mutation,phase=(seed&1)*8,seed=seed)
    for count in (-128,-1,0,1,2,127,128,255):yield g.Case(count=count)
def main():
    target_packet.prepare()
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();body=text[text.index('void func_1519CDB0(u8 *actor,'):]
    # The first occurrence is the prototype; select the definition by its brace.
    body=body[body.index('void func_1519CDB0(u8 *actor,',body.index(';')+1):] if body.index(';')<body.index('{') else body
    body=body[:body.index('\n}')+2]
    assert body.count('void func_1519CDB0')==1 and 'f32 zero = 0.0f;' in body
    truth=__import__('struct').unpack('>112I',(r.O/'original-func_1519CDB0.bin').read_bytes())
    rows=[];n=0
    for c in cases():
        m=g.fixture(c);expected,calls=g.reference(m,c)
        original=g.Oracle(truth,m,c).run()
        assert original.calls==calls and g.public(original.memory)==g.public(expected)
        assert len(calls)<=8
        prefix=[c.count,c.head,c.stop,c.scale,c.step,c.effect,c.mutation,c.seed,len(calls)]
        row='{'+','.join(str(x) if i in (0,1,2,5) else '0x%Xu'%g.u32(x) for i,x in enumerate(prefix))+',{'
        row+=','.join('{{'+','.join('0x%Xu'%x for x in a)+'}}' for _,a in calls)+'}}'
        rows.append(row);n+=1
    table='static const Row rows[]={\n'+',\n'.join(rows)+'\n};\n'
    variants=[('selected-'+opt[1:],body,opt,True) for opt in ('-O0','-O2','-O3')]
    for name,old,new in (
        ('wrong-count-width','*(s8 *)(actor + 0x2C)','*(u8 *)(actor + 0x2C)'),
        ('wrong-record-stride','index * 0x28','index * 0x2C'),
        ('wrong-spacing','context + 0x14C','context + 0x150'),
        ('wrong-fraction','(accumulated - nextSample) / length','(accumulated - nextSample) * length'),
        ('wrong-owner-id-field','*(u16 *)(owner + 0x76)','*(u16 *)(owner + 0x74)'),
        ('wrong-stop-relation','index != *(s8 *)(actor + 0x2D)','index == *(s8 *)(actor + 0x2D)'),
        ('reload-captured-context','owner = *(u8 **)context;','context = *(u8 **)(actor + 0x98); owner = *(u8 **)context;')):
        assert body.count(old)==1,(name,old)
        variants.append((name,body.replace(old,new),'-O2',False))
    results=[]
    for label,b,opt,valid in variants:
        source=r.O/('replay-native-'+label+'.c');exe=source.with_suffix('')
        source.write_text(HEADER+'\n'+b+'\n'+table+'\n'+HARNESS+'\n'+START)
        command=native_command(opt)+['-mstackrealign','-fstrict-aliasing','-fno-inline','-fno-builtin','-o',str(exe),str(source)]
        p=subprocess.run(command,cwd=r.R,capture_output=True,text=True)
        (r.O/('replay-native-'+label+'.compile.log')).write_text(p.stdout+p.stderr)
        assert p.returncode==0 and not(p.stdout or p.stderr),(label,p.stderr[-2000:])
        def limit_core():resource.setrlimit(resource.RLIMIT_CORE,(0,0))
        timed_out=False
        try:q=subprocess.run([str(exe)],cwd=r.R,capture_output=True,timeout=10,preexec_fn=limit_core)
        except subprocess.TimeoutExpired:
            assert not valid,label
            timed_out=True;q=None
        if q is not None:
            assert(q.returncode==0)==valid and q.returncode in (0,1,2,3,-4,-11),(label,q.returncode,q.stderr)
        results.append(dict(name=label,profile=opt,expected_pass=valid,exit=None if q is None else q.returncode,
                            bounded_nontermination_rejected=timed_out,core_dumps_disabled=True))
    report=dict(function=r.FN,cases_per_profile=n,executions=3*n,profiles=3,effective_source_controls=7,
        actual_C_body_SHA256=hashlib.sha256(body.encode()).hexdigest(),SDK32_layout_assertions=True,
        all160_actor_bytes_and_all384_context_bytes_compared=True,all320_record_bytes_and_26_owner_records_compared=True,
        all_expected_call_arguments_and_order_checked=True,all_native_expectations_rechecked_against_original_ISA=True,
        UBSan_strict_aliasing_no_inline=True,typed_bounded_callback=True,connected_real_callee=False,
        retired_ineffective_control='Signed owner-id load converts back to u16 at the typed call and preserves the value; use wrong field offset instead.',
        results=results,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)
    return report
