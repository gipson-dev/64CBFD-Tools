"""Compile real callback/caller declarations and effective SDK width/layout controls."""
from tools.experiments.game_path_history_wave_151cf120_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import os,re
def prefix(text):
    a=text.index('typedef struct {\n    f32 x, y, z, segmentLength;');z=text.index('/* Clip old path segments',a)
    return '#include <ultra64.h>\n#include "structs.h"\nextern f32 D_800BE9A4;\n'+text[a:z]
def main():
    dest=O/'owner-sdk-v22.json';assert not dest.exists()
    assert json.loads((O/'selection-v26.json').read_bytes())['passed']and json.loads((O/'linked-interface-v5.json').read_bytes())['passed']
    source=O/'candidate-v26.c';raw=O/'candidate-v26-owner.o';text=source.read_text();preamble=prefix(text)
    assert same_functions(raw,O/'baseline-v2-owner.o',(FN,))==51 and normalized_pools(raw)==normalized_pools(O/'baseline-v2-owner.o')
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(s16)==2','sizeof(s8)==1','sizeof(u8)==1','sizeof(f32)==4','((s8)255)==-1','((u8)-1)==255','sizeof(PathHistoryRecord151CF120)==40','sizeof(PathHistoryState151CF120)==40','sizeof(PathHistoryOwner151CF120)==156']
    fields={'PathHistoryRecord151CF120':dict(x=0,y=4,z=8,segmentLength=12,waveOffset=20),'PathHistoryState151CF120':dict(lengthLimit=32,wavePhase=36),'PathHistoryOwner151CF120':dict(capacity=0x25,activeCount=0x2c,first=0x2d,last=0x2e,records=0x94,state=0x98)}
    pins+=['((u32)&((%s*)0)->%s)==%d'%(kind,field,at)for kind,items in fields.items()for field,at in items.items()]
    checks='\nvoid pins(void){'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    parent_text=(B/'conker/src/game/generated_174BF0.c').read_text();parent=definition(parent_text,'func_15147740')
    tables=[re.search(r'^extern s32 \(\*'+n+r'\[\]\)\(u8 \*\);',parent_text,re.M)[0]for n in('D_8008A200','D_8008A23C','D_8008A284')]
    common=preamble+definition(text,FN)+'\n'+'\n'.join(tables)+'\nextern s32 D_800BE9E4;\nvoid func_1516972C(u8 *);\n'+parent+'\ntypedef s32 (*ActualCallback)(u8 *);\nvoid bind(void){ActualCallback cb=func_151CF120;(void)cb;}\n'
    cases={'positive':common+checks,'bad_root_const':common+'\ns32 func_151CF120(const u8 *);\n','bad_root_view':common+'\ns32 func_151CF120(PathHistoryOwner151CF120 *);\n','bad_root_return':common+'\nvoid func_151CF120(u8 *);\n','bad_root_word':common+'\ns32 func_151CF120(u32);\n','bad_registry_view':common+'\nextern s32 (*D_8008A284[])(PathHistoryOwner151CF120 *);\n','bad_sine_double':common+'\nf64 sinf(f64);\n','bad_phase_double':common+'\nextern f64 D_800AB014;\n','bad_amplitude_word':common+'\nextern s32 D_800AB018;\n','bad_rate_double':common+'\nextern f64 D_800AB01C;\n','bad_float_clock_int':common+'\nextern s32 D_800BE9A4;\n','bad_parent_clock_int':common+'\nextern int D_800BE9E4;\n'}
    for i,p in enumerate(pins):cases['bad_pin_%02d'%i]=common+checks.replace(p,'('+p+')==0',1)
    cc=next(row for row in json.loads((O/'candidate-v26-commands.json').read_bytes())['executed_raw_stages']if row[0].endswith('/cc'));results=[]
    for label,flags,cwd in(('ido',cc[:cc.index('-o')],C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=2','-fno-diagnostics-show-caret','-c'],R)):
        for name,body in cases.items():
            p=O/('abi-v22-'+label+'-'+name+'.c');assert not p.exists();p.write_text(body);obj=p.with_suffix('.o');rel=lambda value:Path(os.path.relpath(value,cwd)).as_posix()
            q=subprocess.run(flags+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(name=='positive'),(label,name,(q.stdout+q.stderr)[-3000:])
            if name=='positive':assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3000:]
            results.append(dict(compiler=label,case=name,exit=q.returncode))
    row=dict(passed=True,SDK_pins=len(pins),effective_incompatible_rejects=2*(len(cases)-1),actual_typed_u8_callback_and_complete_C_parent_compiled=True,actual_root_signature='s32(u8 *)',actual_registry_entries=8,actual_registry_index=3,SDK_prefix_SHA256=hashlib.sha256(preamble.encode()).hexdigest(),whole_raw_owner_functions=52,other51_functions_and_pools_fixed=True,source_SHA256=sha(source),raw_SHA256=sha(raw),compiles=results,native_execution_and_full_image_gates_pending=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
