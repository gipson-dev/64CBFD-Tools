"""Compile actual SDK layout pins and five conflicting interface controls with both compilers."""
from tools.experiments.game_record_motion_emitter_15008bf0_match import *
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[('pointer-width','sizeof(void*)==4'),('float-width','sizeof(f32)==4'),('word-width','sizeof(s32)==4'),('halfword-width','sizeof(s16)==2'),('signed-halfword','(s16)0x8000<0'),('input-size','sizeof(EffectEmitter15008BF0)==60'),('input-X','__builtin_offsetof(EffectEmitter15008BF0,x)==0'),('input-Y','__builtin_offsetof(EffectEmitter15008BF0,y)==2'),('input-Z','__builtin_offsetof(EffectEmitter15008BF0,z)==4'),('input-radius','__builtin_offsetof(EffectEmitter15008BF0,radius)==6'),('input-angle-C','__builtin_offsetof(EffectEmitter15008BF0,rotationX)==12'),('input-angle-10','__builtin_offsetof(EffectEmitter15008BF0,rotationY)==16'),('input-flags','__builtin_offsetof(EffectEmitter15008BF0,flags)==22'),('input-selector','__builtin_offsetof(EffectEmitter15008BF0,effectKind)==23'),('input-enabled','__builtin_offsetof(EffectEmitter15008BF0,enabled)==27'),('legacy-input-size','sizeof(struct16)==60'),('legacy-selector','__builtin_offsetof(struct16,unk17)==23'),('descriptor-size','sizeof(EmitterMotionFields15008BF0)==80'),('descriptor-position','__builtin_offsetof(EmitterMotionFields15008BF0,positionX)==8'),('descriptor-velocity','__builtin_offsetof(EmitterMotionFields15008BF0,velocityX)==20'),('descriptor-final-word','__builtin_offsetof(EmitterMotionFields15008BF0,field4C)==76'),('submission-size','sizeof(EmitterSubmission15008BF0)==88'),('submission-offset-Z','__builtin_offsetof(EmitterSubmission15008BF0,offsetZ)==4'),('submission-descriptor','__builtin_offsetof(EmitterSubmission15008BF0,descriptor)==8'),('provider-descriptor-size','sizeof(MotionEffectDescriptor15189900)==80'),('provider-position','__builtin_offsetof(MotionEffectDescriptor15189900,positionX)==8'),('provider-velocity','__builtin_offsetof(MotionEffectDescriptor15189900,velocityX)==20')]
# IDO has no GCC offsetof builtin; standard offsetof uses the real SDK definition.
PINS=[(name,expr.replace('__builtin_offsetof','offsetof')) for name,expr in PINS]
PREFIX='#include <ultra64.h>\n#include "structs.h"\n#include <stddef.h>\ns32 func_15008BF0(struct16 *);\n'
CANONICAL='\nvoid func_15143874(s16,f32,f32*,f32*);\nvoid func_15189900(MotionEffectDescriptor15189900*,u8);\n'

def code(source,bad=None):
    checks='\n'.join('switch(0){case 0:case ('+('0' if i==bad else expr)+'):break;}' for i,(name,expr) in enumerate(PINS))
    return PREFIX+source+CANONICAL+'\nvoid cbfd_emitter_sdk_pins(void){\n'+checks+'\n}\n'

def build(text,label,valid):
    source=O/('sdk-v30-'+label+'.c');assert not source.exists();source.write_text(text)
    cc=list(json.loads((O/'baseline-v2-commands.json').read_bytes())['expanded_frozen_recipe'][0]);ido=O/('sdk-v30-'+label+'-IDO.o');cc[cc.index('-o')+1]=relative(ido);cc[-1]=relative(source)
    commands=(('IDO',cc,C),('native',native_command('-O2',valid=False)+['-c',source.relative_to(R).as_posix(),'-o',(O/('sdk-v30-'+label+'-native.o')).relative_to(R).as_posix()],R))
    results=[]
    for compiler,cmd,cwd in commands:
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v30-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        if valid:assert q.returncode==0 and not(q.stdout or q.stderr),(compiler,label,q.stdout[-1500:]+q.stderr[-2500:])
        else:assert q.returncode!=0,(compiler,label,'accepted incorrect SDK or interface')
        results.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return results

def main():
    dest=O/'owner-sdk-v30.json';assert not dest.exists();source=(O/'candidate-v26.c').read_text();runs={}
    runs['positive']=build(code(source),'positive',True)
    for i,(name,expr) in enumerate(PINS):runs['bad-pin-'+name]=build(code(source,i),'bad-pin-'+name,False)
    variants={'wrong-root-return':source.replace('s32 func_15008BF0(struct16 *record)','void func_15008BF0(struct16 *record)'), 'wrong-root-parameter':source.replace('s32 func_15008BF0(struct16 *record)','s32 func_15008BF0(u8 *record)'), 'wrong-root-arity':source.replace('s32 func_15008BF0(struct16 *record)','s32 func_15008BF0(struct16 *record,s32 extra)'), 'wrong-offset-float-ABI':source.replace('void func_15143874(s16, f32, f32 *, f32 *);','void func_15143874(s16, f64, f32 *, f32 *);'), 'wrong-provider-enabled-ABI':source.replace('void func_15189900(MotionEffectDescriptor15189900 *, u8);','void func_15189900(MotionEffectDescriptor15189900 *, u16);')}
    for name,text in variants.items():assert text!=source; runs[name]=build(code(text),name,False)
    row=dict(passed=True,SDK_layout_pins=len(PINS),actual_source_compiled_with_both_compilers=True,quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_typed_interface_hard_rejects=2*len(variants),callback_API='s32(struct16*)',root_one_argument_and_return_type_checked=True,provider_F32_and_U8_interfaces_checked=True,shared_headers_unchanged=True,runs=runs,source_SHA256=sha(O/'candidate-v26.c'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items() if k!='runs'}),flush=True)
if __name__=='__main__':main()
