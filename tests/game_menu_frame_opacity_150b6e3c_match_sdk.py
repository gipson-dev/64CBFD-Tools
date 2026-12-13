"""Whole-owner SDK32 record layout and the real void-pointer callback API."""
from tools.experiments.game_menu_frame_opacity_150b6e3c_match import *
from concurrent.futures import ThreadPoolExecutor
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[('pointer','sizeof(void*)==4'),('word','sizeof(s32)==4&&(s32)0xFFFFFFFFU<0'),('half','sizeof(s16)==2&&(s16)0xFFFF<0'),('float','sizeof(f32)==4'),('record','sizeof(SlidingMenuRecord150B6E3C)==0x48')]+[(name,'offsetof(SlidingMenuRecord150B6E3C,'+name+')=='+hex(at))for name,at in(('image',0x10),('frameGate',0x18),('targetY',0x1C),('transitionPhase',0x20),('frameCursor',0x26),('yPosition',0x30),('width',0x3C),('height',0x3E),('callbackIndex',0x40),('frameLimit',0x41),('opacity',0x45))]

def code(source,bad=None,extra=''):
    return '#include <stddef.h>\nvoid func_150B6E3C(void *);\n'+source+'\n'+extra+'\nvoid cbfd_menu_animation_sdk_pins(void){\n'+'\n'.join('switch(0){case 0:case ('+('0'if j==bad else expr)+'):break;}'for j,(_,expr)in enumerate(PINS))+'\n}\n'

def build(text,label,valid):
    p=O/('sdk-v18-'+label+'.c');assert not p.exists();p.write_text(text)
    cc=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative(p.with_suffix('.o'));cc[-1]=relative(p)
    native=native_command('-O2',valid=False)+['-Wno-unused-variable','-fsyntax-only',p.relative_to(R).as_posix()];runs=[]
    for compiler,cmd,cwd in(('IDO',cc,C),('native',native,R)):
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v18-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        assert(q.returncode==0 and not(q.stdout or q.stderr))if valid else q.returncode!=0,(label,compiler,(q.stdout+q.stderr)[-5000:])
        runs.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return label,runs

def main():
    dest=O/'owner-sdk-v18.json';assert not dest.exists()
    assert json.loads((O/'model-v17.json').read_bytes())['passed']and json.loads((O/'interface-v11.json').read_bytes())['passed']
    s=(O/'candidate-v35.c').read_text();runs=dict([build(code(s),'positive',True)])
    jobs=[(code(s,j),'bad-'+name,False)for j,(name,_)in enumerate(PINS)]
    signature='void func_150B6E3C(void *data)';assert s.count(signature)==1
    for name,other in(('return','s32 func_150B6E3C(void *data)'),('integer-argument','void func_150B6E3C(u32 data)'),('double-argument','void func_150B6E3C(f64 data)'),('extra-argument','void func_150B6E3C(void *data,s32 extra)')):
        jobs.append((code(s.replace(signature,other)),'bad-'+name,False))
    for name,extra in(('image-type','extern s32 D_80091918[];'),('tick-width','extern s16 D_800BE9E4;')):jobs.append((code(s,extra=extra),'bad-'+name,False))
    with ThreadPoolExecutor(max_workers=4)as pool:runs.update(dict(pool.map(lambda args:build(*args),jobs)))
    row=dict(passed=True,SDK_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_API_hard_rejects=12,whole_actual_owner_through_both_SDK32_compilers=True,root_API='void(void *)',record_size=72,production_headers_Makefile_and_legacy_neighbors_unchanged=True,SDK_native_only_unchanged_legacy_unused_locals_suppressed=True,existing_no_unroll_three_stage_recipe_retained=True,source_SHA256=sha(O/'candidate-v35.c'),runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)

if __name__=='__main__':main()
