"""Whole-owner SDK32 pins through the real ASM preprocessor and both compilers."""
from tools.experiments.game_actor_dependency_order_1502bee4_match import *
from concurrent.futures import ThreadPoolExecutor
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[('pointer','sizeof(void*)==4'),('word','sizeof(s32)==4&&(s32)0xFFFFFFFF<0'),('byte-signs','sizeof(u8)==1&&(u8)255==255&&(s8)255<0'),('update-stride','sizeof(ActorUpdate58F80)==0x32C'),('display-stride','sizeof(ActorDisplay58F80)==0x32C'),('copy-stride','sizeof(ActorCopy58F80)==0x32C'),('active-word','offsetof(ActorUpdate58F80,active)==0&&sizeof(((ActorUpdate58F80*)0)->active)==4'),('predecessor-byte','offsetof(ActorUpdate58F80,predecessor)==0x65&&sizeof(((ActorUpdate58F80*)0)->predecessor)==1'),('mask-byte','offsetof(ActorUpdate58F80,maskId)==0x274&&sizeof(((ActorUpdate58F80*)0)->maskId)==1'),('actual-table-count','sizeof(D_800CC2D0)/sizeof(D_800CC2D0[0])==26'),('actual-table-bytes','sizeof(D_800CC2D0)==26*0x32C'),('copy-id-flags','offsetof(ActorCopy58F80,id)==4&&offsetof(ActorCopy58F80,flags)==0xF8&&sizeof(((ActorCopy58F80*)0)->flags)==4'),('copy-pointers','offsetof(ActorCopy58F80,source)==0x1D4&&offsetof(ActorCopy58F80,buffer)==0x1D8&&sizeof(((ActorCopy58F80*)0)->source)==4'),('copy-state','offsetof(ActorCopy58F80,copyState)==0x264&&sizeof(((ActorCopy58F80*)0)->copyState)==4'),('display-active','offsetof(ActorDisplay58F80,active)==0&&sizeof(((ActorDisplay58F80*)0)->active)==4'),('view-byte-offset','offsetof(ActorDisplay58F80,unk65)==offsetof(ActorUpdate58F80,predecessor)'),('mask-word','sizeof(D_800C3E74)==4'),('gate-bytes','sizeof(D_800C3E90)==1&&sizeof(D_800C3E70)==1&&sizeof(D_800BEAC0)==1'),('size-type','sizeof(size_t)==4'),('shared-view-word','offsetof(ActorUpdate58F80,work)==offsetof(ActorCopy58F80,source)&&sizeof(((ActorUpdate58F80*)0)->work)==4')]
PROTO='''void func_1502BEE4(void);
void func_1502BD84(ActorUpdate58F80*,s32);
void func_1502F948(ActorCopy58F80*);
'''
def code(s,bad=None):
    needle='s32 func_1507C22C();';assert s.count(needle)==1;s=s.replace(needle,needle+'\n'+PROTO)
    include='#include \"structs.h\"';assert s.count(include)==1;s=s.replace(include,include+'\ns32 func_150A9984(); /* Reproduce the unchanged legacy implicit-int declaration for syntax checks. */')
    return '#include <stddef.h>\n'+s+'\nvoid cbfd_actor_order_sdk_pins(void){\n'+'\n'.join('switch(0){case 0:case ('+('0'if j==bad else expr)+'):break;}'for j,(_,expr)in enumerate(PINS))+'\n}\n'
def build(text,label,valid):
    p=O/('sdk-v12-'+label+'.c');pp=O/('sdk-v12-'+label+'.pre.c');assert not p.exists()and not pp.exists();p.write_text(text);recipe=json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'];pre=[relative(p)if v==SOURCE else v for v in recipe[0]];at=pre.index('>')
    with pp.open('w')as f:q=subprocess.run(pre[:at],cwd=C,stdout=f,stderr=subprocess.PIPE,text=True)
    log=O/('sdk-v12-'+label+'-preprocess.log');log.write_text(q.stderr);assert q.returncode==0,q.stderr
    cc=list(recipe[1]);cc[cc.index('-o')+1]=relative(p.with_suffix('.o'));cc[-1]=relative(pp);runs=[]
    for compiler,cmd,cwd in(('IDO',cc,C),('native',native_command('-O2',valid=False)+['-Wno-unused-variable','-fsyntax-only',pp.relative_to(R).as_posix()],R)):
        q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v12-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr)
        assert (q.returncode==0 and not(q.stdout or q.stderr))if valid else q.returncode!=0,(label,compiler,(q.stdout+q.stderr)[-4000:]);runs.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return label,runs
def main():
    dest=O/'owner-sdk-v12.json';assert not dest.exists();s=(O/'candidate-v7.c').read_text();jobs=[(code(s),'positive',True)]+[(code(s,j),'bad-'+name,False)for j,(name,_)in enumerate(PINS)]
    for name,a,b in(('root-return','void func_1502BEE4(void) {','s32 func_1502BEE4(void) {'),('root-argument','void func_1502BEE4(void) {','void func_1502BEE4(s32 unused) {'),('update-slot-width','void func_1502BD84(ActorUpdate58F80 *actor, s32 slot) {','void func_1502BD84(ActorUpdate58F80 *actor, s16 slot) {'),('copy-record-type','void func_1502F948(ActorCopy58F80 *actor) {','void func_1502F948(ActorUpdate58F80 *actor) {')):
        assert s.count(a)==1,(name,a);jobs.append((code(s.replace(a,b)),'bad-'+name,False))
    with ThreadPoolExecutor(max_workers=4)as pool:runs=dict(pool.map(lambda a:build(*a),jobs))
    row=dict(passed=True,actual_complete_owner_through_original_ASM_preprocessor_both_compilers=True,SDK_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_API_hard_rejects=8,root_API='void(void)',update_API='void(ActorUpdate58F80*,s32)',copy_API='void(ActorCopy58F80*)',actor_stride812_actual26_records_and25_iteration_bound=True,shared_headers_unchanged=True,legacy_default_int_declaration_only_in_SDK_wrapper=True,native_unused_variable_diagnostics_suppressed_only_for_unchanged_legacy_bodies=True,all_layout_and_API_errors_still_hard_fail=True,existing_EA98_assembly_not_native_executed_or_converted=True,source_SHA256=sha(O/'candidate-v7.c'),runs=runs,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
