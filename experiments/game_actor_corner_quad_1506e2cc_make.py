"""Run the mixed C/ASM owner's unchanged five-generation-command recipe via Make."""
from pathlib import Path
from tools.experiments import game_actor_corner_quad_1506e2cc_packet as target_packet
import hashlib,json,re,shlex,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker';TOOLROOT=target_packet.TOOLROOT
from tools import pad_generated_object as generated
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_actor_corner_quad_1506e2cc_match import assemble

def actual_bridge():
    where=O/'actual-caller';target=where/'src/game_A28B0.c.o';target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    commands=[];recipes=[];raw=None
    for line in q.stdout.replace('\\\n','').splitlines():
        args=shlex.split(line)
        if not args or args[0]=='rm':continue
        args=[(O/'game_A28B0-source.c').relative_to(C).as_posix()if v=='src/game_A28B0.c'else(O/'proposed-guards.csv').relative_to(C).as_posix()if v=='retail_word_patches.us.csv'else str(TOOLROOT/v[9:])if v.startswith('../tools/')else v for v in args]
        if args[0].endswith('/cc'):raw=C/args[args.index('-o')+1]
        recipes.append(shlex.join(args[:-2])+' > '+shlex.quote(args[-1])if '>'in args else shlex.join(args));commands.append(args)
    assert len(commands)==5 and raw
    mk=O/'actual-caller-recipe.mk';mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+s+'\n'for s in recipes))
    q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/'actual-caller-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    assert same_functions(raw,O/'game_A28B0-after-word-home-make/src/game_A28B0.c.o.compact')==211
    assert normalized_pools(raw)==normalized_pools(O/'game_A28B0-after-word-home-make/src/game_A28B0.c.o.compact')
    assert target.read_bytes()==(B/'conker/build/src/game_A28B0.c.o').read_bytes()==(O/'pad-probe/game_A28B0-after.o').read_bytes()
    (O/'actual-caller-Make-commands.json').write_text(json.dumps(commands,indent=2)+'\n')
    return dict(actual_generation_commands=5,all211_raw_functions_and_pools_equal_selected=True,complete_padded_object_equal_frozen=True)

def main():
    target_packet.prepare()
    assert json.loads((O/'pad-probe.json').read_bytes())['complete_production_padder_and_isolated_alternate_leaf_identical']
    where=O/'actual-owner';target=where/'src/game_981E0.c.o';target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile',
        'BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    assert q.returncode==0,q.stderr
    commands=[];recipes=[];raw=None
    for line in q.stdout.replace('\\\n','').splitlines():
        args=shlex.split(line)
        if not args or args[0]=='rm':continue
        args=[(O/'selected-source.c').relative_to(C).as_posix() if v=='src/game_981E0.c' else
            (O/'proposed-guards.csv').relative_to(C).as_posix() if v=='retail_word_patches.us.csv' else
            str(TOOLROOT/v[len('../tools/'):]) if v.startswith('../tools/') else v for v in args]
        assert not any('$' in v or '\n' in v for v in args)
        if args[0].endswith('/cc'):raw=C/args[args.index('-o')+1]
        if '>' in args:
            assert not commands and args[-2]=='>' and args.count('>')==1
            recipes.append(shlex.join(args[:-2])+' > '+shlex.quote(args[-1]))
        else:recipes.append(shlex.join(args))
        commands.append(args)
    assert len(commands)==5 and raw
    makefile=O/'actual-recipe.mk'
    makefile.write_bytes(('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+s+'\n' for s in recipes)).encode())
    driver=['make','--no-print-directory','-f',str(makefile),'all']
    q=subprocess.run(driver,cwd=C,capture_output=True,text=True)
    (O/'actual-Make.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,q.stderr
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',q.stderr)
    assert norm==(O/'before-normalized-diagnostics.txt').read_text(),norm
    assert same_functions(raw,O/'selected-owner.o')==328 and normalized_pools(raw)==normalized_pools(O/'selected-owner.o')
    assert target.read_bytes()==(O/'pad-probe/proposed-generic.o').read_bytes()
    from tools import pad_c_object as generic
    text=generic.emit_padded_assembly(O/'before-make/src/game_981E0.c.o.compact',B/'conker/retail_layout.us.txt','game_981E0',
        function_objects={'func_1506E2CC':O/'independent-original-target.o'},
        word_patches_path=B/'conker/retail_word_patches.us.csv')
    reference=O/'independent-original-owner.o';assemble(text,reference)
    assert reference.read_bytes()==target.read_bytes()
    (O/'actual-Make-commands.json').write_bytes((json.dumps(dict(driver=driver,expanded_frozen_recipe=commands),indent=2)+'\n').encode())
    bridge=actual_bridge()
    q=dict(actual_GNU_Make_exit=0,actual_generation_commands=5,bridge=bridge,unchanged_retail_optimization_ABI_profile=True,
        only_source_and_guard_inputs_retargeted=True,all328_raw_functions_and_pools_equal_selected=True,
        actual_padded_equals_complete_production_padder=True,independent_original_ASM_target_in_unchanged_whole_owner_equal=True,
        new_compiler_warnings=0,preexisting_diagnostics_unchanged=True,
        padded_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (O/'actual-make.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)
if __name__=='__main__':main()
