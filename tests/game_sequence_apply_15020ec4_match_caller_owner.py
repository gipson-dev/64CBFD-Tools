"""Qualify the second complete owner for its one return-type correction."""
from tools.experiments.game_sequence_apply_15020ec4_match import *
from tools.tests.game_owner_pool import sections
SOURCE2='src/game_45B80.c'
def build(source,label):
    folder=O/(label+'-make');target=folder/(SOURCE2+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+relative(folder),relative(target)],cwd=C,capture_output=True,text=True)
    (O/(label+'-recipe.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)==3,(len(rows),q.stdout)
    assert rows[0][0].endswith('/cc') and rows[1][1].endswith('pad_c_object.py') and rows[2][0].endswith('-as')
    actual=[];diagnostics=[]
    for i,row in enumerate(rows):
        cmd=[relative(source)if v==SOURCE2 else relative((B/'conker/retail_word_patches.us.csv'))if v=='retail_word_patches.us.csv'else v for v in row]
        q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);log=q.stdout+q.stderr
        (O/(label+'-stage%d.log'%i)).write_text(log);assert q.returncode==0,(i,log[-4000:]);actual.append(cmd);diagnostics.append(log)
    raw=O/(label+'-raw.o');raw.write_bytes(Path(str(target)+'.compact').read_bytes());padded=O/(label+'-padded.o');padded.write_bytes(target.read_bytes())
    (O/(label+'-commands.json')).write_text(json.dumps(dict(recipe=rows,actual=actual),indent=2)+'\n')
    return raw,padded,diagnostics
def main():
    dest=O/'caller-owner-v13.json';assert not dest.exists()
    base=B/('conker/'+SOURCE2);selected=O/'candidate-caller-v6.c'
    assert selected.read_text()==base.read_text().replace('s32 func_15020EC4(s32);','void func_15020EC4(s32);')
    a,ap,ad=build(base,'caller-baseline-v13');b,bp,bd=build(selected,'caller-selected-v13')
    count=same_functions(a,b);assert parse_object(a)==parse_object(b);assert normalized_pools(a)==normalized_pools(b)
    gold=B/('conker/build/'+SOURCE2+'.o');assert ap.read_bytes()==bp.read_bytes()==gold.read_bytes()
    # Only original temporary source/output path spellings may differ in diagnostics.
    canonical=lambda rows:[s.replace(relative(base),'SOURCE').replace(relative(selected),'SOURCE')for s in rows]
    assert canonical(ad)==canonical(bd),(ad,bd)
    row=dict(passed=True,source=SOURCE2,one_typed_forward_change_only=True,all_function_payloads_sizes_and_relocations_equal=True,functions=count,all_pools_equal=True,whole_padded_objects_equal_frozen_baseline=True,padded_SHA256=sha(ap),raw_projection_equal=True,existing_diagnostics_preserved=True,baseline_log_hashes=[sha(O/('caller-baseline-v13-stage%d.log'%i))for i in range(3)],compiler_invocations=2,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
