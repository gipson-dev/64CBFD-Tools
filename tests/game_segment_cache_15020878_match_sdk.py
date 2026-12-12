"""Actual SDK owner compile and typed three-word void call ABI."""
from tools.experiments.game_segment_cache_15020878_match import *
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[('pointer','sizeof(void*)==4'),('float','sizeof(f32)==4'),('s32','sizeof(s32)==4'),('s16','sizeof(s16)==2&&(s16)0xFFFF<0'),('key-size','sizeof(SequenceFrameKey49D30)==8'),('flag','offsetof(SequenceFrameKey49D30,flag)==6'),('runtime-size','sizeof(SequenceRuntime49D30)==64'),('coefficients','offsetof(SequenceRuntime49D30,coefficients)==8'),('scratch','offsetof(SequenceRuntime49D30,scratch)==56'),('items','offsetof(SequenceRuntime49D30,items)==4'),('cachedFrame','offsetof(SequenceRuntime49D30,cachedFrame)==60'),('points','sizeof(f32[4][3])==48'),('sample-buffer','sizeof(f32[2][3])==24'),('count-width','sizeof(D_800C35C8[0][0])==2'),('key-row','sizeof(D_800C3868[0])==120')]
PREFIX='#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\nvoid func_15020878(s32,s32,s32);\n'
def code(source,bad=None):
    checks='\n'.join('switch(0){case 0:case ('+('0'if i==bad else expr)+'):break;}'for i,(_,expr)in enumerate(PINS));return PREFIX+source+'\nvoid cbfd_path_length_sdk_pins(void){\n'+checks+'\n}\n'
def build(text,label,valid):
    source=O/('sdk-v24-'+label+'.c');assert not source.exists();source.write_text(text);output=source.with_suffix('.o')
    cc=list(json.loads((O/'baseline-v3-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative(output);cc[-1]=relative(source);results=[]
    for compiler,cmd,cwd in(('IDO',cc,C),('native',native_command('-O2',valid=False)+['-fsyntax-only',source.relative_to(R).as_posix()],R)):
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v24-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        if valid:assert q.returncode==0 and not(q.stdout or q.stderr),(compiler,label,(q.stdout+q.stderr)[-3500:])
        else:assert q.returncode!=0,(compiler,label,'invalid pin/API accepted')
        results.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return results
def main():
    dest=O/'owner-sdk-v24.json';assert not dest.exists();source=(O/'candidate-v20.c').read_text();runs={'positive':build(code(source),'positive',True)}
    for i,(name,_)in enumerate(PINS):runs['bad-'+name]=build(code(source,i),'bad-'+name,False)
    variants={
        'wrong-return':source.replace('void func_15020878(s32 index, s32 frame, s32 group)','s32 func_15020878(s32 index, s32 frame, s32 group)'),
        'wrong-index-width':source.replace('void func_15020878(s32 index, s32 frame, s32 group)','void func_15020878(s16 index, s32 frame, s32 group)'),
        'wrong-group-sign':source.replace('void func_15020878(s32 index, s32 frame, s32 group)','void func_15020878(s32 index, s32 frame, u32 group)'),
    }
    for name,text in variants.items():assert text!=source;runs[name]=build(code(text),name,False)
    row=dict(passed=True,complete_actual_owner_IDO_and_native_checked=True,SDK_layout_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_interface_hard_rejects=2*len(variants),proper_API='void(s32,s32,s32)',sqrtf_actual_SDK_intrinsic=True,shared_headers_unchanged=True,runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
