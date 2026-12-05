"""Mechanical source repairs and six native SDK32 resource-request bridges."""
from pathlib import Path
import json,re,shutil,subprocess,sys,tempfile
from tools.experiments import game_menu_resource_render_151edbdc_match as p
NAMES=('func_151E89A0','func_151E966C','func_151E9D18','func_151ED90C')
def main():
    old=(p.B/p.SRC).read_text();new=(p.O/'selected-source.c').read_text();checks=[];expressions=[]
    for name in NAMES:
        a,b=p.function_span(old,name);before=old[a:b];a,b=p.function_span(new,name);after=new[a:b]
        transformed=before.replace('func_1510D0EC(&D_D14,','func_1510D0EC((s32)(u32)&D_D14,').replace('func_1510D0EC(&D_D16 + 1,','func_1510D0EC((s32)(u32)(&D_D16 + 1),').replace('func_1510D0EC(resource,','func_1510D0EC((s32)(u32)resource,').replace('owner->active','owner->textureCountdown')
        assert transformed==after,name
        sites=re.findall(r'func_1510D0EC\([^;]+\)',after);expressions.extend(sites);checks.append(dict(function=name,exact_mechanical_transform=True,request_expressions=len(sites)))
    assert len(expressions)==6 and expressions.count('func_1510D0EC((s32)(u32)&D_D14, 0, 3, 0)')==2 and expressions.count('func_1510D0EC((s32)(u32)resource, 0, 3, 0)')==3
    where=p.O/'legacy-native32';assert not(p.O/'legacy-qualification.json').exists();where.mkdir(exist_ok=True);pre='#include <ultra64.h>\nu32 func_1510D0EC(s32,s32*,s32,s32);\nextern u8 D_D14,D_D16;\n'
    body='\n'.join('u32 bridge'+str(i)+'(u8 *resource){s32 texture;texture = '+expr+';return (u32)texture;}'for i,expr in enumerate(expressions))+'\n'
    declarations='\n'.join('u32 bridge'+str(i)+'(u8*);'for i in range(6))+'\n'
    main=r'''
#include "native_runtime.h"
static u8 objects[4][16];static u32 expected,answer,calls;
u32 func_1510D0EC(s32 id,s32*out,s32 priority,s32 retain){if((u32)id!=expected||out||priority!=3||retain)exit(42);calls++;return answer;}
__attribute__((used,externally_visible)) int main(void){u32 i,j,k;u32(*fn[6])(u8*)={bridge0,bridge1,bridge2,bridge3,bridge4,bridge5};const u32 values[4]={0,0x7fffffff,0x80000000,0xffffffff};for(i=0;i<6;i++)for(j=0;j<4;j++)for(k=0;k<4;k++){expected=(i==0||i==3)?0xd14:i==4?0xd17:(u32)&objects[j][k];answer=values[k];calls=0;if(fn[i](&objects[j][k])!=answer||calls!=1)return 42;}return 0;}
'''
    # Pin wrapper classification to actual source occurrence order.
    assert ['D_D14'in x for x in expressions]==[True,False,False,True,False,False]
    assert 'D_D16'in expressions[4]
    (where/'bridge.c').write_text(pre+body);(where/'provider.c').write_text(pre+declarations+main)
    for suffix in('runtime.c','runtime.h'):shutil.copyfile(p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix),where/('native_'+suffix))
    root=Path(tempfile.mkdtemp(prefix='cbfd-n242-bridges-'));flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(where),'-fstrict-aliasing','-fno-builtin','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-Wl,--defsym,D_D14=0xd14','-Wl,--defsym,D_D16=0xd16']
    def run(name,text,opt,lto=False,expected=0):
        src=where/(name+'.c');src.write_text(pre+text);exe=where/(name+'.elf');cmd=flags+[opt]+(['-flto']if lto else[])+[str(src),str(where/'provider.c'),str(where/'native_runtime.c'),'-o',str(exe)];q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(where/(name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(name,q.stderr);dst=root/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);q=subprocess.run([str(dst)],capture_output=True,text=True);assert q.returncode==expected,(name,q.returncode,q.stderr);return dict(profile=name,exit=q.returncode)
    profiles=[run(name,body,opt,lto)for name,opt,lto in(('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))];controls=[]
    for name,bad in(('priority',body.replace(', 0, 3, 0)',', 0, 2, 0)',1)),('resource-word',body.replace('(s32)(u32)resource','(s16)(u32)resource',1))):run('wrong-'+name,bad,'-O2',expected=42);controls.append(name)
    row=dict(mechanical_neighbors=checks,request_bridges=6,cases_per_profile=96,executions=384,profiles=profiles,separate_target_provider_pointer_word_signed_storage_and_u32_return=True,actual_six_source_expressions_executed=True,fixed_D_D14_D_D16_numeric_aliases=True,prior_implicit_declarations_not_executed=True,whole_prior_HUD_renderers_not_claimed_fresh=True,all_26_raw_and_padded_neighbor_payloads_and_bindings_freshly_compared_elsewhere=True,effective_controls=controls,owned_temp_root=str(root),source_installed=False,matching_credit=0);(p.O/'legacy-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
