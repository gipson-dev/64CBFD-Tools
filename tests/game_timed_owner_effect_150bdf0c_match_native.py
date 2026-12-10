"""SDK32 root, actual factory and parent C, using guest-qualified defined vectors."""
from tools.tests.game_timed_owner_effect_150bdf0c_match_callback import *
from tools.experiments.game_remaining_donor_candidates import body
from tools.tests.test_game_projected_packet_draw import native_command

CONFIG_FIELDS=((0,4),(4,4),(8,4),(12,4),(16,1),(18,2),(20,2),(22,2),(24,2),
               *((i,1)for i in range(26,36)),*((i,4)for i in range(36,64,4)),
               (64,1),(65,1),(68,1),*((i,4)for i in range(72,88,4)))
PAYLOAD_FIELDS=((0,4),(12,1),(13,1),(16,4))

def prepare(root_cases=None,include_parent=True):
    selected=(O/'candidate-v5.c').read_text()
    definitions=selected[selected.index('f32 func_150ADA68(void);'):selected.index('/* Emit the configured effect')]
    owner='typedef struct {void *owner;s16 state;} GeneratedEB340Owner;\n'
    header='#include <ultra64.h>\n#include "structs.h"\n#include <string.h>\n'+owner+definitions
    root=header+'extern s32 D_800BE9E4;\n'+body(selected,FN)+'\n'
    factory=body((B/'conker/src/game/generated_17CAF0.c').read_text(),'func_1515548C')
    factory=factory.replace('func_1515548C(', 'actual_create(',1)
    parent=body((B/'conker/src/game/done/game_1765E0.c').read_text(),'func_15149264')
    services=header+'''\nvoid *func_15167A68(s32,s32,s32,s32,u8,u8);
s32 func_151555AC(f32*,f32*,s32*,s32);
extern s32 D_800BE9E4;
extern void (*D_8008A4E8[98])(struct260*),(*D_8008A4C0[10])(struct260*);
void func_1516972C(struct260*);
'''+factory+'\n'+parent+'\n'
    allcases=[(c,None)for c in(cases()if root_cases is None else root_cases)]
    if include_parent:allcases += [(pc.root,pc)for pc in parent_cases()if pc.root.ticks in(0,1)]
    rows=[]
    for c,pc in allcases:
        initial=fixture(c)if pc is None else parent_fixture(pc)
        if pc is None:
            result=reference(initial,c);end=result['memory'];logs=result['calls']
        else:
            end,logs=parent_reference(initial,pc)
            if pc.flags&1:put(initial,RECORD+14,half(read(initial,RECORD+14,2))-read(initial,TICK),2)
            result=reference(initial,c,STACK+c.phase-24)if pc.update else dict(emitted=False,config={},payload={})
        def mapped(t,args):
            if t==CREATE:return(0x60000,*args[1:])
            if t==COPY:return(args[0],0x61000 if args[0]==CHILD+112 else 0x60000,args[2])
            return args
        logs=[(t,mapped(t,a))for t,a in logs]
        fields=(int(pc is not None),U(c.timer),U(c.ticks),c.seed>>32,U(c.seed),c.outcome,c.selector,c.mutation,c.pattern,c.scale,c.rate,c.base,
                U(pc.lifetime)if pc else 0,pc.flags if pc else 0,pc.update if pc else 0,pc.expire if pc else 0,
                read(end,RECORD+44,2),read(end,RECORD+40),end[RECORD+12],read(end,SEED,8)>>32,U(read(end,SEED,8)),read(end,RATE),read(end,BASE),
                end[FIRST+0x23d],end[SECOND+0x23d],read(end,RECORD+14,2),int(result['emitted']),len(logs))
        values=lambda packet,fs:[read(packet,off,n)for off,n in fs]if packet else[0]*len(fs)
        cfg=values(result['config'],CONFIG_FIELDS);pay=values(result['payload'],PAYLOAD_FIELDS)
        logrows=['{0x%Xu,%du,{%s}}'%(t,len(a),','.join('0x%Xu'%v for v in a))for t,a in logs]
        logrows+=['{0,0,{0}}']*(14-len(logrows));assert len(logrows)==14
        rows.append('{%s,{%s},{%s},{%s}}'%(','.join('0x%Xu'%v for v in fields),','.join('0x%Xu'%v for v in cfg),','.join('0x%Xu'%v for v in pay),','.join(logrows)))
    harness=header+r'''
typedef char config_size[sizeof(TimedEffectConfig88)==88?1:-1];
typedef char payload_size[sizeof(TimedEffectPayload88)==88?1:-1];
typedef char sdk_record_size[sizeof(struct260)==36?1:-1];
typedef char owner_context_size[sizeof(GeneratedEB340Owner)==8?1:-1];
typedef char context_state_offset[__builtin_offsetof(GeneratedEB340Owner,state)==4?1:-1];
struct Record{struct260 head;u32 retained24;GeneratedEB340Owner context;};
typedef char context_offset[__builtin_offsetof(struct Record,context)==40?1:-1];
struct Log{u32 target,count,args[7];};
struct Case{u32 parent,timer,ticks,seedHi,seedLo,outcome,selector,mutation,pattern,scale,rate,base,
 life,flags,update,expire,endTimer,endOwner,endSelector,endHi,endLo,endRate,endBase,endFirst,endSecond,endLife,emitted,count;
 u32 config[33],payload[4];struct Log logs[14];};
static const struct Case cases[]={ROWS};
static struct Record rec;static u8 first[0x300],second[0x300],child[256];
static const struct Case*c;static u32 callCount,error,rngNumber;static u64 seed;
static const u8*configPointer;
s32 D_800BE9E4;f32 D_800A0000,D_800A0004;
void (*D_8008A4E8[98])(struct260*),(*D_8008A4C0[10])(struct260*);
void func_150BDF0C(u8*);void func_15149264(struct260*);
void *actual_create(u8*,s32,s32*,s32,s32,u8,s32);
static u32 word(f32 f){union{u32 u;f32 f;}v;v.f=f;return v.u;}
static f32 real(u32 u){union{u32 u;f32 f;}v;v.u=u;return v.f;}
static u32 canonical(u32 p){if(p==(u32)&rec)return 0x30000;if(p==(u32)first)return 0x70000;if(p==(u32)second)return 0x71000;
 if(p==(u32)(child+16))return 0x50010;if(p==(u32)(child+112))return 0x50070;return p;}
static void record(u32 t,u32 n,const u32*a){u32 i;const struct Log*w;
 if(callCount>=c->count){error=1;return;}w=&c->logs[callCount++];if(w->target!=t||w->count!=n)error=2;
 for(i=0;i<n;i++)if(canonical(a[i])!=w->args[i])error=3;
}
static void effect(u32 n){
 if(n==3){if(c->mutation&1)rec.context.owner=second;if(c->mutation&2){first[0x23D]=83;second[0x23D]=157;}}
 if(n==4){if(c->mutation&4)rec.context.owner=rec.context.owner==second?first:second;
  if(c->mutation&8){D_800A0000=real(0xC0200000);D_800A0004=real(0x41200000);}if(c->mutation&16)rec.head.pad0[12]=(u8)(c->selector^255);}
 if(n==5){if(c->mutation&32)rec.context.owner=second;if(c->mutation&64)rec.context.state=-2345;}
 if(n==6&&(c->mutation&128)){rec.context.owner=second;rec.context.state=1234;rec.head.pad0[12]^=0xA7;}
}
static u32 random_word(u32 t){u64 mixed;record(t,0,(const u32*)0);effect(rngNumber++);
 mixed=((seed&1)<<32)|((seed>>1)&0xFFFFFFFFu);mixed^=(seed&0xFFFFFu)<<12;mixed^=(mixed>>20)&0xFFFu;seed=mixed;return(u32)seed;}
s32 func_150ADA20(void){return(s32)random_word(0x150ADA20);}
f32 func_150ADA68(void){return(f32)(random_word(0x150ADA68)&65535u)*real(c->scale);}
void *func_15167A68(s32 a,s32 b,s32 d,s32 e,u8 f,u8 g){u32 args[]={(u32)a,(u32)b,(u32)d,(u32)e,f,g};record(0x15167A68,6,args);effect(6);return c->outcome?child:NULL;}
s32 func_151555AC(f32*a,f32*b,s32*d,s32 e){error=4;return 1;}
void *func_1515548C(u8*d,s32 a,s32*p,s32 n,s32 extra,u8 slot,s32 context){
 u32 args[]={0x60000,(u32)a,(u32)p,(u32)n,(u32)extra,slot,(u32)context};configPointer=d;record(0x1515548C,7,args);return actual_create(d,a,p,n,extra,slot,context);}
void *memcpy(void*dst,const void*src,size_t n){u32 i;u32 args[]={(u32)dst,src==configPointer?0x60000:0x61000,n};
 record(0x10022EC0,3,args);for(i=0;i<n;i++)((u8*)dst)[i]=((const u8*)src)[i];return dst;}
static void update(struct260*p){u32 a[]={(u32)p};record(0x150BDF0C,1,a);func_150BDF0C((u8*)p);}
static void expire(struct260*p){u32 a[]={(u32)p};record(0x16500000,1,a);if(c->expire==2)p->unkE=0;}
void func_1516972C(struct260*p){u32 a[]={(u32)p};record(0x1516972C,1,a);}
static u32 load(const u8*p,u32 n){u32 i,v=0;for(i=0;i<n;i++)v|=(u32)p[i]<<(8*i);return v;}
static u32 check(const u8*p,const u32*w,const u8*offset,const u8*width,u32 n,u32 payload){u32 i,v;
 for(i=0;i<n;i++){v=load(p+offset[i],width[i]);if(payload&&i==0)v=canonical(v);if(v!=w[i])return 1;}return 0;}
static u32 run(void){u32 i,j;
 static const u8 co[]={CONFIG_OFFSETS},cw[]={CONFIG_WIDTHS},po[]={0,12,13,16},pw[]={4,1,1,4};
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  c=&cases[i];callCount=error=rngNumber=0;configPointer=NULL;
  for(j=0;j<sizeof(rec);j++)((u8*)&rec)[j]=(u8)(j*29+c->pattern*11+90);
  for(j=0;j<sizeof(first);j++)first[j]=second[j]=(u8)(j*29+c->pattern*11+90);
  for(j=0;j<sizeof(child);j++)child[j]=(u8)(j*29+c->pattern*11+90);
  rec.context.owner=first;rec.context.state=(s16)c->timer;rec.head.pad0[12]=(u8)c->selector;
  first[0x23D]=31;second[0x23D]=241;seed=((u64)c->seedHi<<32)|c->seedLo;
  D_800BE9E4=(s32)c->ticks;D_800A0000=real(c->rate);D_800A0004=real(c->base);
  if(c->parent){rec.head.unkD=(u8)c->flags;rec.head.unkE=(s16)c->life;rec.head.unk11=c->update?79:-1;rec.head.unk10=c->expire?0:-1;
   D_8008A4E8[79]=update;D_8008A4C0[0]=expire;func_15149264(&rec.head);
  }else func_150BDF0C((u8*)&rec);
  if(error||callCount!=c->count)return 10+error;
  if((u16)rec.context.state!=c->endTimer||canonical((u32)rec.context.owner)!=c->endOwner||rec.head.pad0[12]!=c->endSelector)return 20;
  if((u32)(seed>>32)!=c->endHi||(u32)seed!=c->endLo||word(D_800A0000)!=c->endRate||word(D_800A0004)!=c->endBase)return 21;
  if(first[0x23D]!=c->endFirst||second[0x23D]!=c->endSecond)return 22;
  if(c->parent&&(u16)rec.head.unkE!=c->endLife)return 23;
  if(c->emitted&&c->outcome){if(check(child+16,c->config,co,cw,33,0)||check(child+112,c->payload,po,pw,4,1)||child[104]!=10)return 24;}
 }
 return 0;}
__attribute__((force_align_arg_pointer)) void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    harness=harness.replace('ROWS',',\n'.join(rows)).replace('CONFIG_OFFSETS',','.join(str(o)for o,n in CONFIG_FIELDS)).replace('CONFIG_WIDTHS',','.join(str(n)for o,n in CONFIG_FIELDS))
    assert len(CONFIG_FIELDS)==33
    return root,services,harness,len(allcases)

def run_native(root,services,harness,label,opt):
    paths=[]
    for suffix,text in(('root',root),('services',services),('harness',harness)):
        p=O/(label+'-'+suffix+'.c');assert not p.exists();p.write_text(text);paths.append(p)
    exe=O/(label+'.bin');assert not exe.exists()
    cmd=native_command(opt)+['-fstrict-aliasing','-flto',*(str(p)for p in paths),'-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit_code=q.returncode,executable_SHA256=sha(exe),source_SHA256=[sha(p)for p in paths])

def main():
    dest=O/'native-v15.json';assert not dest.exists();assert json.loads((O/'callback-v14.json').read_bytes())['passed']
    root,services,harness,count=prepare()
    rows=[run_native(root,services,harness,'native-v15-'+opt[1:],opt)for opt in('-O0','-O2','-O3')]
    assert all(r['exit_code']==0 for r in rows),rows
    result=dict(passed=True,cases_per_profile=count,executions=count*3,profiles=rows,
        actual_factory_and_parent_C_bodies_separate_translation_units=True,SDK32_strict_aliasing_LTO_trap_UBSan=True,
        root_all680_guest_qualified_cases=True,parent_finite_signed_arithmetic_cases=count-680,
        reconstructed_RNG_models_checked_against_connected_original_guest_leaves=True,
        assigned_config82_and_payload10_bytes_observed_only=True,unwritten_copy_bytes_not_native_values=True,
        canonical_callback_wrapper_avoids_incompatible_function_pointer_calls=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
