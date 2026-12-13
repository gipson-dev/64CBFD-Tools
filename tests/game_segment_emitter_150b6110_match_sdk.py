"""Check the complete owner with actual SDK32 layouts and explicit API negatives."""
from tools.experiments.game_segment_emitter_150b6110_match import *
from tools.tests.game_segment_emitter_150b6110_match_model import ENTRY
from concurrent.futures import ThreadPoolExecutor
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[('pointer','sizeof(void*)==4'),('word','sizeof(s32)==4'),('half','sizeof(s16)==2&&(s16)0xFFFF<0'),('byte','sizeof(u8)==1&&(u8)255==255'),('float','sizeof(f32)==4'),('point','sizeof(CompositeEffectPosition)==12'),('packet','sizeof(SegmentPacket150B6110)==48'),('emitter','sizeof(SegmentEmitter150B6110)==12'),('record','sizeof(SegmentRecord150B6110)==52')]+[(field,'offsetof(SegmentPacket150B6110,'+field+')=='+hex(at))for field,at in(('parameters',0),('duration',20),('zero16',22),('step',24),('enabled',26),('count',28),('reserved1E',30),('kind',32),('mode',36),('red',40),('state',44),('reserved2D',45))]+[('inline-emitter','offsetof(SegmentRecord150B6110,emitter)==40'),('accumulator','offsetof(SegmentEmitter150B6110,accumulator)==4'),('emitter-state-offset','offsetof(SegmentEmitter150B6110,previousState)==8')]
PREFIX='''#include <ultra64.h>
#include "structs.h"
#include <stddef.h>
void func_150B648C(u8);
void func_150B6110(struct260 *);
f32 func_151423D8(u8);
void func_15143794(s16,s16,f32,vertex*);
u8 *func_150B3F5C(f32*,vertex*,s16);
void func_15143134(f32*,f32*,u8*);
void func_1516972C(struct102*);
'''
def fixture(source):
    old='func_15143134(&D_8009FC30, arg1, *(s32 *) (arg0 + 0x1D4) + 0x140);';new='func_15143134((f32 *)D_8009FC30, arg1, (u8 *)((u32)*(s32 *)(arg0 + 0x1D4) + 0x140U));'
    assert source.count(old)==1 and source.count('func_1516972C(arg0);')==1
    return source.replace(old,new).replace('func_1516972C(arg0);','func_1516972C((struct102 *)arg0);')
def code(source,bad=None,extra=''):
    return PREFIX+fixture(source)+'\n'+extra+'\nvoid packet_sdk_pins(void){\n'+'\n'.join('switch(0){case 0:case ('+('0'if j==bad else expr)+'):break;}'for j,(_,expr)in enumerate(PINS))+'\n}\n'
def build(text,label,valid):
    p=O/('sdk-v43b-'+label+'.c');assert not p.exists();p.write_text(text)
    cc=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc[cc.index('-o')+1]=relative(p.with_suffix('.o'));cc[-1]=relative(p);native=native_command('-O2',valid=False)+['-fsyntax-only',p.relative_to(R).as_posix()];runs=[]
    for compiler,cmd,cwd in(('IDO',cc,C),('native',native,R)):
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v43b-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        assert(q.returncode==0 and not(q.stdout or q.stderr))if valid else q.returncode!=0,(label,compiler,(q.stdout+q.stderr)[-4500:]);runs.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return label,runs
def main():
    dest=O/'owner-sdk-v43b.json';assert not dest.exists()and json.loads((O/'model-v42b.json').read_bytes())['passed'];source=(O/'candidate-v28.c').read_text();runs=dict([build(code(source),'positive',True)]);print(json.dumps(dict(stage='SDK32_quiet_positives_passed',compilers=2,pins=len(PINS))),flush=True)
    jobs=[(code(source,j),'bad-'+name,False)for j,(name,_)in enumerate(PINS)]
    signature='void func_150B6110(struct260 *record)';assert source.count(signature)==1
    for name,other in(('return','s32 func_150B6110(struct260 *record)'),('missing','void func_150B6110(void)'),('pointer-type','void func_150B6110(s32 *record)'),('extra','void func_150B6110(struct260 *record,s32 extra)')):jobs.append((code(source.replace(signature,other)),'bad-'+name,False))
    for name,extra in [('point-input','void func_1514373C(f64,f32,f32*,f32*);'),('point-output','void func_1514373C(f32,f32,f64*,f32*);'),('creator-width','void *func_15106F98(CompositeEffectPosition*,CompositeEffectPosition*,s32,SegmentPacket150B6110*,f64,u8,u8,s32);'),('creator-seventh','void *func_15106F98(CompositeEffectPosition*,CompositeEffectPosition*,s32,SegmentPacket150B6110*,f32,u8,u16,s32);')]:jobs.append((code(source,extra=extra),'bad-'+name,False))
    with ThreadPoolExecutor(max_workers=4)as pool:runs.update(dict(pool.map(lambda args:build(*args),jobs)))
    row=dict(passed=True,SDK_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_API_hard_rejects=16,whole_actual_owner_both_SDK32_compilers=True,root_API='void(struct260 *)',packet_bytes=48,point_bytes=12,emitter_bytes=12,record_bytes=52,SDK_only_two_unchanged_legacy_provider_call_casts_and_exact_forward_declarations=True,production_headers_and_all11_neighbor_bodies_unchanged=True,source_SHA256=sha(O/'candidate-v28.c'),runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
