from tools.experiments.game_sequence_apply_15020ec4_match import *
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[('pointer','sizeof(void*)==4'),('float','sizeof(f32)==4'),('signed-word','sizeof(s32)==4&&(s32)0xFFFFFFFF<0'),('descriptor','sizeof(SequenceApplyDescriptor49D30)==8'),('signed-reference','offsetof(SequenceApplyDescriptor49D30,reference)==3&&sizeof(((SequenceApplyDescriptor49D30*)0)->reference)==1'),('height','offsetof(SequenceApplyDescriptor49D30,verticalOffset)==4'),('values','sizeof(SequenceAppliedValues49D30)==68'),('parameter34','offsetof(SequenceAppliedValues49D30,parameter34)==52'),('vertical-offset','offsetof(SequenceAppliedValues49D30,verticalOffset)==56'),('parameter40','offsetof(SequenceAppliedValues49D30,parameter40)==64'),('camera-packet','sizeof(SequenceCameraSetup49D30)==96'),('packet-eye','offsetof(SequenceCameraSetup49D30,x)==20'),('packet-focus','offsetof(SequenceCameraSetup49D30,zero20)==32'),('packet-adjustments','offsetof(SequenceCameraSetup49D30,adjustment34)==52'),('linked-access-view','sizeof(SequenceLinkedObject49D30)==140'),('linked-position','offsetof(SequenceLinkedObject49D30,x)==16'),('linked-scale','offsetof(SequenceLinkedObject49D30,scaleX)==44'),('linked-flags','offsetof(SequenceLinkedObject49D30,flags6F)==111'),('linked-intensity','offsetof(SequenceLinkedObject49D30,intensity)==138'),('actor-position','offsetof(struct127,x_position)==20&&offsetof(struct127,z_position)==28'),('camera-flags','offsetof(struct108,unk2C)==44'),('gate-width','sizeof(D_800C35D0[0][0])==2'),('count-width','sizeof(D_800C363A[0])==1')]
PREFIX='#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\nvoid func_15020EC4(s32);\n'
def code(source,bad=None):
    checks='\n'.join('switch(0){case 0:case ('+('0'if i==bad else expr)+'):break;}'for i,(_,expr)in enumerate(PINS))
    return PREFIX+source+'\nvoid cbfd_channel_apply_sdk_pins(void){\n'+checks+'\n}\n'
def build(text,label,valid):
    source=O/('sdk-v10-'+label+'.c');assert not source.exists();source.write_text(text);output=source.with_suffix('.o')
    cc=list(json.loads((O/'baseline-v3-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative(output);cc[-1]=relative(source);results=[]
    for compiler,cmd,cwd in(('IDO',cc,C),('native',native_command('-O2',valid=False)+['-fsyntax-only',source.relative_to(R).as_posix()],R)):
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v10-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        if valid:assert q.returncode==0 and not(q.stdout or q.stderr),(compiler,label,(q.stdout+q.stderr)[-3500:])
        else:assert q.returncode!=0,(compiler,label,'invalid pin/API accepted')
        results.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return results
def main():
    dest=O/'owner-sdk-v10.json';assert not dest.exists();source=(O/'candidate-v8-inline-both-cells.c').read_text();runs={'positive':build(code(source),'positive',True)}
    for i,(name,_)in enumerate(PINS):runs['bad-'+name]=build(code(source,i),'bad-'+name,False)
    for name,decl in(('wrong-return','s32 func_15020EC4(s32 group)'),('wrong-width','void func_15020EC4(s16 group)'),('wrong-sign','void func_15020EC4(u32 group)')):
        text=source.replace('void func_15020EC4(s32 group)',decl);assert text!=source;runs[name]=build(code(text),name,False)
    row=dict(passed=True,complete_actual_owner_IDO_and_native_checked=True,SDK_layout_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_interface_hard_rejects=6,proper_API='void(s32)',linked_view_is_minimum_accessed_extent_not_full_runtime_object=True,shared_headers_unchanged=True,runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
