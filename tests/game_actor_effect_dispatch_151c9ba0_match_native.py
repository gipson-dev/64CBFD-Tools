"""SDK32 C dispatcher and actual C reset, with independently checked vectors."""
from tools.tests.game_actor_effect_dispatch_151c9ba0_match_guest import *
from tools.experiments.game_remaining_donor_candidates import body
from tools.tests.test_game_projected_packet_draw import native_command

def prepare():
    selected=(O/'candidate-v13.c').read_text();root_body=body(selected,FN)
    declarations=selected[selected.index('extern struct127 D_800CC2D0[26];'):selected.index('/* Reset tagged effects, then dispatch')]
    reset=body(selected,'func_151C9ED4').replace('func_151C9ED4(', 'actual_reset(',1)
    vectors=[];count=0
    for c in cases():
        if c.slot>26 or c.mutation&16:continue
        expected,logs,value=reference(fixture(c),c);logs=[(t,tuple(0x60000 if t in CHILDREN and i==0 else a for i,a in enumerate(args)))for t,args in logs]
        rows=['{0x%Xu,%du,{%s}}'%(t,len(a),','.join('0x%Xu'%n for n in a))for t,a in logs]
        rows+=['{0,0,{0}}']*(12-len(rows))
        final_slot=expected[read(expected,ACTOR+0x3d0)+0x65]
        fields=(*map(U,(c.command,c.slot,c.kind,c.category,c.mode,c.mutation,c.seed)),len(logs),read(expected,CATEGORY),read(expected,MODE),final_slot,expected[FLAG])
        vectors.append('{%s,{%s}}'%(','.join('0x%Xu'%n for n in fields),','.join(rows)));count+=1
    header='#include <ultra64.h>\n#include "structs.h"\n'+declarations
    child_protos='\n'.join('void func_%08X(s32,s32);'%t for t in CHILDREN)
    root_source=header+'\n'+root_body+'\n'
    reset_source='#include <ultra64.h>\nextern u8 D_8008CD00;\n'+child_protos+'\n'+reset+'\n'
    helper_defs=[]
    types={0x151C9F38:['void *','s32','u8','s8','u8'],0x151CA6A0:['void *','u8'],0x151CAD28:['void *','s32'],
           0x151CCE94:['void *'],0x151C9DE8:['void *','u8','s8','u8','s32'],0x151CC524:['void *','s32','s32','s32','u8','u8'],
           0x151CC840:['void *','s32','s32','s32','u8','u8'],0x151CCD1C:['void *','s32','s32','s32'],
           0x151CB5FC:['void *','s32','u8','s8','u8'],0x151CAB78:['void *','u8']}
    for t,ts in types.items():
        ret='s32'if t==0x151CAD28 else'void'
        helper_defs.append('%s func_%08X(%s){u32 a[]={%s};record(0x%Xu,%d,a);%s}'%(ret,t,','.join(ty+' a%d'%i for i,ty in enumerate(ts)),','.join('(u32)a%d'%i for i in range(len(ts))),t,len(ts),'return (s32)0x87654321u;'if ret=='s32'else''))
    for i,t in enumerate(CHILDREN):helper_defs.append('void func_%08X(s32 p,s32 tag){reset_child(%d,p,tag);}'%(t,i))
    harness=header+r'''
typedef char pool_stride[(sizeof(struct127)==812)?1:-1];
typedef char owner_pointer_offset[(__builtin_offsetof(struct108,unk3D0)==0x3D0)?1:-1];
typedef char slot_offset[(__builtin_offsetof(struct127,unk65)==0x65)?1:-1];
typedef char kind_offset[(__builtin_offsetof(struct127,id)==4)?1:-1];
struct Log {u32 target,count,args[6];};
struct Case {u32 command,slot,kind,category,mode,mutation,seed,count,endCategory,endMode,endSlot,endFlag;struct Log logs[12];};
static const struct Case cases[]={ROWS};
struct127 D_800CC2D0[26];s32 D_800BE9F0,D_80082FA0;u8 D_8008CD00;
static struct108 actor;
static struct127 first,second;
static const struct Case *c;static u32 call_count,error,child_count;
void actual_reset(void *);
void func_151C9BA0(struct108 *,s32);
static u32 canonical(u32 p){if(p==(u32)&actor)return 0x30000u;if(p==(u32)&first)return 0x40000u;if(p==(u32)&second)return 0x41000u;return p;}
static void record(u32 target,u32 n,u32*a){
    const struct Log *want;u32 i;
    if(call_count>=c->count){error=1;return;}
    want=&c->logs[call_count++];if(want->target!=target||want->count!=n)error=2;
    for(i=0;i<n;i++)if(canonical(a[i])!=want->args[i])error=3;
}
void func_151C9ED4(void*p){u32 a[]={(u32)p};record(0x151C9ED4u,1,a);actual_reset(p);}
static void reset_child(u32 index,s32 address,s32 tag){
    static const u32 targets[]={0x15160274u,0x1515572Cu,0x151A561Cu,0x151494E0u};
    u32 a[]={0x60000u,(u32)tag},value=*(u32*)(u32)address;
    u32 want=index&& (c->mutation&8)?0x41000u:0x30000u;
    if(index!=child_count++||canonical(value)!=want)error=4;
    record(targets[index],2,a);D_8008CD00=(u8)((index+1)*17);
    if(index==0&&(c->mutation&8))*(s32*)(u32)address=(s32)&second;
    if(index==3){
        u32 slot;
        if(c->mutation&1)actor.unk3D0=&second;
        slot=actor.unk3D0->unk65;
        if((c->mutation&2)&&slot)D_800CC2D0[slot-1].id=0x8A;
        if(c->mutation&4){D_800BE9F0=c->category==0x27?0:0x27;D_80082FA0=c->mode?0:1;}
    }
}
HELPERS
static u32 run(void){u32 i,j;for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
    c=&cases[i];call_count=error=child_count=0;
    actor.unk3D0=&first;first.unk65=(u8)c->slot;second.unk65=26;
    for(j=0;j<26;j++)D_800CC2D0[j].id=(j+1==c->slot)?(u8)c->kind:0x89;
    D_800BE9F0=(s32)c->category;D_80082FA0=(s32)c->mode;D_8008CD00=0x7D;
    func_151C9BA0(&actor,(s32)c->command);
    if(error||call_count!=c->count||child_count!=4)return 10+error;
    if((u32)D_800BE9F0!=c->endCategory||(u32)D_80082FA0!=c->endMode||D_8008CD00!=c->endFlag||actor.unk3D0->unk65!=c->endSlot)return 20;
    if(actor.unk3D0!=((c->mutation&1)?&second:&first))return 21;
    for(j=0;j<26;j++){
        u8 expected=(j+1==c->slot)?(u8)c->kind:0x89;
        if((c->mutation&2)&&c->endSlot==j+1)expected=0x8A;
        if(D_800CC2D0[j].id!=expected)return 22;
    }
}return 0;}
__attribute__((force_align_arg_pointer)) void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    harness=harness.replace('ROWS',',\n'.join(vectors)).replace('HELPERS','\n'.join(helper_defs))
    return root_source,reset_source,harness,count

def run_native(root_source,reset_source,harness,label,opt):
    paths=[]
    for suffix,code in(('root',root_source),('reset',reset_source),('harness',harness)):
        p=O/(label+'-'+suffix+'.c');assert not p.exists();p.write_text(code);paths.append(p)
    exe=O/(label+'.bin');assert not exe.exists()
    command=native_command(opt)+['-fstrict-aliasing','-flto',*(str(p)for p in paths),'-o',str(exe)]
    q=subprocess.run(command,cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True)
    assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit_code=q.returncode,executable_SHA256=sha(exe),source_SHA256=[sha(p)for p in paths])

def main():
    dest=O/'native-v18.json';assert not dest.exists()
    assert json.loads((O/'guest-v16.json').read_bytes())['passed']
    root_source,reset_source,harness,count=prepare()
    rows=[run_native(root_source,reset_source,harness,'native-v18-'+opt[1:],opt)for opt in('-O0','-O2','-O3')]
    assert all(r['exit_code']==0 for r in rows),rows
    result=dict(passed=True,cases_per_profile=count,executions=count*3,profiles=rows,actual_C_reset_body_connected=True,
                bounded_other_providers=True,SDK32_separate_translation_units_strict_aliasing_LTO_trap_UBSan=True,
                all_native_slots_inside26_actor_pool=True,uninitialized_padding_and_guest_home_aliases_not_observed=True,
                source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
