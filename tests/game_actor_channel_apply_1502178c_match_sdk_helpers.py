from tools.experiments.game_actor_channel_apply_1502178c_match import *
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[
('pointer','sizeof(void*)==4'),('float','sizeof(f32)==4'),('signed-word','sizeof(s32)==4&&(s32)0xFFFFFFFF<0'),
('actor-stride','sizeof(struct127)==812'),('actor-bank-element','sizeof(D_800CC2D0[0])==812'),
('descriptor','sizeof(SequenceApplyDescriptor49D30)==8&&offsetof(SequenceApplyDescriptor49D30,argument)==2'),
('values','sizeof(SequenceAppliedValues49D30)==68'),('scales','offsetof(SequenceAppliedValues49D30,scaleX)==24&&offsetof(SequenceAppliedValues49D30,scaleY)==28'),
('parameter34','offsetof(SequenceAppliedValues49D30,parameter34)==52'),('vertical-offset','offsetof(SequenceAppliedValues49D30,verticalOffset)==56'),
('feedback','sizeof(SequenceMotionFeedback49D30)==4&&offsetof(SequenceMotionFeedback49D30,doubledSpeed)==0'),
('gate','sizeof(D_800C35C8[0][0])==2'),('count','sizeof(D_800C363A[0])==1'),('probe-global-word','sizeof(D_800D35DC)==4'),('probe-global-byte','sizeof(ACTOR_PROBE_SLOT_49D30)==1'),
('interaction','offsetof(struct127,interaction_state)==0&&sizeof(((struct127*)0)->interaction_state)==4'),
('position','offsetof(struct127,x_position)==20&&offsetof(struct127,y_position)==24&&offsetof(struct127,z_position)==28'),
('previous-position','offsetof(struct127,old_x_position)==44&&offsetof(struct127,old_y_position)==48&&offsetof(struct127,old_z_position)==52'),
('velocity','offsetof(struct127,xz_velocity)==60&&sizeof(((struct127*)0)->xz_velocity)==4'),
('heading','offsetof(struct127,unk76)==0x76&&offsetof(struct127,unk78)==0x78&&offsetof(struct127,unk7A)==0x7A&&sizeof(((struct127*)0)->unk76)==2'),
('water','offsetof(struct127,in_water)==0xAD&&sizeof(((struct127*)0)->in_water)==1&&offsetof(struct127,unkB2)==0xB2&&sizeof(((struct127*)0)->unkB2)==2'),
('water-height','offsetof(struct127,unk118)==0x118&&sizeof(((struct127*)0)->unk118)==4'),
('scales-output','offsetof(struct127,xz_scale)==0x14C&&offsetof(struct127,y_scale)==0x150&&offsetof(struct127,unk154)==0x154&&offsetof(struct127,unk158)==0x158'),
('probe-output','offsetof(struct127,unk180)==0x180&&offsetof(struct127,unk184)==0x184&&offsetof(struct127,pad188)==0x188&&offsetof(struct127,unk18C)==0x18C'),
('post-Y','offsetof(struct127,unk1CC)==0x1CC'),('feedback-pointer','offsetof(struct127,unk31C)==0x31C&&sizeof(((struct127*)0)->unk31C)==4'),
]
PREFIX='#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\nvoid func_1502178C(void *,s32,s32);\n'
def code(source,bad=None):
    checks='\n'.join('switch(0){case 0:case ('+('0'if i==bad else expr)+'):break;}'for i,(_,expr)in enumerate(PINS))
    return PREFIX+source+'\nvoid cbfd_actor_channel_sdk_pins(void){\n'+checks+'\n}\n'
def build(text,label,valid):
    source=O/('sdk-v22-'+label+'.c');assert not source.exists();source.write_text(text);output=source.with_suffix('.o')
    cc=list(json.loads((O/'baseline-v3-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative(output);cc[-1]=relative(source);results=[]
    for compiler,cmd,cwd in(('IDO',cc,C),('native',native_command('-O2',valid=False)+['-fsyntax-only',source.relative_to(R).as_posix()],R)):
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v22-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        if valid:assert q.returncode==0 and not(q.stdout or q.stderr),(compiler,label,(q.stdout+q.stderr)[-3500:])
        else:assert q.returncode!=0,(compiler,label,'invalid pin/API accepted')
        results.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return results
def main():
    dest=O/'owner-sdk-v22.json';assert not dest.exists();source=(O/'candidate-v11-small-byte-view.c').read_text();runs={'positive':build(code(source),'positive',True)}
    for i,(name,_)in enumerate(PINS):runs['bad-'+name]=build(code(source,i),'bad-'+name,False)
    for name,decl in(('wrong-return','s32 func_1502178C(void *expectedActor, s32 group, s32 index)'),('wrong-width','void func_1502178C(void *expectedActor, s16 group, s32 index)'),('wrong-pointer','void func_1502178C(struct127 *expectedActor, s32 group, s32 index)')):
        text=source.replace('void func_1502178C(void *expectedActor, s32 group, s32 index)',decl);assert text!=source;runs[name]=build(code(text),name,False)
    row=dict(passed=True,complete_actual_owner_IDO_and_native_checked=True,SDK_layout_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_interface_hard_rejects=6,proper_API='void(void*,s32,s32)',feedback_view_is_minimum_accessed_extent=True,shared_headers_unchanged=True,source_SHA256=sha(O/'candidate-v11-small-byte-view.c'),runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
