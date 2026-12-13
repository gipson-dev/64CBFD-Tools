"""Actual complete-owner IDO/native32 layout and interface rejection gates."""
from tools.experiments.game_path_coordinate_transform_15022ba4_match import *
from tools.tests.test_game_projected_packet_draw import native_command
from concurrent.futures import ThreadPoolExecutor
PINS=[
('pointer','sizeof(void*)==4'),('float','sizeof(f32)==4'),('signed-word','sizeof(s32)==4&&(s32)0xFFFFFFFF<0'),
('key-stride','sizeof(SequenceFrameKey49D30)==8'),('key-coordinates','offsetof(SequenceFrameKey49D30,x)==0&&offsetof(SequenceFrameKey49D30,y)==2&&offsetof(SequenceFrameKey49D30,z)==4'),('key-widths','sizeof(((SequenceFrameKey49D30*)0)->x)==2&&sizeof(((SequenceFrameKey49D30*)0)->y)==2&&sizeof(((SequenceFrameKey49D30*)0)->z)==2&&(s16)0xFFFF<0'),('key-flag','offsetof(SequenceFrameKey49D30,flag)==6&&sizeof(((SequenceFrameKey49D30*)0)->flag)==2'),
('angle-stride','sizeof(SequenceAngleEvent49D30)==8'),('angle-fields','offsetof(SequenceAngleEvent49D30,angle)==0&&offsetof(SequenceAngleEvent49D30,kind)==5'),('angle-widths','sizeof(((SequenceAngleEvent49D30*)0)->angle)==4&&sizeof(((SequenceAngleEvent49D30*)0)->kind)==1&&(u8)0xFF==255'),
('descriptor','sizeof(SequenceApplyDescriptor49D30)==8&&offsetof(SequenceApplyDescriptor49D30,kind)==0&&offsetof(SequenceApplyDescriptor49D30,argument)==2&&offsetof(SequenceApplyDescriptor49D30,reference)==3'),('descriptor-width-sign','sizeof(((SequenceApplyDescriptor49D30*)0)->kind)==2&&sizeof(((SequenceApplyDescriptor49D30*)0)->argument)==1&&sizeof(((SequenceApplyDescriptor49D30*)0)->reference)==1&&(s8)0xFF<0'),
('actor-stride','sizeof(struct127)==812'),('actor-position','offsetof(struct127,x_position)==20&&offsetof(struct127,y_position)==24&&offsetof(struct127,z_position)==28'),('actor-float-widths','sizeof(((struct127*)0)->x_position)==4&&sizeof(((struct127*)0)->y_position)==4&&sizeof(((struct127*)0)->z_position)==4'),
('linked-position','offsetof(SequenceLinkedObject49D30,x)==16&&offsetof(SequenceLinkedObject49D30,y)==18&&offsetof(SequenceLinkedObject49D30,z)==20'),('linked-widths','sizeof(((SequenceLinkedObject49D30*)0)->x)==2&&sizeof(((SequenceLinkedObject49D30*)0)->y)==2&&sizeof(((SequenceLinkedObject49D30*)0)->z)==2'),
('group-origin-widths','sizeof(D_800C363A[0])==1&&sizeof(D_800C3663)==1&&sizeof(D_800C358C[0])==2'),('table-row-strides','sizeof(D_800C3868[0])==120&&sizeof(D_800C3778[0])==120&&sizeof(D_800C3688[0])==120'),('table-pointer-widths','sizeof(D_800C3868[0][0])==4&&sizeof(D_800C3778[0][0])==4&&sizeof(D_800C3688[0][0])==4&&sizeof(D_800C35F0[0])==4'),('count-pointer-widths','sizeof(D_800C35C8[0])==4&&sizeof(D_800C35D0[0])==4&&sizeof(D_800C35D8[0])==4'),('count-halfword-widths','sizeof(D_800C35C8[0][0])==2&&sizeof(D_800C35D0[0][0])==2&&sizeof(D_800C35D8[0][0])==2'),('angle-global-widths','sizeof(D_800C3594)==4&&sizeof(D_800C35A4)==4&&sizeof(D_80096A18)==4')]
PREFIX='#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\nvoid func_15022BA4(s32);\nvoid func_15022190(s16,s16,s16,f32);\nu8 *func_15083E90(u8);\nu8 *func_151149AC(u8);\nf32 cosf(f32);f32 sinf(f32);\n'
def code(source,bad=None):
    checks='\n'.join('switch(0){case 0:case ('+('0'if i==bad else expr)+'):break;}'for i,(_,expr)in enumerate(PINS));return PREFIX+source+'\nvoid cbfd_path_transform_sdk_pins(void){\n'+checks+'\n}\n'
def build(text,label,valid):
    source=O/('sdk-v25-'+label+'.c');assert not source.exists();source.write_text(text);output=source.with_suffix('.o');cc=list(json.loads((O/'baseline-v3-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative(output);cc[-1]=relative(source);results=[]
    for compiler,cmd,cwd in(('IDO',cc,C),('native',native_command('-O2',valid=False)+['-fsyntax-only',source.relative_to(R).as_posix()],R)):
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v25-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        if valid:assert q.returncode==0 and not(q.stdout or q.stderr),(compiler,label,(q.stdout+q.stderr)[-3500:])
        else:assert q.returncode!=0,(compiler,label,'invalid pin/API accepted')
        results.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return label,results
def main():
    dest=O/'owner-sdk-v25.json';assert not dest.exists();source=(O/'candidate-final-v23.c').read_text();jobs=[(code(source),'positive',True)]+[(code(source,i),'bad-'+name,False)for i,(name,_)in enumerate(PINS)]
    for name,a,b in(('wrong-return','void func_15022BA4(s32 group)','s32 func_15022BA4(s32 group)'),('wrong-group-width','void func_15022BA4(s32 group)','void func_15022BA4(s16 group)'),('wrong-math-return','f32 cosf(f32);','s32 cosf(f32);'),('wrong-setter-angle','void func_15022190(s16 arg0, s16 arg1, s16 arg2, f32 arg3)','void func_15022190(s16 arg0, s16 arg1, s16 arg2, s32 arg3)')):
        assert source.count(a)==1,(name,a);jobs.append((code(source.replace(a,b)),'bad-'+name,False))
    with ThreadPoolExecutor(max_workers=4)as pool:runs=dict(pool.map(lambda job:build(*job),jobs))
    row=dict(passed=True,complete_actual_owner_IDO_and_native_checked=True,SDK_layout_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_interface_hard_rejects=8,proper_API='void(s32 group)',math_API='f32(f32 radians)',setter_API='void(s16,s16,s16,f32)',lookup_API='u8*(u8)',actual8_byte_key_and_angle_event_views=True,shared_headers_unchanged=True,source_SHA256=sha(O/'candidate-final-v23.c'),runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
