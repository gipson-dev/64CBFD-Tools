"""Qualify canonical SDK packet layouts, helper declarations and actual caller."""
from tools.experiments.game_linked_trail_sprite_151bc104_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import os
def preamble(text):
    a=text.index('extern s32 D_80082FA0;');b=text.index('/* Submit the gated position effect',a)
    return '#include <ultra64.h>\n#include "structs.h"\n#include <string.h>\n'+text[a:b]
def main():
    dest=O/'owner-sdk-v34.json';assert not dest.exists()and json.loads((O/'selection-v32.json').read_bytes())['passed']
    text=(O/'candidate-v32.c').read_text();prefix=preamble(text);parent=definition((O/'selected-caller-v21.c').read_text(),'func_1506A83C')
    common=prefix+definition(text,FN)+'\n'+parent+'\ntypedef void(*ConstructorABI)(u8*,u8,s32);\ntypedef void(*ParentABI)(s32,s32);\nvoid bind(void){ConstructorABI c=func_151BC104;ParentABI p=func_1506A83C;(void)c;(void)p;}\n'
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(f32)==4','sizeof(size_t)==4','sizeof(u8)==1','sizeof(s8)==1','sizeof(s16)==2','sizeof(Header)==6','sizeof(LinkedPositionRequest151BC104)==28','sizeof(OwnerIdentity151BC104)==8','sizeof(EffectPosition151BC104)==12','sizeof(TrailRequest151BC104)==28','sizeof(TrailState151BC104)==36','((s8)255)==-1','((s32)0xFFFFFFFF)==-1']
    fields={'LinkedPositionRequest151BC104':dict(x=0,y=4,z=8,radius=12,scale=16,lifetime=20,field16=22,field17=23,field18=24,field19=25,retained1A=26),'OwnerIdentity151BC104':dict(owner=0,identity=4,retained5=5),'EffectPosition151BC104':dict(x=0,y=4,z=8),'TrailRequest151BC104':dict(position=0,lifetime=12,mode=14,flags=16,retained14=20,capacity=21,retained16=22),'TrailState151BC104':dict(owner=0,identity=4,retained5=5,position=8,first=20,second=24,minimum=28,maximum=32),'Header':dict(unk0=0,unk1=1,unk2=2,unk4=4,pad5=5)}
    pins+=['((u32)&((%s*)0)->%s)==%d'%(kind,field,at)for kind,items in fields.items()for field,at in items.items()]
    checks='\nvoid pins(void){'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    cases={'positive':common+checks,'bad_root_return':common+'\ns32 func_151BC104(u8*,u8,s32);\n','bad_root_word':common+'\nvoid func_151BC104(s32,u8,s32);\n','bad_root_priority':common+'\nvoid func_151BC104(u8*,s8,s32);\n','bad_parent_return':common+'\ns32 func_1506A83C(s32,s32);\n','bad_parent_float':common+'\nvoid func_1506A83C(f32,s32);\n','bad_first_return':common+'\ns32 func_15134908(void*,s32,u8,s32);\n','bad_first_priority':common+'\nvoid*func_15134908(void*,s32,u16,s32);\n','bad_trail_return':common+'\ns32 func_15147A80(void*,s32,s32,s32,s32,s32,s32,s32,void*,u8,s32);\n','bad_trail_optional':common+'\nu8*func_15147A80(void*,s32,s32,s32,s32,s32,s32,s32,s32,u8,s32);\n','bad_child_header':common+'\nstruct225*func_15163414(u8*,f32*,f32*,f32*,s8,u8,u8,u8,u8,u8,u8,u8,s32,u8,s32);\n','bad_child_axis':common+'\nstruct225*func_15163414(Header*,s32,f32*,f32*,s8,u8,u8,u8,u8,u8,u8,u8,s32,u8,s32);\n','bad_child_kind':common+'\nstruct225*func_15163414(Header*,f32*,f32*,f32*,u8,u8,u8,u8,u8,u8,u8,u8,s32,u8,s32);\n','bad_copy_size':common+'\nvoid*memcpy(void*,const void*,f64);\n','bad_gate_unsigned':common+'\nextern u8 D_8008FD8C;\n'}
    for i,p in enumerate(pins):cases['bad_pin_%02d'%i]=common+checks.replace(p,'('+p+')==0',1)
    cc=next(row for row in json.loads((O/'candidate-v32-commands.json').read_bytes())['executed_raw_stages']if row[0].endswith('/cc'));results=[]
    for label,flags,cwd in(('ido',cc[:cc.index('-o')],C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=2','-fno-diagnostics-show-caret','-c'],R)):
        for name,body in cases.items():
            p=O/('abi-v34-'+label+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(body);rel=lambda path:Path(os.path.relpath(path,cwd)).as_posix()
            q=subprocess.run(flags+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(label,name,(q.stdout+q.stderr)[-3000:])
            if name=='positive':assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3000:]
            results.append(dict(compiler=label,case=name,exit=q.returncode))
    row=dict(passed=True,SDK_pins=len(pins),effective_incompatible_IDO_native_rejects=2*(len(cases)-1),root_API='void(u8*,u8,s32)',actual_parent_API='void(s32,s32)',actual_parent_words=10,actual_first_trail_and_15_argument_child_declarations_qualified=True,canonical_SDK_memcpy_size_type='size_t',Header_bytes=6,trail_state_bytes=36,source_tail_not_enlarged=True,prefix_SHA256=hashlib.sha256(prefix.encode()).hexdigest(),source_SHA256=sha(O/'candidate-v32.c'),source_installed=False,new_matching_credit=0,compiles=results)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
