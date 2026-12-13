"""Compile both complete caller-owner profiles and compare all 57 real functions."""
from tools.experiments.game_sequence_event_dispatch_150242f8_match import *
from tools.tests.test_game_projected_packet_draw import native_command
from concurrent.futures import ThreadPoolExecutor
CALLER_SOURCE='src/game/generated_49D30.c'
def build(source,label):
    folder=O/(label+'-make');target=folder/(CALLER_SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+relative(folder),relative(target)],cwd=C,capture_output=True,text=True);(O/(label+'-Make-dry.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(rows)==4 and all(r[0].endswith('/cc')for r in rows[:2])
    assert '-Wo,-loopunroll,0'in rows[0]and'-Wo,-loopunroll,0'not in rows[1]
    assert any(v.startswith('func_1501FFE8=')for v in rows[2])and any(v.startswith('func_15020878=')for v in rows[2])
    paths=[];commands=[]
    for j,row in enumerate(rows):
        cmd=[relative(source)if v==CALLER_SOURCE else relative(B/'conker/retail_word_patches.us.csv')if v=='retail_word_patches.us.csv'else v for v in row]
        q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);(O/(label+'-stage%d.log'%j)).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,j,(q.stdout+q.stderr)[-4000:]);commands.append(cmd)
        if j in(0,1,3):
            raw=C/cmd[cmd.index('-o')+1];dst=O/(label+('-main.o'if j==0 else'-aux-unrolled.o'if j==1 else'-padded.o'));assert not dst.exists();dst.write_bytes(raw.read_bytes());paths.append(dst)
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=rows,executed=commands,compiler_invocations=2),indent=2)+'\n');return paths
def main():
    dest=O/'caller-owner-v12.json';assert not dest.exists();old=B/('conker/'+CALLER_SOURCE);new=O/'caller-generated_49D30-v6.c';assert old.read_text().count('s32 func_150242F8();')==2 and new.read_text()==old.read_text().replace('s32 func_150242F8();','void func_150242F8(s32, s32);')
    baseline=build(old,'caller-baseline-v12');selected=build(new,'caller-selected-v12')
    for a,b in zip(baseline,selected):assert same_functions(a,b)==57 and normalized_pools(a)==normalized_pools(b)
    gold=B/('conker/build/'+CALLER_SOURCE+'.o');assert baseline[2].read_bytes()==selected[2].read_bytes()==gold.read_bytes()
    checks=[]
    for label,source in(('baseline',old),('selected',new)):
        p=O/('caller-sdk-v12-'+label+'.c');assert not p.exists();p.write_text('#include <ultra64.h>\n#include "structs.h"\n'+source.read_text());q=subprocess.run(native_command('-O2',valid=False)+['-fsyntax-only',p.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True);log=O/('caller-sdk-v12-'+label+'.log');log.write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-4000:];checks.append(dict(label=label,quiet=True,log_SHA256=sha(log)))
    row=dict(passed=True,source=CALLER_SOURCE,forward_declarations_changed=2,proper_API='void(s32 pass,s32 group)',all57_raw_functions_bindings_and_pools_fixed_both_actual_profiles=True,main_nounroll_and_existing_FFE8_20878_unrolled_selections_unchanged=True,whole_padded_caller_owner_byte_identical=True,padded_SHA256=sha(gold),caller_source_SHA256=sha(new),actual_IDO_invocations=4,actual_total_recipe_stages=8,complete_caller_owner_native32_positive_checks=checks,root_body_native_guest_and_authentic_caller_window_qualification_pending=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
