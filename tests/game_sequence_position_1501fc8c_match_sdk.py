"""Compile complete owner source, SDK layout pins and conflicting ABI controls."""
from tools.experiments.game_sequence_position_1501fc8c_match import *
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[('pointer-width','sizeof(void*)==4'),('float-width','sizeof(f32)==4'),('word-width','sizeof(s32)==4'),('signed-word','(s32)0x80000000<0'),('count-width','sizeof(u16)==2'),('unsigned-count','(u16)0xFFFF>0'),('key-size','sizeof(SequenceFrameKey49D30)==8'),('key-flag-offset','offsetof(SequenceFrameKey49D30,flag)==6'),('key-flag-width','sizeof(((SequenceFrameKey49D30*)0)->flag)==2'),('runtime-size','sizeof(SequenceRuntime49D30)==64'),('duration-offset','offsetof(SequenceRuntime49D30,duration)==0'),('duration-width','sizeof(((SequenceRuntime49D30*)0)->duration)==4'),('items-offset','offsetof(SequenceRuntime49D30,items)==4'),('times-offset','offsetof(SequenceRuntime49D30,scratch)==56'),('group-row-width','sizeof(D_800C3868[0])==120'),('point-triplet-width','sizeof(f32[3])==12')]
PREFIX='#include <ultra64.h>\n#include <stddef.h>\nvoid func_1501FC8C(s32,f32,f32*,f32*,f32*,s32);\ns32 func_1501F72C(s32,f32,f32(*)[3],s32,s32*);\n'
def code(source,bad=None):
    checks='\n'.join('switch(0){case 0:case ('+('0'if i==bad else expr)+'):break;}'for i,(_,expr)in enumerate(PINS))
    return PREFIX+source+'\nvoid cbfd_sequence_position_sdk_pins(void){\n'+checks+'\n}\n'
def build(text,label,valid):
    source=O/('sdk-v18-'+label+'.c');assert not source.exists();source.write_text(text)
    cc=list(json.loads((O/'baseline-v6-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative((O/('sdk-v18-'+label+'-IDO.o')));cc[-1]=relative(source)
    commands=(('IDO',cc,C),('native',native_command('-O2',valid=False)+['-fsyntax-only',source.relative_to(R).as_posix()],R));results=[]
    for compiler,cmd,cwd in commands:
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v18-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        if valid:assert q.returncode==0 and not(q.stdout or q.stderr),(compiler,label,q.stdout[-1000:]+q.stderr[-3000:])
        else:assert q.returncode!=0,(compiler,label,'incorrect layout/interface accepted')
        results.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return results
def main():
    dest=O/'owner-sdk-v18.json';assert not dest.exists();source=(O/'candidate-v8.c').read_text();runs={'positive':build(code(source),'positive',True)}
    for i,(name,expr)in enumerate(PINS):runs['bad-'+name]=build(code(source,i),'bad-'+name,False)
    variants={
      'wrong-return':source.replace('void func_1501FC8C(s32 index','s32 func_1501FC8C(s32 index'),
      'wrong-percentage-ABI':source.replace('void func_1501FC8C(s32 index, f32 percentage','void func_1501FC8C(s32 index, f64 percentage'),
      'wrong-final-group':source.replace('f32 *outZ, s32 group)','f32 *outZ, u16 group)'),
      'wrong-helper-point-stride':source.replace('f32 (*points)[3], s32 group, s32 *frame)','f32 *points, s32 group, s32 *frame)'),
      'wrong-helper-return':source.replace('s32 func_1501F72C(s32 index','void func_1501F72C(s32 index')}
    for name,text in variants.items():assert text!=source;runs[name]=build(code(text),name,False)
    row=dict(passed=True,complete_actual_owner_IDO_object_and_native_syntax_checked=True,SDK_layout_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_interface_hard_rejects=2*len(variants),callback_API='void(s32,f32,f32*,f32*,f32*,s32)',shared_headers_unchanged=True,runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
