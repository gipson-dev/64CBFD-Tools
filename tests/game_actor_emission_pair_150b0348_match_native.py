"""SDK32 separate units using original-execution golden packets, defined bytes only."""
from tools.tests.game_actor_emission_pair_150b0348_match_guest import *
from dataclasses import replace
from tools.experiments.game_remaining_donor_candidates import body
from tools.tests.test_game_projected_packet_draw import native_command
def native_cases():
    seen=set()
    for c in cases():
        c=replace(c,phase=0)
        if c not in seen:seen.add(c);yield c
def little(blob,fields):
    out=bytearray(len(blob));mask=bytearray(len(blob))
    for off,size in fields:
        assert not any(mask[off:off+size]);out[off:off+size]=blob[off:off+size][::-1];mask[off:off+size]=b'\1'*size
    return bytes(out),bytes(mask)
def prepare(source=None, words=None):
    if source is None:source=(O/'candidate-v7.c').read_text()
    if words is None:words=streams()[0]
    start=source.index('typedef struct {\n    s16 count, countRange;');stop=source.index('/* Snapshot the actor position once',start)
    header='#include <ultra64.h>\n#include "structs.h"\n'+source[start:stop]+'void func_150B0348(u8*,u8,s32);\n'
    root=header+body(source,FN)+'\n';rows=[];mask=None;count=0
    array=lambda xs:'{'+','.join('0x%Xu'%U(x)for x in xs)+'}'
    for c in native_cases():
        machine=Machine(words,c).run().verify();v=reference(machine.initial,c)
        emission,which=little(machine.emissions[0],v['defined_emission_fields']);burst,bmask=little(machine.bursts[0],v['defined_burst_fields'])
        assert all(bmask)and sum(which)==104 and (mask is None or mask==which);mask=which
        initial=[read(machine.initial,ACTOR+0x14+4*i)for i in range(3)]
        inputs=[read(machine.initial,SYMBOLS[n]+i)for n in GLOBALS for i in range(0,len(globals_bytes()[n]),4)]
        assert len(inputs)==20
        tables=b''.join(b''.join(blob[i:i+4][::-1]for i in range(0,20,4))for blob in machine.tables[0])
        rows.append('{%s,%s,%s,%s,%s,%s,%s}'%(','.join('0x%Xu'%U(x)for x in(c.flags,c.context,c.sample,c.mutate)),array(initial),array(inputs),array(emission),array(burst),array(tables),'0'))
        count+=1
    harness=header+r'''
struct Case{u32 flags,context,sample,mutate,initial[3],globals[20];u8 emission[108],burst[60],tables[40];u32 retained;};
static const struct Case cases[]={ROWS};
static const u8 emissionMask[108]=MASK;
typedef struct{u8 retained[0x14];struct17 position;u8 tail[0x40];} NativeActor150B0348;
typedef char ActorPositionAt[__builtin_offsetof(NativeActor150B0348,position)==0x14?1:-1];
static NativeActor150B0348 actor;
s32 D_8009F790[5];f32 D_8009F7A4[5];
f32 D_8009F7DC,D_8009F7E0,D_8009F7E4,D_8009F7E8,D_8009F7EC;
f32 D_8009F7F0,D_8009F7F4,D_8009F7F8,D_8009F7FC,D_8009F800;
static f32*const scalars[]={&D_8009F7DC,&D_8009F7E0,&D_8009F7E4,&D_8009F7E8,&D_8009F7EC,&D_8009F7F0,&D_8009F7F4,&D_8009F7F8,&D_8009F7FC,&D_8009F800};
static const struct Case*c;static u32 firstCalls,secondCalls,error;
static f32 real(u32 u){union{f32 f;u32 u;}v;v.u=u;return v.f;}
static u32 repr(f32 f){union{f32 f;u32 u;}v;v.f=f;return v.u;}
__attribute__((noinline,noclone))void func_15153634(ActorEmission150B0348*d,u8 mode,u8 priority,s32 context){
 u32 i;firstCalls++;
 if(firstCalls!=1||secondCalls||mode!=255||priority!=(u8)c->flags||(u32)context!=c->context){error=1;return;}
 for(i=0;i<108;i++)if(emissionMask[i]&&((const u8*)d)[i]!=c->emission[i])error=2;
 if(c->mutate&1){actor.position.unk0=(f32)(c->sample+1)*1.25f;actor.position.unk4=(f32)(c->sample+2)*1.25f;actor.position.unk8=(f32)(c->sample+3)*1.25f;d->position.unk0=500.0f;d->position.unk4=501.0f;d->position.unk8=502.0f;}
 if(c->mutate&2){for(i=0;i<5;i++)*scalars[i+5]=(f32)(i+c->sample+1)*0.25f;D_8009F790[0]=(s32)(0x321+c->sample);D_8009F7A4[0]=0.5f+(f32)c->sample;}
}
__attribute__((noinline,noclone))void func_15152190(ActorBurst150B0348*d,s32*resources,f32*scales,s32 count,f32 height,u8 mode,u8 priority,s32 context){
 u32 i;secondCalls++;
 if(firstCalls!=1||secondCalls!=1||resources!=D_8009F790||scales!=D_8009F7A4||count!=5||repr(height)!=0x42820000u||mode||priority!=(u8)c->flags||(u32)context!=c->context){error=3;return;}
 for(i=0;i<60;i++)if(((const u8*)d)[i]!=c->burst[i])error=4;
 for(i=0;i<20;i++)if(((const u8*)resources)[i]!=c->tables[i]||((const u8*)scales)[i]!=c->tables[i+20])error=5;
}
static u32 run(void){u32 i,j;
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  c=&cases[i];firstCalls=secondCalls=error=0;
  actor.position.unk0=real(c->initial[0]);actor.position.unk4=real(c->initial[1]);actor.position.unk8=real(c->initial[2]);
  for(j=0;j<5;j++){D_8009F790[j]=(s32)c->globals[j];D_8009F7A4[j]=real(c->globals[5+j]);}
  for(j=0;j<10;j++)*scalars[j]=real(c->globals[10+j]);
  func_150B0348((u8*)&actor,(u8)c->flags,(s32)c->context);
  if(error)return 10+error;if(firstCalls!=1||secondCalls!=1)return 16;
 }
 return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    harness=harness.replace('ROWS',',\n'.join(rows)).replace('MASK',array(mask))
    return root,harness,count
def run_native(root,harness,label,opt,output=O):
    paths=[]
    for suffix,text in(('root',root),('caller',harness)):
        p=output/(label+'-'+suffix+'.c');assert not p.exists();p.write_text(text);paths.append(p)
    exe=output/(label+'.bin');assert not exe.exists()
    q=subprocess.run(native_command(opt)+['-fstrict-aliasing','-flto',*(str(p)for p in paths),'-o',str(exe)],cwd=R,capture_output=True,text=True)
    (output/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit_code=q.returncode,executable_SHA256=sha(exe),source_SHA256=[sha(p)for p in paths])
def main():
    dest=O/'native-v10.json';assert not dest.exists();assert json.loads((O/'guest-v9.json').read_bytes())['passed']
    root,harness,count=prepare();results=[run_native(root,harness,'native-v10-'+p[1:],p)for p in('-O0','-O2','-O3')]
    assert all(v['exit_code']==0 for v in results),results
    result=dict(passed=True,cases_per_profile=count,executions=count*3,profiles=results,SDK32_separate_root_and_caller_units=True,
        strict_aliasing_LTO_trap_UBSan=True,real_actor_two_descriptors_and_five_entry_arrays=True,
        native_golden_values_from_actual_original_root_executions=True,defined_emission_bytes=104,unwritten_padding_not_asserted=True,
        all60_burst_and40_table_bytes_checked=True,all256_priority_bytes_full_contexts_signed_zero_live_globals_and_snapshot_mutations_checked=True,
        both_services_bounded_here=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
