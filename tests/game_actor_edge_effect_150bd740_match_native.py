"""SDK32 root/caller units with real point arrays and live retained output views."""
from tools.tests.game_actor_edge_effect_150bd740_match_guest import *
from tools.experiments.game_remaining_donor_candidates import body
from tools.tests.test_game_projected_packet_draw import native_command
def native_cases():
    from dataclasses import replace
    seen=set()
    for c in cases():
        c=replace(c,phase=0)
        if c not in seen:seen.add(c);yield c
def prepare():
    source=(O/'candidate-v24.c').read_text();start=source.index('typedef struct { f32 axis[3]; } EdgeEffectPoint150BD740;')
    stop=source.index('/* Transform three four-point sets',start)
    header='#include <ultra64.h>\n'+source[start:stop]+'\nf32 func_150ADA68(void);\nvoid func_150BD740(u8*,u8,s32);\n'
    root=header+'\n'+body(source,FN)+'\n';rows=[]
    for c in native_cases():
        m=fixture(c);v=reference(m,c);trans=[];lines=[]
        for target,args in v['calls']:
            if target==TRANS:
                i=len(trans);trans.append('{%s}'%','.join('0x%Xu'%x for x in(*v['points'][i],int(args[2]==MATRICES[1]))))
            elif target==LINE:
                i=len(lines);lines.append('{%s}'%','.join('0x%Xu'%x for x in(*args[:10],args[11],*v['lines'][i])))
        final=[read(v['memory'],base+4*i)for base in INPUTS for i in range(12)]
        final_matrix=read(v['memory'],ACTOR+0x1d4)
        fields=(c.present,c.matrix,c.flags,U(c.mode),c.sample,c.pattern,c.mutate,int(bool(trans)),MATRICES.index(final_matrix)+1 if final_matrix else 0)
        rows.append('{%s,{%s},{%s},{%s}}'%(','.join('0x%Xu'%x for x in fields),','.join(trans)or'{0}',','.join(lines)or'{0}',','.join('0x%Xu'%x for x in final)))
    harness=header+r'''
typedef char point_size[sizeof(EdgeEffectPoint150BD740)==12?1:-1];
typedef struct {u8 retained[0x1D4];u8*matrix;} NativeActor150BD740;
typedef char matrix_offset[__builtin_offsetof(NativeActor150BD740,matrix)==0x1D4?1:-1];
struct Case {u32 present,matrix,flags,mode,sample,pattern,mutate,active,finalMatrix;u32 transforms[12][4],lines[2][14],final[36];};
static const struct Case cases[]={ROWS};
EdgeEffectPoint150BD740 D_8009FF40[4],D_8009FF70[4],D_8009FFA0[4];
static const u32 retail[36]={RETAIL};
static NativeActor150BD740 actor;static u8 matrices[2][64];
static f32*outputs[12];static const struct Case*c;
static u32 transformCount,randomCount,lineCount,error;
static u32 repr(f32 f){union{f32 f;u32 u;}v;v.f=f;return v.u;}
static f32 real(u32 u){union{f32 f;u32 u;}v;v.u=u;return v.f;}
static EdgeEffectPoint150BD740 *group(u32 i){return i==0?D_8009FF40:i==1?D_8009FF70:D_8009FFA0;}
void func_15143134(f32*input,f32*output,u8*matrix){u32 i=transformCount++,j,second=matrix==matrices[1];
 if(i>=12){error=1;return;}
 if(input!=group(i%3)[i/3].axis)error=2;
 if(matrix!=(u8*)matrices[c->transforms[i][3]])error=3;
 for(j=0;j<3;j++)if(repr(input[j])!=c->transforms[i][j])error=4;
 outputs[i]=output;
 if(i>=3&&(u32)output!=(u32)outputs[i%3]+(i/3)*12)error=5;
 output[0]=input[0]+(second?-1.5f:3.25f);
 output[1]=input[1]*(second?-2.0f:0.5f);
 output[2]=input[2]-(second?7.5f:-4.0f);
 if(c->mutate){actor.matrix=matrices[(i+1)&1];group((i+1)%3)[(i/3+1)%4].axis[0]=(f32)((s32)i-5)*1.25f;}
}
f32 func_150ADA68(void){static const u32 values[]={0,0x80000000u,0x3F000000u,0x3F7FFFFFu,0x3F800000u};u32 i=randomCount++;
 if(transformCount!=12||i>=2){error=6;return 0;}
 if(c->mutate&&i==0){outputs[9][0]=13.0f;outputs[10][1]=-17.0f;outputs[11][2]=19.0f;}
 return real(values[(c->sample+i)%5]);
}
void func_1514C470(f32 x,f32 y,f32 z,f32 endX,f32 endY,f32 endZ,f32 count,s32 selector,s32 arg8,f32 arg9,void*context,u8 flags){
 u32 i=lineCount++,j,values[14];f32 *direction=context;
 if(i>=2||transformCount!=12||randomCount!=i+1){error=7;return;}
 values[0]=repr(x);values[1]=repr(y);values[2]=repr(z);values[3]=repr(endX);values[4]=repr(endY);values[5]=repr(endZ);
 values[6]=repr(count);values[7]=(u32)selector;values[8]=(u32)arg8;values[9]=repr(arg9);values[10]=flags;
 for(j=0;j<3;j++)values[11+j]=repr(direction[j]);
 for(j=0;j<14;j++)if(values[j]!=c->lines[i][j])error=8;
 if(c->mutate&&i==0){outputs[0][2]=-23.0f;outputs[10][0]=29.0f;outputs[11][1]=31.0f;}
}
static u32 run(void){u32 i,j,k;
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  c=&cases[i];transformCount=randomCount=lineCount=error=0;
  for(j=0;j<12;j++)outputs[j]=NULL;
  for(j=0;j<sizeof(actor.retained);j++)actor.retained[j]=(u8)(j*13+c->pattern*29+90);
  actor.matrix=c->matrix?matrices[0]:NULL;
  for(j=0;j<3;j++)for(k=0;k<12;k++){
   u32 index=k/3,axis=k%3;
   group(j)[index].axis[axis]=c->pattern?(f32)((s32)k-5)*(f32)(j+1)*(c->pattern==1?0.125f:-8.0f):real(retail[12*j+k]);
  }
  func_150BD740(c->present?(u8*)&actor:NULL,(u8)c->flags,(s32)c->mode);
  if(error)return 10+error;
  if(transformCount!=(c->active?12u:0u)||randomCount!=(c->active?2u:0u)||lineCount!=(c->active?2u:0u))return 20;
  if(actor.matrix!=(c->finalMatrix?matrices[c->finalMatrix-1]:NULL))return 21;
  for(j=0;j<3;j++)for(k=0;k<12;k++)if(repr(group(j)[k/3].axis[k%3])!=c->final[12*j+k])return 22;
  for(j=0;j<sizeof(actor.retained);j++)if(actor.retained[j]!=(u8)(j*13+c->pattern*29+90))return 23;
 }
 return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    harness=harness.replace('ROWS',',\n'.join(rows)).replace('RETAIL',','.join('0x%Xu'%v for blob in retail_inputs()for v in struct.unpack('>12I',blob)))
    return root,harness,len(rows)
def run_native(root,harness,label,opt):
    paths=[]
    for suffix,text in (('root',root),('caller',harness)):
        p=O/(label+'-'+suffix+'.c');assert not p.exists();p.write_text(text);paths.append(p)
    exe=O/(label+'.bin');assert not exe.exists();command=native_command(opt)+['-fstrict-aliasing','-flto',*(str(p)for p in paths),'-o',str(exe)]
    q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit_code=q.returncode,executable_SHA256=sha(exe),source_SHA256=[sha(p)for p in paths])
def main():
    dest=O/'native-v14.json';assert not dest.exists();assert json.loads((O/'guest-v13.json').read_bytes())['passed']
    root,harness,count=prepare();rows=[run_native(root,harness,'native-v14-'+p[1:],p)for p in ('-O0','-O2','-O3')]
    assert all(row['exit_code']==0 for row in rows),rows
    result=dict(passed=True,cases_per_profile=count,executions=count*3,profiles=rows,SDK32_separate_root_and_caller_units=True,strict_aliasing_LTO_trap_UBSan=True,
        real_point_arrays_and_actor_pointer_field_objects=True,service_retained_parent_output_views_used_only_during_root_lifetime=True,
        all3_root_parameters_and12_mixed_float_line_parameters_checked=True,all12_transform_points_and_live_matrix_reloads_observed=True,
        both_direction_values_and_second_call_reloads_observed=True,no_physical_private_stack_identity_claim=True,
        original_services_bounded_here_actual_provider_and_caller_gates_still_required=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
