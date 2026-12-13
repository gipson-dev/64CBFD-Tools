"""Whole actual SDK32 owner, exact pointer API and rectangle layout controls."""
from tools.experiments.game_white_view_overlay_15172f70_match import *
from concurrent.futures import ThreadPoolExecutor
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[('pointer','sizeof(void*)==4'),('signed-word','sizeof(s32)==4&&(s32)0xFFFFFFFFU<0'),('float','sizeof(f32)==4'),('Gfx','sizeof(Gfx)==8'),('word0','offsetof(Gfx,words.w0)==0'),('word1','offsetof(Gfx,words.w1)==4'),('rectangle','sizeof(OverlayRectangle15172F70)==0x34')]+[(n,'offsetof(OverlayRectangle15172F70,'+n+')=='+hex(a))for n,a in(('top',0x24),('bottom',0x28),('left',0x2C),('right',0x30))]
def code(source,bad=None,extra=''):
    return '#include <ultra64.h>\n#include <stddef.h>\nGfx *func_15172F70(Gfx *);\n'+source+'\n'+extra+'\nvoid overlay_sdk_pins(void){\n'+'\n'.join('switch(0){case 0:case ('+('0'if j==bad else expr)+'):break;}'for j,(_,expr)in enumerate(PINS))+'\n}\n'
def build(text,label,valid):
    p=O/('sdk-v9-'+label+'.c');assert not p.exists();p.write_text(text)
    cc=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative(p.with_suffix('.o'));cc[-1]=relative(p)
    native=native_command('-O2',valid=False)+['-fsyntax-only',p.relative_to(R).as_posix()];runs=[]
    for compiler,cmd,cwd in(('IDO',cc,C),('native',native,R)):
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v9-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        assert(q.returncode==0 and not(q.stdout or q.stderr))if valid else q.returncode!=0,(label,compiler,(q.stdout+q.stderr)[-5000:]);runs.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return label,runs
def main():
    dest=O/'owner-sdk-v9.json';assert not dest.exists()and json.loads((O/'model-v8.json').read_bytes())['passed']
    source=(O/'candidate-v7.c').read_text();runs=dict([build(code(source),'positive',True)])
    jobs=[(code(source,j),'bad-'+name,False)for j,(name,_)in enumerate(PINS)]
    signature='Gfx *func_15172F70(Gfx *commands)';assert source.count(signature)==1
    for name,other in(('return','s32 func_15172F70(Gfx *commands)'),('integer-argument','Gfx *func_15172F70(s32 commands)'),('extra-argument','Gfx *func_15172F70(Gfx *commands,s32 extra)'),('void-return','void func_15172F70(Gfx *commands)')):jobs.append((code(source.replace(signature,other)),'bad-'+name,False))
    for name,extra in(('view-word-width','extern s16 D_800BE628;'),('alpha-type','extern s32 D_800DD2D0;')):jobs.append((code(source,extra=extra),'bad-'+name,False))
    with ThreadPoolExecutor(max_workers=4)as pool:runs.update(dict(pool.map(lambda args:build(*args),jobs)))
    row=dict(passed=True,SDK_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_API_hard_rejects=12,whole_actual_owner_both_SDK32_compilers=True,root_API='Gfx *(Gfx *)',record_size=52,unchanged_production_headers_Makefile_and_three_stage_default_profile=True,source_SHA256=sha(O/'candidate-v7.c'),runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
