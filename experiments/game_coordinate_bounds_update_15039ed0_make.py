"""Run the actual three-command recipe and an original-ASM whole-owner reference."""
from pathlib import Path
from tools.experiments import game_coordinate_bounds_update_15039ed0_packet as target_packet
import hashlib,json,re,shlex,subprocess,sys
root=target_packet.ROOT;out=target_packet.OUT;baseline=out/'baseline';conker=root/'conker'
from tools import pad_generated_object as generated
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools

def assemble(text,target):
    source=target.with_suffix('.s');source.write_text(text)
    result=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(target),str(source)],cwd=root,capture_output=True,text=True)
    assert result.returncode==0 and not(result.stdout or result.stderr),result.stderr

def main():
    target_packet.prepare()
    proposal=json.loads((out/'pair-padder-probe.json').read_bytes());assert proposal['both_proposed_complete_padders_equal']
    where=out/'pair-actual-owner';target=where/'src/game/generated_64120.c.o';target.parent.mkdir(parents=True,exist_ok=True)
    result=subprocess.run(['make','-f',str(baseline/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(conker).as_posix(),target.relative_to(conker).as_posix()],cwd=conker,capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    commands=[];diagnostics=[];raw=None
    for line in result.stdout.replace('\\\n','').splitlines():
        args=shlex.split(line)
        if not args or args[0]=='rm':continue
        args=[str(target_packet.TOOLROOT/v.removeprefix("../tools/"))if v.startswith("../tools/")else(out/'selected-source.c').relative_to(conker).as_posix()if v=='src/game/generated_64120.c'else str(out/'proposed-guards.csv')if v=='retail_word_patches.us.csv'else v for v in args]
        if args[0].endswith('/cc'):raw=conker/args[args.index('-o')+1]
        q=subprocess.run(args,cwd=conker,capture_output=True,text=True);assert q.returncode==0,(args,q.stdout,q.stderr)
        commands.append(args);diagnostics.append(q.stdout+q.stderr)
    assert len(commands)==3 and raw and raw.is_file()
    normalized=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <owner-source-line>:',diagnostics[0])
    assert normalized==(out/'before-normalized-diagnostics.txt').read_text()
    assert same_functions(raw,out/'selected-owner.o')==19
    assert normalized_pools(raw)==normalized_pools(out/'selected-owner.o')
    assert target.read_bytes()==(out/'pair-pad-probe/proposed-generated.o').read_bytes()==(out/'pair-pad-probe/proposed-generic.o').read_bytes()
    overrides={}
    for fn in ['func_15039A78','func_15039ED0']:
        original=(out/(fn+'-original.s')).read_text()
        body=original.split('glabel '+fn+'\n',1)[1].split('endlabel '+fn,1)[0]
        text='.set noat\n.set noreorder\n.text\n.align 2\n.globl '+fn+'\n.type '+fn+',@function\n'+fn+':\n'+body+'\n.size '+fn+',.-'+fn+'\n'
        obj=out/(fn+'-independent-original.o');assemble(text,obj);overrides[fn]=obj
    text=generated.emit_padded_assembly(out/'before-make/src/game/generated_64120.c.o.compact',baseline/'conker/asm/64120.s',function_objects=overrides,word_patches_path=baseline/'conker/retail_word_patches.us.csv',filename='generated_64120')
    reference=out/'pair-independent-original-owner.o';assemble(text,reference)
    assert reference.read_bytes()==target.read_bytes()
    (out/'pair-actual-Make-commands.json').write_text(json.dumps(commands,indent=2)+'\n')
    (out/'pair-actual-Make-diagnostics.txt').write_text(''.join(diagnostics))
    q=dict(actual_commands=3,unchanged_retail_profile=True,all19_raw_functions_and_pools_equal_proposal=True,
           actual_padded_equals_both_padders=True,independent_original_GNU_ASM_whole_owner_equal=True,
           all49_exported_labels_preserved=True,padded_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
           new_compiler_warnings=0,preexisting_Warning712=1,source_installed=target_packet.installed(),matching_credit=0)
    (out/'pair-actual-make.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
