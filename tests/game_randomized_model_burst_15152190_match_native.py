"""SDK32 burst loop with original-execution goldens and typed live callbacks."""
from tools.tests.game_randomized_model_burst_15152190_match_guest import *
from dataclasses import replace
from tools.experiments.game_remaining_donor_candidates import body
from tools.tests.test_game_projected_packet_draw import native_command
INPUT_FIELDS=[(0,4),(4,4),*((i,4)for i in(8,12,16)),*((i,2)for i in(20,22,24,26)),
    *((i,4)for i in(28,32,36,40)),(44,2),(46,2),*((i,4)for i in(48,52,56))]
PACKET_FIELDS=[*((i,4)for i in range(0,84,4)),(84,2),(86,2),*((i,1)for i in range(88,92)),(92,4),
    *((i,1)for i in range(96,108)),(108,4),(112,1),(113,1),(114,2),(116,2),(118,1),(119,1),(120,4)]
def little(blob,fields):
    result=bytearray(len(blob));covered=set()
    for off,size in fields:
        assert not covered&set(range(off,off+size));covered.update(range(off,off+size));result[off:off+size]=blob[off:off+size][::-1]
    assert len(covered)==len(blob);return bytes(result)
def native_cases():
    seen=set()
    for c in cases():
        c=replace(c,phase=0)
        if c not in seen:seen.add(c);yield c
def header():
    source=(O/'candidate-v10.c').read_text();end=source.index('} BurstConfiguration15152190;')
    start=source.rfind('typedef struct {',0,end);stop=source.index('/* Emit randomized models',start)
    return '#include <ultra64.h>\n#include "structs.h"\ns32 func_150ADA20(void);\n'+source[start:stop]+'void func_15152190(BurstConfiguration15152190*,s32*,f32*,s32,f32,u8,u8,s32);\n'
