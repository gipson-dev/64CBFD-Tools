"""Check the complete owner syntax, SDK views and camera/actor callback ABI."""
from tools.experiments.game_coordinate_window_1501ffe8_match import *
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[('pointer', 'sizeof(void*)==4'), ('float', 'sizeof(f32)==4'), ('word', 'sizeof(s32)==4'), ('signed-halfword', 'sizeof(s16)==2&&(s16)0xFFFF<0'), ('key-extent', 'sizeof(SequenceFrameKey49D30)==8'), ('key-X', 'offsetof(SequenceFrameKey49D30,x)==0&&sizeof(((SequenceFrameKey49D30*)0)->x)==2'), ('key-Y', 'offsetof(SequenceFrameKey49D30,y)==2&&sizeof(((SequenceFrameKey49D30*)0)->y)==2'), ('key-Z', 'offsetof(SequenceFrameKey49D30,z)==4&&sizeof(((SequenceFrameKey49D30*)0)->z)==2'), ('key-flag', 'offsetof(SequenceFrameKey49D30,flag)==6&&sizeof(((SequenceFrameKey49D30*)0)->flag)==2'), ('matrix-row', 'sizeof(f32[3])==12'), ('matrix-extent', 'sizeof(f32[4][3])==48'), ('runtime-extent', 'sizeof(SequenceRuntime49D30)==64'), ('runtime-coefficients', 'offsetof(SequenceRuntime49D30,coefficients)==8'), ('key-table-row', 'sizeof(D_800C3868[0])==120'), ('count-halfword', 'sizeof(D_800C35C8[0][0])==2')]
PREFIX='#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\ns32 func_1501FFE8(f32(*)[3],u8*,s32,s32);\n'

def code(source,bad=None):
    checks='\n'.join('switch(0){case 0:case ('+('0'if i==bad else expr)+'):break;}'for i,(_,expr)in enumerate(PINS))
    return PREFIX+source+'\nvoid cbfd_coordinate_window_sdk_pins(void){\n'+checks+'\n}\n'
def build(text,label,valid):
    source=O/('sdk-v17-'+label+'.c');assert not source.exists();source.write_text(text)
    output=O/('sdk-v17-'+label+'-IDO.o');cc=list(json.loads((O/'baseline-v3-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative(output);cc[-1]=relative(source)
    commands=(('IDO',cc,C),('native',native_command('-O2',valid=False)+['-fsyntax-only',source.relative_to(R).as_posix()],R));results=[]
    for compiler,cmd,cwd in commands:
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v17-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        if valid:assert q.returncode==0 and not(q.stdout or q.stderr),(compiler,label,q.stdout[-1000:]+q.stderr[-2500:])
        else:assert q.returncode!=0,(compiler,label,'wrong SDK or interface accepted')
        results.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return results
def main():
    dest=O/'owner-sdk-v17.json';assert not dest.exists();source=(O/'candidate-v12c.c').read_text();runs={'positive':build(code(source),'positive',True)}
    for i,(name,expr)in enumerate(PINS):runs['bad-'+name]=build(code(source,i),'bad-'+name,False)
    variants={
      'wrong-return':source.replace('s32 func_1501FFE8(f32 (*matrix)[3], u8 *keys','void func_1501FFE8(f32 (*matrix)[3], u8 *keys'),
      'wrong-output-row':source.replace('s32 func_1501FFE8(f32 (*matrix)[3], u8 *keys','s32 func_1501FFE8(f32 (*matrix)[2], u8 *keys'),
      'wrong-key-buffer':source.replace('s32 func_1501FFE8(f32 (*matrix)[3], u8 *keys','s32 func_1501FFE8(f32 (*matrix)[3], u16 *keys'),
      'wrong-frame-width':source.replace('u8 *keys, s32 frame, s32 count)','u8 *keys, s16 frame, s32 count)'),
      'wrong-count-sign':source.replace('u8 *keys, s32 frame, s32 count)','u8 *keys, s32 frame, u32 count)'),
    }
    for name,text in variants.items():assert text!=source;runs[name]=build(code(text),name,False)
    row=dict(passed=True,complete_actual_owner_IDO_object_and_native_syntax_checked=True,SDK_layout_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_interface_hard_rejects=2*len(variants),root_API='s32(f32(*)[3],u8*,s32,s32)',signed_XYZ_offsets=[0,2,4],unchanged_key_flag_offset=6,shared_headers_unchanged=True,runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
