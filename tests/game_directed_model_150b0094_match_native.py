"""SDK32 real vectors, descriptor and actor pointer field; defined bytes only."""
from tools.tests.game_directed_model_150b0094_match_guest import *
from dataclasses import replace
from tools.experiments.game_remaining_donor_candidates import body
from tools.tests.test_game_projected_packet_draw import native_command

def native_cases():
    seen=set()
    for c in cases():
        c=replace(c,phase=0)
        if c not in seen:seen.add(c);yield c

def descriptor_values(blob):
    word=lambda at:struct.unpack_from('>I',blob,at)[0]
    half=lambda at:struct.unpack_from('>H',blob,at)[0]
    values=tuple(word(i)for i in range(0,80,4))+(word(80),half(84),half(86),blob[88],word(92))+tuple(blob[i]for i in range(96,105))+(blob[106],word(108),blob[112],half(114),half(116),word(120))
    assert len(values)==40;return values

def prepare():
    source=(O/'candidate-v11.c').read_text();start=source.index('typedef struct {\n    f32 field00, field04, field08, field0C;');stop=source.index('/* Spawn a model along a nonzero direction',start)
    header='#include <ultra64.h>\n#include <string.h>\n#include "structs.h"\n'+source[start:stop]+'void func_150B0094(const struct17*,const struct17*,u8,s32);\n'
    root=header+body(source,FN)+'\n';rows=[]
    for c in native_cases():
        m=fixture(c);v=reference(m,c);normal=normalization(v['direction']);status,vec,length,reciprocal=normal
        fields=(c.allocated,c.callback,c.flags,U(c.context),c.sample,c.mutate,c.alias,status)
        initial=tuple(read(m,base+4*i)for base in(FIRST,SECOND)for i in range(3))
        norm=(*vec,length,reciprocal)if status else(0,)*5
        desc=descriptor_values(v['descriptors'][0])if v['descriptors']else(0,)*40
        orient=v['orientations'][0]if v['orientations']else(0,)*3
        final=tuple(read(v['memory'],FIRST+4*i)for i in range(3))+(read(v['memory'],SYMBOLS['D_8009F7D8']),)+tuple(read(v['memory'],SYMBOLS['D_800A5480']+4*i)for i in range(3))
        array=lambda values:'{'+','.join('0x%Xu'%U(x)for x in values)+'}'
        rows.append('{%s,%s,%s,%s,%s,%s,%s}'%(','.join('0x%Xu'%x for x in fields),array(initial),array(v['direction']),array(norm),array(desc),array(orient),array(final)))
    retail=retail_globals();scalar=struct.unpack('>I',retail['D_8009F7D8'])[0];vector=struct.unpack('>3I',retail['D_800A5480'])
    harness=header+r'''
typedef struct {u8 retained[0x170];u8*attached;u8 trailing[0x8C];} NativeActor150B0094;
typedef char ActorSize[sizeof(NativeActor150B0094)==0x200?1:-1];
typedef char AttachmentAt[__builtin_offsetof(NativeActor150B0094,attached)==0x170?1:-1];
struct Case {u32 allocated,callback,flags,context,sample,mutate,alias,status,initial[6],delta[3],norm[5],descriptor[40],orientation[3],final[7];};
static const struct Case cases[]={ROWS};
struct17 D_800A5480;f32 D_8009F7D8;
static struct17 first,second;static NativeActor150B0094 actor,other;
static u8 record[64],oldRecord[64],beforeActor[0x200];
static const struct Case*c;static u32 normals,orientations,models,copies,callbacks,error;
static u32 repr(f32 f){union{f32 f;u32 u;}v;v.f=f;return v.u;}
static f32 real(u32 u){union{f32 f;u32 u;}v;v.u=u;return v.f;}
static void normalEffect(void){if(c->mutate&1){first.unk0=(f32)((s32)c->sample*3-5)*1.25f;first.unk4=(f32)((s32)c->sample*3-4)*1.25f;first.unk8=(f32)((s32)c->sample*3-3)*1.25f;D_8009F7D8=(f32)(c->sample+1)*0.125f;}}
__attribute__((noinline,noclone)) s32 func_15145128(struct17*in,struct17*out,f32*length,f32*reciprocal){
 normals++;if(normals!=1||orientations||models||copies||callbacks||in!=out||length==reciprocal)error=1;
 if(repr(in->unk0)!=c->delta[0]||repr(in->unk4)!=c->delta[1]||repr(in->unk8)!=c->delta[2])error=2;
 normalEffect();if(!c->status)return 0;
 out->unk0=real(c->norm[0]);out->unk4=real(c->norm[1]);out->unk8=real(c->norm[2]);*length=real(c->norm[3]);*reciprocal=real(c->norm[4]);return 1;
}
__attribute__((noinline,noclone)) void func_15145974(struct17*in,f32*yaw,f32*pitch){
 struct17*rotation=(struct17*)pitch;orientations++;
 if(!c->status||normals!=1||orientations!=1||models||copies||callbacks||yaw!=&rotation->unk4)error=3;
 if(repr(in->unk0)!=c->orientation[0]||repr(in->unk4)!=c->orientation[1]||repr(in->unk8)!=c->orientation[2])error=4;
 *yaw=in->unk0*0.25f;*pitch=in->unk8+0.5f;
 if(c->mutate&2){in->unk0+=0.5f;in->unk4+=1.0f;in->unk8+=1.5f;D_800A5480.unk0=(f32)(c->sample+1)*0.25f;D_800A5480.unk4=(f32)(c->sample+2)*0.25f;D_800A5480.unk8=(f32)(c->sample+3)*0.25f;}
}
__attribute__((noinline,noclone)) void *func_1513264C(u8*packet,s32 resource,s32 value,void*state,s32 bytes,u8 slot,s32 context){
 DirectedModelDescriptor150B0094*d=(void*)packet;u32 v[40],j;models++;
 if(!c->status||normals!=1||orientations!=1||models!=1||copies||callbacks||resource!=3||value!=255||state||bytes!=4||slot!=(u8)c->flags||(u32)context!=c->context)error=5;
 v[0]=repr(d->field00);v[1]=repr(d->field04);v[2]=repr(d->field08);v[3]=repr(d->field0C);
 v[4]=repr(d->rotation.unk0);v[5]=repr(d->rotation.unk4);v[6]=repr(d->rotation.unk8);
 v[7]=repr(d->scale.unk0);v[8]=repr(d->scale.unk4);v[9]=repr(d->scale.unk8);
 v[10]=repr(d->position.unk0);v[11]=repr(d->position.unk4);v[12]=repr(d->position.unk8);
 v[13]=repr(d->velocity.unk0);v[14]=repr(d->velocity.unk4);v[15]=repr(d->velocity.unk8);
 v[16]=repr(d->angularVelocity.unk0);v[17]=repr(d->angularVelocity.unk4);v[18]=repr(d->angularVelocity.unk8);v[19]=repr(d->field4C);
 v[20]=d->flags;v[21]=(u16)d->duration;v[22]=d->resource;v[23]=d->field58;v[24]=(u32)d->spatialLeaf;
 v[25]=d->field60;v[26]=d->field61;v[27]=d->field62;v[28]=d->field63;v[29]=d->field64;v[30]=d->field65;v[31]=d->field66;v[32]=d->field67;v[33]=d->field68;
 v[34]=d->field6A;v[35]=d->field6C;v[36]=d->field70;v[37]=(u16)d->field72;v[38]=(u16)d->field74;v[39]=d->field78;
 for(j=0;j<40;j++)if(v[j]!=c->descriptor[j])error=6;
 if(c->mutate&1){first.unk0=73.5f;D_8009F7D8=0.875f;}return c->allocated?&actor:NULL;
}
__attribute__((noinline,noclone)) void *memcpy(void*destination,const void*source,size_t n){u32 i;copies++;
 if(!c->status||!c->allocated||models!=1||copies!=1||callbacks||destination!=&actor.attached||n!=4){error=7;return destination;}
 if(*(const u32*)source!=0)error=8;
 for(i=0;i<n;i++)((u8*)destination)[i]=((const u8*)source)[i];return destination;
}
__attribute__((noinline,noclone)) u8 *func_151B7328(const void*source,u8 index,s32 bytes,u8 priority,s32 context){
 DirectedModelPayload150B0094*p=(DirectedModelPayload150B0094*)source;callbacks++;
 if(!c->status||!c->allocated||models!=1||copies!=1||callbacks!=1||index!=1||bytes!=8||priority!=(u8)c->flags||(u32)context!=c->context||p->owner!=(u8*)&actor||p->zero||actor.attached!=NULL)error=9;
 if(c->mutate&2){p->owner=(u8*)&other;actor.attached=(u8*)&other;}return c->callback?record:NULL;
}
static u32 run(void){u32 i,j,expected;static const u32 defaults[]={SCALAR,VECTOR};
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  c=&cases[i];normals=orientations=models=copies=callbacks=error=0;
  first.unk0=real(c->initial[0]);first.unk4=real(c->initial[1]);first.unk8=real(c->initial[2]);second.unk0=real(c->initial[3]);second.unk4=real(c->initial[4]);second.unk8=real(c->initial[5]);
  D_8009F7D8=real(defaults[0]);D_800A5480.unk0=real(defaults[1]);D_800A5480.unk4=real(defaults[2]);D_800A5480.unk8=real(defaults[3]);
  for(j=0;j<sizeof(actor);j++)((u8*)&actor)[j]=(u8)(j*13+c->sample*29+90);actor.attached=oldRecord;
  for(j=0;j<sizeof(actor);j++)beforeActor[j]=((u8*)&actor)[j];
  func_150B0094(&first,c->alias?&first:&second,(u8)c->flags,(s32)c->context);
  if(error)return 10+error;
  expected=c->status&&c->allocated;if(normals!=1||orientations!=c->status||models!=c->status||copies!=expected||callbacks!=expected)return 20;
  if(actor.attached!=(expected?(c->callback?record:NULL):oldRecord))return 21;
  if(repr(first.unk0)!=c->final[0]||repr(first.unk4)!=c->final[1]||repr(first.unk8)!=c->final[2]||repr(D_8009F7D8)!=c->final[3]||repr(D_800A5480.unk0)!=c->final[4]||repr(D_800A5480.unk4)!=c->final[5]||repr(D_800A5480.unk8)!=c->final[6])return 22;
  for(j=0;j<sizeof(actor);j++)if(!(j>=0x170&&j<0x174)&&((u8*)&actor)[j]!=beforeActor[j])return 23;
 }
 return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    harness=harness.replace('ROWS',',\n'.join(rows)).replace('SCALAR','0x%Xu'%scalar).replace('VECTOR',','.join('0x%Xu'%v for v in vector))
    return root,harness,len(rows)

def run_native(root,harness,label,opt):
    paths=[]
    for suffix,text in(('root',root),('caller',harness)):
        p=O/(label+'-'+suffix+'.c');assert not p.exists();p.write_text(text);paths.append(p)
    exe=O/(label+'.bin');assert not exe.exists();q=subprocess.run(native_command(opt)+['-fstrict-aliasing','-flto',*(str(p)for p in paths),'-o',str(exe)],cwd=R,capture_output=True,text=True)
    (O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit_code=q.returncode,executable_SHA256=sha(exe),source_SHA256=[sha(p)for p in paths])

def main():
    dest=O/'native-v12.json';assert not dest.exists();assert json.loads((O/'guest-v13.json').read_bytes())['passed'];root,harness,count=prepare()
    results=[run_native(root,harness,'native-v12-'+p[1:],p)for p in('-O0','-O2','-O3')];assert all(v['exit_code']==0 for v in results),results
    report=dict(passed=True,cases_per_profile=count,executions=count*3,profiles=results,SDK32_separate_root_and_caller_units=True,strict_aliasing_LTO_trap_UBSan=True,
        real_vectors_descriptor_payload_actor_pointer_field_and_valid_return_objects=True,defined_descriptor_members_only=True,
        zero_direction_model_failure_NULL_callback_and_aliases_checked=True,all256_flag_bytes_and_full32_contexts_checked=True,
        live_start_global_timing_and_callback_payload_mutation_checked=True,five_services_bounded_here=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
