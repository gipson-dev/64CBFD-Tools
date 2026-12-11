"""Check the actual generic dispatcher cast and decoded SDK32 record layouts."""
from tools.experiments.game_scaled_point_endpoints_151b9408_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import os,re

def prefix(text):
    before=text[:text.index('s32 func_151B8DB0')]
    a=text.index('typedef struct {\n    u8 retained00[0x34];');z=text.index('/* Transform the scaled point')
    return before+text[a:z]

def main():
    dest=O/'owner-sdk-v18.json';assert not dest.exists()
    assert json.loads((O/'selection-v17.json').read_bytes())['passed']and json.loads((O/'linked-interface-v16.json').read_bytes())['passed']
    selected=O/'candidate-v17.c';raw=O/'candidate-v17-owner.o';text=selected.read_text()
    assert same_functions(raw,O/'baseline-v6-owner.o',(FN,))==4 and normalized_pools(raw)==normalized_pools(O/'baseline-v6-owner.o')
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(s16)==2','sizeof(f32)==4','sizeof(struct225)==0x34','sizeof(struct226)==0x30','sizeof(AnisotropicMatrixState151B9310)==0x174','sizeof(MatrixWorkspace151B9310)==68','sizeof(ScaledPointLinks151B9408)==12','sizeof(ScaledPointOwner151B9408)==0x24','sizeof(ScaledSegmentEndpoints151B9408)==0x4C']
    fields={
      'AnisotropicMatrixState151B9310':dict(horizontalScale=0x18,verticalScale=0x1c,xPosition=0x38,yPosition=0x3c,zPosition=0x40,zRotation=0x170),
      'MatrixWorkspace151B9310':dict(values=4),
      'ScaledPointOwner151B9408':{'renderRecord':0x14,'links':0x18,'links.state':0x18,'links.segment':0x1c,'links.directionScale':0x20},
      'ScaledPointLinks151B9408':dict(state=0,segment=4,directionScale=8),
      'ScaledSegmentEndpoints151B9408':dict(startX=0x34,startY=0x38,startZ=0x3c,endX=0x40,endY=0x44,endZ=0x48),
      'struct225':dict(unkE=0xe,unkF=0xf,unk10=0x10,unk14=0x14,unk18=0x18),
      'struct226':dict(unkE=0xe,unk10=0x10,unk12=0x12),
    }
    pins+=['((u32)&((%s*)0)->%s)==%d'%(kind,field,offset)for kind,items in fields.items()for field,offset in items.items()]
    checks='\nvoid pins(void){'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    variables=(B/'conker/include/variables.h').read_text();registry=re.search(r'^extern\s+s32\s+\(\*D_8008B0F0\[\]\)\(void\);',variables,re.M);assert registry
    caller=definition((B/'conker/src/game_18D770.c').read_text(),'func_151603FC')
    common=prefix(text)+definition(text,FN)+'\n'+registry[0]+'\nextern s32 D_800BE9E4;\nvoid func_1516972C(void *);\n'+caller+'\ntypedef s32 (*ActualCallback)(struct225 *);\nvoid bind(void){ActualCallback cb=func_151B9408;(void)cb;}\n'
    cases={'positive':common+checks,
      'bad_root_const':common+'\ns32 func_151B9408(const struct225 *);\n',
      'bad_root_old_record':common+'\ns32 func_151B9408(struct102 *);\n',
      'bad_root_void':common+'\nvoid func_151B9408(struct225 *);\n',
      'bad_root_word_arg':common+'\ns32 func_151B9408(u32);\n',
      'bad_registry_typed':common+'\nextern s32 (*D_8008B0F0[])(struct225 *);\n',
      'bad_rotation_double_angle':common+'\nvoid func_150A8050(f32 [4][4],f32,f32,f64);\n',
      'bad_point_double_y':common+'\nvoid func_150A7960(f32 [4][4],f32,f64,f32,f32*,f32*,f32*);\n',
      'bad_point_word_output':common+'\nvoid func_150A7960(f32 [4][4],f32,f32,f32,s32*,f32*,f32*);\n',
      'bad_gain_double':common+'\nextern f64 D_800AA568;\n',
      'bad_parent_clock_int':common+'\nextern int D_800BE9E4;\n'}
    for i,p in enumerate(pins):cases['bad_pin_%02d'%i]=common+checks.replace(p,'('+p+')==0',1)
    cc=next(row for row in json.loads((O/'candidate-v17-commands.json').read_bytes())['executed_raw_stages']if row[0].endswith('/cc'))
    results=[]
    for label,flags,cwd in (('ido',cc[:cc.index('-o')],C),('native',native_command('-O2')+['-Wno-unused-variable','-fno-builtin','-fmax-errors=2','-fno-diagnostics-show-caret','-c'],R)):
        for name,body in cases.items():
            p=O/('abi-v18-'+label+'-'+name+'.c');assert not p.exists();p.write_text(body);obj=p.with_suffix('.o');rel=lambda value:Path(os.path.relpath(value,cwd)).as_posix()
            q=subprocess.run(flags+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(label,name,(q.stdout+q.stderr)[-3000:])
            if name=='positive':assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3000:]
            results.append(dict(compiler=label,case=name,exit=q.returncode))
    report=dict(passed=True,SDK_pins=len(pins),effective_incompatible_rejects=2*(len(cases)-1),actual_generic_table_declaration_and_complete_C_dispatcher_compiled=True,actual_root_signature='s32(struct225 *)',handwritten_point_provider_O32_ABI_pinned_by_literal40_word_receipt=True,legacy_unused_parent_pad_warning_suppressed_native_only=True,whole_raw_owner_functions=5,other_four_functions_bindings_and_pools_fixed=True,source_SHA256=sha(selected),raw_SHA256=sha(raw),compiles=results,guest_native_objects_and_image_gates_pending=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
