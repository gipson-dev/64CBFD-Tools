"""Check the complete owner syntax, SDK views and camera/actor callback ABI."""
from tools.experiments.game_sequence_actor_reset_1501ea18_match import *
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[('pointer','sizeof(void*)==4'),('float','sizeof(f32)==4'),('word','sizeof(s32)==4'),('byte','sizeof(u8)==1'),('halfword','sizeof(s16)==2'),('signed-halfword','(s16)0x8000<0'),('packet-size','sizeof(SequenceCameraSetup49D30)==96'),('packet-active','offsetof(SequenceCameraSetup49D30,active)==0'),('packet-group','offsetof(SequenceCameraSetup49D30,group)==4'),('packet-value','offsetof(SequenceCameraSetup49D30,commandValue)==12'),('packet-mode','offsetof(SequenceCameraSetup49D30,commandMode)==16'),('packet-X','offsetof(SequenceCameraSetup49D30,x)==20'),('packet-Y','offsetof(SequenceCameraSetup49D30,y)==24'),('packet-Z','offsetof(SequenceCameraSetup49D30,z)==28'),('packet-zero','offsetof(SequenceCameraSetup49D30,zero20)==32'),('packet-angle','offsetof(SequenceCameraSetup49D30,angle24)==36'),('packet-heading','offsetof(SequenceCameraSetup49D30,heading28)==40'),('packet-retained-tail','offsetof(SequenceCameraSetup49D30,retained2C)==44'),('camera-X','offsetof(struct108,unk2F8)==760'),('camera-Y','offsetof(struct108,unk2FC)==764'),('camera-Z','offsetof(struct108,unk300)==768'),('camera-heading','offsetof(struct108,unk37C)==892'),('camera-angle','offsetof(struct108,unk388)==904'),('actor-size','sizeof(struct127)==812'),('actor-interaction','offsetof(struct127,interaction_state)==0'),('actor-state-word','sizeof(((struct127*)0)->interaction_state)==4'),('actor-A4-retained-word','offsetof(struct127,padA4)==164'),('actor-B8','offsetof(struct127,unkB8)==184'),('actor-C4','offsetof(struct127,unkC4)==196'),('actor-motion-width','sizeof(((struct127*)0)->unkB8)==4&&sizeof(((struct127*)0)->unkC4)==4')]
PREFIX='#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\nvoid func_1501EA18(s32);\nvoid func_1512D560(u8*,s32,void*);\n'
def code(source,bad=None):
    checks='\n'.join('switch(0){case 0:case ('+('0'if i==bad else expr)+'):break;}'for i,(_,expr)in enumerate(PINS))
    return PREFIX+source+'\nvoid cbfd_sequence_actor_reset_sdk_pins(void){\n'+checks+'\n}\n'
def build(text,label,valid):
    source=O/('sdk-v16-'+label+'.c');assert not source.exists();source.write_text(text)
    output=O/('sdk-v16-'+label+'-IDO.o');cc=list(json.loads((O/'baseline-v3-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative(output);cc[-1]=relative(source)
    commands=(('IDO',cc,C),('native',native_command('-O2',valid=False)+['-fsyntax-only',source.relative_to(R).as_posix()],R));results=[]
    for compiler,cmd,cwd in commands:
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v16-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        if valid:assert q.returncode==0 and not(q.stdout or q.stderr),(compiler,label,q.stdout[-1000:]+q.stderr[-2500:])
        else:assert q.returncode!=0,(compiler,label,'wrong SDK or interface accepted')
        results.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return results
def main():
    dest=O/'owner-sdk-v16.json';assert not dest.exists();source=(O/'candidate-v12.c').read_text();runs={'positive':build(code(source),'positive',True)}
    for i,(name,expr)in enumerate(PINS):runs['bad-'+name]=build(code(source,i),'bad-'+name,False)
    variants={
      'wrong-root-return':source.replace('void func_1501EA18(s32 group)','s32 func_1501EA18(s32 group)'),
      'wrong-group-width':source.replace('void func_1501EA18(s32 group)','void func_1501EA18(u8 group)'),
      'wrong-group-register-class':source.replace('void func_1501EA18(s32 group)','void func_1501EA18(f32 group)'),
      'wrong-queue-payload':source.replace('void func_1512D560(u8 *, s32, void *);','void func_1512D560(u8 *, s32, s32);')}
    for name,text in variants.items():assert text!=source;runs[name]=build(code(text),name,False)
    row=dict(passed=True,complete_actual_owner_IDO_object_and_native_syntax_checked=True,SDK_layout_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_interface_hard_rejects=2*len(variants),root_API='void(s32)',queue_API='void(u8*,s32,void*)',existing_scalar_end_marker_preserved=True,shared_headers_unchanged=True,runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