def prepare():
    source=(O/'candidate-v10.c').read_text();root=header()+body(source,FN)+'\n';rows=[]
    array=lambda xs:'{'+','.join('0x%Xu'%U(v)for v in xs)+'}'if len(xs)else'{0}'
    truth=struct.unpack('>228I',(O/'original-target.bin').read_bytes())
    tags={INTEGER:1,FLOAT:2,HEADING:3,MODEL:4}
    for c in native_cases():
        machine=Machine(truth,c).run().verify();s=machine.services
        initial=machine.initial;final=machine.memory
        getbytes=lambda m,at,n:bytes(m[at+i]for i in range(n))
        init=little(getbytes(initial,INPUT,60),INPUT_FIELDS);done=little(getbytes(final,INPUT,60),INPUT_FIELDS)
        ir=[read(initial,RESOURCES+4*i)for i in range(16)];isc=[read(initial,SCALES+4*i)for i in range(16)]
        fr=[read(final,RESOURCES+4*i)for i in range(16)];fsc=[read(final,SCALES+4*i)for i in range(16)]
        records='{'+','.join(array(little(blob,PACKET_FIELDS))for blob in s.records)+'}'if s.records else'{{0}}'
        headings='{'+','.join(array(args[:3])for args,out in s.headings)+'}'if s.headings else'{{0}}'
        events=array([tags[t]for t,a in machine.calls])
        metadata=(c.variants,c.radius,c.mode,c.flags,U(c.context),c.sample,c.mutate,c.failure,c.empty_arrays,
            s.model_count,len(s.headings),len(machine.calls))
        rows.append('{%s,%s,%s,%s,%s,%s,%s,%s,%s,%s}'%(','.join('0x%Xu'%U(v)for v in metadata),array(init),array(ir),array(isc),array(done),array(fr),array(fsc),records,headings,events))
    golden='static const struct Case cases[]={\n'+',\n'.join(rows)+'\n};\n'
    harness=header()+r'''
struct Case{u32 variants,radius,mode,flags,context,sample,mutate,failure,empty_arrays,models,headings,events;
 u8 input[60];u32 resources[16],scales[16];u8 finalInput[60];u32 finalResources[16],finalScales[16];
 u8 records[8][124];u32 heading[16][3];u8 event[128];};
#include "GOLDEN_HEADER"
static const struct Case*c;static BurstConfiguration15152190 input;
static s32 resources[16];static f32 scales[16];
static u8 outputs[8][124];static f32*velocity;static f32*position;
static u32 integerCalls,floatCalls,headingCalls,modelCalls,eventIndex,error;
static f32 real(u32 u){union{f32 f;u32 u;}v;v.u=u;return v.f;}
static u32 repr(f32 f){union{f32 f;u32 u;}v;v.f=f;return v.u;}
static void event(u32 tag){if(eventIndex>=c->events||c->event[eventIndex]!=tag)error=1;eventIndex++;}
static u32 defined(u32 off,u32 index){
 if((off>=89&&off<92)||off==107||off==113||off==118||off==119)return 0;
 if(off==105||(off>=120&&off<124))return index>0&&(c->mutate&1);
 return 1;
}
__attribute__((noinline,noclone))s32 func_150ADA20(void){
 static const u32 values[]={0,1,0xffffffff,0x80000000,0x7fffffff,4,65535,65536,255,32768,32767};
 u32 index=integerCalls++,value=values[(index*3+c->sample*2)%11];event(1);
 if(c->mutate&1){if(!index)input.count=(s32)((u32)input.count+1u);else{input.angle=(s16)((u16)input.angle+1u);input.pitch=(s16)((u16)input.pitch-1u);}}
 return(s32)value;
}
__attribute__((noinline,noclone))f32 func_150ADA68(void){
 static const u32 values[]={0,0x80000000,0x3e800000,0x3f000000,0x3f7fffff,0x3f800000,0xbf000000};
 u32 i,index=floatCalls++,value=values[(index*3+c->sample)%7];event(2);
 if(c->mutate&2){input.scale+=0.125f;for(i=0;i<c->variants;i++){resources[i]=(s32)((u32)resources[i]^0x00100010u);scales[i]+=0.125f;}}
 return real(value);
}
__attribute__((noinline,noclone))void func_15143794(s16 angle,s16 pitch,f32 radius,f32*out){
 u32 n=headingCalls++;event(3);
 if(n>=c->headings||n>=16){error=2;return;}
 if((u32)(s32)angle!=c->heading[n][0]||(u32)(s32)pitch!=c->heading[n][1]||repr(radius)!=c->heading[n][2])error=3;
 if(n&1){if(position&&position!=out)error=4;position=out;}else{if(velocity&&velocity!=out)error=4;velocity=out;}
 out[0]=radius*((f32)((angle&255)-128)/256.0f);out[1]=radius*((f32)((pitch&255)-128)/256.0f);out[2]=out[0]-out[1];
 if(c->mutate&1)input.position[0]+=0.5f;
}
__attribute__((noinline,noclone))void *func_15132A4C(void*opaque,s32 resource,s32 value,s32 bytes,u8 priority,s32 context){
 BurstModelDescriptor15152190*d=opaque;u32 i,n=modelCalls++;event(4);
 if(n>=c->models||n>=8){error=5;return NULL;}
 if(resource!=3||value!=255||bytes||priority!=(u8)c->flags||(u32)context!=c->context||velocity!=d->velocity||position!=d->position)error=6;
 for(i=0;i<124;i++)if(defined(i,n)&&((const u8*)d)[i]!=c->records[n][i])error=7;
 if(c->failure==0||(c->failure==2&&!(n&1)))for(i=0;i<124;i++)outputs[n][i]=((const u8*)d)[i];
 if(c->mutate&1){d->field00+=0.25f;d->field40[1]+=0.125f;d->flags^=0x400000u;d->retained78=0x12340000u+n+1;d->retained69=(u8)(0x81+n);input.count=0;input.countRange=0;}
 return c->failure==0||(c->failure==2&&!(n&1))?outputs[n]:NULL;
}
static u32 run(void){u32 i,j;
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  c=&cases[i];integerCalls=floatCalls=headingCalls=modelCalls=eventIndex=error=0;velocity=position=NULL;
  for(j=0;j<60;j++)((u8*)&input)[j]=c->input[j];
  for(j=0;j<16;j++){resources[j]=(s32)c->resources[j];scales[j]=real(c->scales[j]);}
  func_15152190(&input,c->empty_arrays?NULL:resources,c->empty_arrays?NULL:scales,(s32)c->variants,real(c->radius),(u8)c->mode,(u8)c->flags,(s32)c->context);
  if(error)return 10+error;
  if(modelCalls!=c->models||headingCalls!=c->headings||eventIndex!=c->events||integerCalls!=1+4*modelCalls||floatCalls!=8*modelCalls)return 20;
  for(j=0;j<60;j++)if(((const u8*)&input)[j]!=c->finalInput[j])return 21;
  for(j=0;j<16;j++)if((u32)resources[j]!=c->finalResources[j]||repr(scales[j])!=c->finalScales[j])return 22;
 }
 return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    return root,harness,golden,len(rows)
def run_native(root,harness,golden,label,opt):
    data=golden.encode();digest=hashlib.sha256(data).hexdigest();gp=O/('native-golden-'+digest[:16]+'.h')
    if gp.exists():assert gp.read_bytes()==data
    else:gp.write_bytes(data)
    paths=[]
    for suffix,text in(('root',root),('caller',harness.replace('GOLDEN_HEADER',gp.name))):
        p=O/(label+'-'+suffix+'.c');assert not p.exists();p.write_text(text);paths.append(p)
    exe=O/(label+'.bin');assert not exe.exists()
    cmd=native_command(opt)+['-fstrict-aliasing','-flto','-fmax-errors=3','-fno-diagnostics-show-caret',*(str(p)for p in paths),'-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True,timeout=30);assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit_code=q.returncode,executable_SHA256=sha(exe),source_SHA256=[sha(p)for p in paths],golden_header=gp.name,golden_SHA256=digest)
def main():
    dest=O/'native-v14.json';assert not dest.exists();assert json.loads((O/'guest-v12.json').read_bytes())['passed']
    root,harness,golden,count=prepare()
    results=[run_native(root,harness,golden,'native-v14-'+p[1:],p)for p in('-O0','-O2','-O3')]
    assert all(r['exit_code']==0 for r in results),results
    result=dict(passed=True,cases_per_profile=count,executions=count*3,profiles=results,
        SDK32_separate_root_and_caller_units=True,strict_aliasing_LTO_trap_UBSan=True,
        original_root_execution_goldens_shared_by_immutable_header=True,real_input_arrays_descriptor_and_output_objects=True,
        defined_initial_packet_bytes=112,callback_defined_following_packet_bytes=117,unwritten_residue_not_asserted=True,
        typed_live_input_table_mutations_persistent_defaults_failure_independence_and_within_lifetime_views_checked=True,
        full_event_order_both_heading_lanes_all_model_arguments_and_final_public_state_checked=True,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
