"""Compile the selected body, actual caller and canonical factory interfaces."""
from tools.experiments.game_phase_effect_pair_15108850_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import os

def preamble(text):
    a=text.index('typedef struct {\n    u8 field0, field1, field2, pad3;');b=text.index('/* Create asset427/428',a)
    return '#include <ultra64.h>\n#include "structs.h"\n#include <string.h>\n'+text[a:b]

def main():
    dest=O/'owner-sdk-v11.json';assert not dest.exists()and json.loads((O/'selection-v9.json').read_bytes())['passed']
    text=(O/'candidate-v9.c').read_text();parent=definition((B/'conker/src/game_36680.c').read_text(),'func_15009870');prefix=preamble(text)
    common=prefix+definition(text,FN)+'\n'+parent+'\ntypedef void (*ActualConstructor)(s32);\nvoid bind(void){ActualConstructor cb=func_15108850;(void)cb;}\n'
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(size_t)==4','sizeof(f32)==4','sizeof(u8)==1','sizeof(s16)==2','sizeof(EffectDescriptor1513BAE8)==60','sizeof(PhaseEffectState15108850)==36','sizeof(Header)==6','sizeof(PhaseEffectLink135D00)==12','((s32)0xFFFFFFFF)==-1','((size_t)-1)>0']
    fields={'EffectDescriptor1513BAE8':dict(field0=0,field1=1,field2=2,field4=4,field8=8,fieldC=12,field10=16,field14=20,field18=24,field1C=28,field20=32,field24=36,field25=37,field30=48,field34=52,field38=56),'PhaseEffectState15108850':dict(offsetX=0,offsetY=4,phaseX=8,phaseY=12,scale=16,lookupIndex=20,tag=24,retained19=25,countdown=28,active=32,retained21=33),'Header':dict(unk0=0,unk1=1,unk2=2,unk4=4,pad5=5),'PhaseEffectLink135D00':dict(owner=0,header=4)}
    pins+=['((u32)&((%s*)0)->%s)==%d'%(kind,field,at)for kind,items in fields.items()for field,at in items.items()]
    checks='\nvoid pins(void){'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    cases={'positive':common+checks,'bad_root_return':common+'\ns32 func_15108850(s32);\n','bad_root_pointer':common+'\nvoid func_15108850(void*);\n','bad_root_double':common+'\nvoid func_15108850(f64);\n','bad_factory_return':common+'\nvoid *func_1513B5E0(EffectDescriptor1513BAE8 *,u8,s32,u8,s32);\n','bad_factory_descriptor':common+'\ns32 func_1513B5E0(u8 *,u8,s32,u8,s32);\n','bad_factory_mode':common+'\ns32 func_1513B5E0(EffectDescriptor1513BAE8 *,f32,s32,u8,s32);\n','bad_factory_priority':common+'\ns32 func_1513B5E0(EffectDescriptor1513BAE8 *,u8,s32,u16,s32);\n','bad_child_return':common+'\ns32 func_1516037C(Header *,struct226 *,s32,u8,s32);\n','bad_child_header':common+'\nstruct225 *func_1516037C(u8 *,struct226 *,s32,u8,s32);\n','bad_child_owner_word':common+'\nstruct225 *func_1516037C(Header *,u32,s32,u8,s32);\n','bad_copy_size_double':common+'\nvoid *memcpy(void *,const void *,f64);\n','bad_copy_return':common+'\ns32 memcpy(void *,const void *,size_t);\n'}
    for i,p in enumerate(pins):cases['bad_pin_%02d'%i]=common+checks.replace(p,'('+p+')==0',1)
    cc=json.loads((O/'candidate-v9-commands.json').read_bytes())['executed_raw_stages'][0];results=[]
    for label,flags,cwd in(('ido',cc[:cc.index('-o')],C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=2','-fno-diagnostics-show-caret','-c'],R)):
        for name,body in cases.items():
            p=O/('abi-v11-'+label+'-'+name+'.c');assert not p.exists();p.write_text(body);obj=p.with_suffix('.o');rel=lambda path:Path(os.path.relpath(path,cwd)).as_posix()
            q=subprocess.run(flags+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(label,name,(q.stdout+q.stderr)[-3000:])
            if name=='positive':assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3000:]
            results.append(dict(compiler=label,case=name,exit=q.returncode))
    raw=O/'candidate-v9-owner.o';assert same_functions(raw,O/'baseline-v2-owner.o',(FN,))==10 and normalized_pools(raw)==normalized_pools(O/'baseline-v2-owner.o')
    row=dict(passed=True,SDK_pins=len(pins),effective_incompatible_IDO_native_rejects=2*(len(cases)-1),actual_complete_C_parent_and_selected_body_compiled=True,actual_parent_words=9,root_API='void(s32)',canonical_factory_API='s32(EffectDescriptor1513BAE8*,u8,s32,u8,s32)',canonical_child_API='struct225*(Header*,struct226*,s32,u8,s32)',canonical_memcpy_size_type='size_t',prefix_SHA256=hashlib.sha256(prefix.encode()).hexdigest(),source_SHA256=sha(O/'candidate-v9.c'),all10_raw_neighbors_and_pools_fixed=True,native_execution_full_parent_instructions_and_image_gates_pending=True,source_installed=False,new_matching_credit=0,compiles=results)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
