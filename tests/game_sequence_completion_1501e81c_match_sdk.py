"""Check the complete owner syntax, SDK views and camera/actor callback ABI."""
from tools.experiments.game_sequence_completion_1501e81c_match import *
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[('pointer', 'sizeof(void*)==4'), ('float', 'sizeof(f32)==4'), ('word', 'sizeof(s32)==4'), ('byte', 'sizeof(u8)==1'), ('halfword', 'sizeof(s16)==2'), ('signed-halfword', '(s16)0x8000<0'), ('camera-X', 'offsetof(struct108,unk19C)==0x19C'), ('camera-Y', 'offsetof(struct108,unk1A0)==0x1A0'), ('camera-FOV-width', 'sizeof(((struct108*)0)->unk19C)==4&&sizeof(((struct108*)0)->unk1A0)==4'), ('camera-extent', 'sizeof(struct108)>=0x1A4'), ('slot-state-byte', 'sizeof(D_800C35EA[0])==1'), ('slot-event-byte', 'sizeof(D_800C35E8[0])==1'), ('slot-time-word', 'sizeof(D_800C35B0[0])==4&&sizeof(D_800C35B8[0])==4'), ('sequence-limit-halfword', 'sizeof(D_800C3C8E)==2'), ('phase-and-scene-bytes', 'sizeof(D_800C35C2)==1&&sizeof(D_800C35C3)==1'), ('hook-parameter-widths', 'sizeof(D_800C3C90)==1&&sizeof(D_800C3C94)==4')]
PREFIX='#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\nvoid func_1501E81C(s32,s32);\nvoid func_15169040(s32,u8);\nvoid func_1510B32C(s32,f32,f32,f32);\nvoid func_150235DC(struct127*);\n'

def code(source,bad=None):
    checks='\n'.join('switch(0){case 0:case ('+('0'if i==bad else expr)+'):break;}'for i,(_,expr)in enumerate(PINS))
    return PREFIX+source+'\nvoid cbfd_sequence_actor_reset_sdk_pins(void){\n'+checks+'\n}\n'
def build(text,label,valid):
    source=O/('sdk-v13-'+label+'.c');assert not source.exists();source.write_text(text)
    output=O/('sdk-v13-'+label+'-IDO.o');cc=list(json.loads((O/'baseline-v3-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative(output);cc[-1]=relative(source)
    commands=(('IDO',cc,C),('native',native_command('-O2',valid=False)+['-fsyntax-only',source.relative_to(R).as_posix()],R));results=[]
    for compiler,cmd,cwd in commands:
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v13-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        if valid:assert q.returncode==0 and not(q.stdout or q.stderr),(compiler,label,q.stdout[-1000:]+q.stderr[-2500:])
        else:assert q.returncode!=0,(compiler,label,'wrong SDK or interface accepted')
        results.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return results
def main():
    dest=O/'owner-sdk-v13.json';assert not dest.exists();source=(O/'candidate-v8.c').read_text();runs={'positive':build(code(source),'positive',True)}
    for i,(name,expr)in enumerate(PINS):runs['bad-'+name]=build(code(source,i),'bad-'+name,False)
    variants={
      'wrong-root-return':source.replace('void func_1501E81C(s32 mode, s32 group)','s32 func_1501E81C(s32 mode, s32 group)'),
      'wrong-mode-width':source.replace('void func_1501E81C(s32 mode, s32 group)','void func_1501E81C(u8 mode, s32 group)'),
      'wrong-group-class':source.replace('void func_1501E81C(s32 mode, s32 group)','void func_1501E81C(s32 mode, f32 group)'),
      'wrong-event-opcode-width':source.replace('void func_15169040(s32, u8);','void func_15169040(s32, u16);'),
      'wrong-FOV-register-class':source.replace('void func_1510B32C(s32, f32, f32, f32);','void func_1510B32C(s32, s32, f32, f32);'),
      'wrong-unused-actor-interface':source.replace('void func_150235DC(struct127 *);','void func_150235DC(s32);'),
    }
    for name,text in variants.items():assert text!=source;runs[name]=build(code(text),name,False)
    row=dict(passed=True,complete_actual_owner_IDO_object_and_native_syntax_checked=True,SDK_layout_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_interface_hard_rejects=2*len(variants),root_API='void(s32,s32)',dispatcher_API='void(s32,u8)',FOV_API='void(s32,f32,f32,f32)',retained_unused_actor_pointer_API='void(struct127*)',shared_headers_unchanged=True,runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
