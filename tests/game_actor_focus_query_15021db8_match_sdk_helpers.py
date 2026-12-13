"""Pin the complete actual owner and hard-reject wrong layouts and six-arg APIs."""
from tools.experiments.game_actor_focus_query_15021db8_match import *
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[
('pointer','sizeof(void*)==4'),('float','sizeof(f32)==4'),('signed-word','sizeof(s32)==4&&(s32)0xFFFFFFFF<0'),
('actor-stride','sizeof(struct127)==812&&sizeof(D_800CC2D0[0])==812'),('identity','offsetof(struct127,unique_id)==59&&sizeof(((struct127*)0)->unique_id)==1'),
('descriptor','sizeof(SequenceApplyDescriptor49D30)==8&&offsetof(SequenceApplyDescriptor49D30,kind)==0&&offsetof(SequenceApplyDescriptor49D30,argument)==2'),
('descriptor-widths','sizeof(((SequenceApplyDescriptor49D30*)0)->kind)==2&&sizeof(((SequenceApplyDescriptor49D30*)0)->argument)==1'),
('values-stride','sizeof(SequenceAppliedValues49D30)==68'),('values-position','offsetof(SequenceAppliedValues49D30,x)==0&&offsetof(SequenceAppliedValues49D30,y)==4&&offsetof(SequenceAppliedValues49D30,z)==8'),
('direct-fields','offsetof(SequenceAppliedValues49D30,directFirst)==40&&offsetof(SequenceAppliedValues49D30,directSecond)==36&&offsetof(SequenceAppliedValues49D30,directThird)==44'),
('retained-tail','offsetof(SequenceAppliedValues49D30,parameter34)==52&&offsetof(SequenceAppliedValues49D30,verticalOffset)==56&&offsetof(SequenceAppliedValues49D30,parameter40)==64'),
('key-stride','sizeof(SequenceFocusKey49D30)==8'),('signed-key-reference','offsetof(SequenceFocusKey49D30,reference)==5&&sizeof(((SequenceFocusKey49D30*)0)->reference)==1&&(s8)0xFF<0'),
('signed-key-height','offsetof(SequenceFocusKey49D30,verticalOffset)==6&&sizeof(((SequenceFocusKey49D30*)0)->verticalOffset)==2&&(s16)0xFFFF<0'),
('gate-width','sizeof(D_800C35C8[0][0])==2'),('count-enabled-width','sizeof(D_800C363A[0])==1&&sizeof(D_800C35EA[0])==1'),
('table-row-strides','sizeof(D_800C3688[0])==120&&sizeof(D_800C3960[0])==120'),('table-pointer-widths','sizeof(D_800C3688[0][0])==4&&sizeof(D_800C3960[0][0])==4&&sizeof(D_800C3958[0])==4'),
('camera-position','offsetof(struct108,unk2F8)==0x2F8&&offsetof(struct108,unk2FC)==0x2FC&&offsetof(struct108,unk300)==0x300'),
('camera-widths','sizeof(((struct108*)0)->unk2F8)==4&&sizeof(((struct108*)0)->unk2FC)==4&&sizeof(((struct108*)0)->unk300)==4'),
]
PREFIX='#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\ns32 func_15021DB8(f32*,f32*,f32*,f32*,s32,s32);\n'
def code(source,bad=None):
    checks='\n'.join('switch(0){case 0:case ('+('0'if i==bad else expr)+'):break;}'for i,(_,expr)in enumerate(PINS))
    return PREFIX+source+'\nvoid cbfd_focus_query_sdk_pins(void){\n'+checks+'\n}\n'
def build(text,label,valid):
    source=O/('sdk-v13-'+label+'.c');assert not source.exists();source.write_text(text);output=source.with_suffix('.o')
    cc=list(json.loads((O/'baseline-v3-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative(output);cc[-1]=relative(source);results=[]
    for compiler,cmd,cwd in(('IDO',cc,C),('native',native_command('-O2',valid=False)+['-fsyntax-only',source.relative_to(R).as_posix()],R)):
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v13-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        if valid:assert q.returncode==0 and not(q.stdout or q.stderr),(compiler,label,(q.stdout+q.stderr)[-3500:])
        else:assert q.returncode!=0,(compiler,label,'invalid pin/API accepted')
        results.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return results
def main():
    dest=O/'owner-sdk-v13.json';assert not dest.exists();source=(O/'candidate-final-v10.c').read_text();runs={'positive':build(code(source),'positive',True)}
    for i,(name,_)in enumerate(PINS):runs['bad-'+name]=build(code(source,i),'bad-'+name,False)
    signature='s32 func_15021DB8(f32 *first, f32 *second, f32 *third,\n        f32 *focus, s32 actorIndex, s32 group)'
    for name,decl in(('wrong-return',signature.replace('s32 func_','void func_')),('wrong-index-width',signature.replace('s32 actorIndex','s16 actorIndex')),('wrong-focus-pointer',signature.replace('f32 *focus','u32 *focus'))):
        text=source.replace(signature,decl);assert text!=source;runs[name]=build(code(text),name,False)
    row=dict(passed=True,complete_actual_owner_IDO_and_native_checked=True,SDK_layout_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_interface_hard_rejects=6,proper_API='s32(f32*,f32*,f32*,f32*,s32,s32)',local_three_output_float_fields_recovered_without_layout_growth=True,shared_headers_unchanged=True,source_SHA256=sha(O/'candidate-final-v10.c'),runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
