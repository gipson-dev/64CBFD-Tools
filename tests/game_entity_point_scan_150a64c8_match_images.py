"""Finish the completed image audit using canonical owner paths for map progress."""
from tools.tests.game_entity_point_scan_150a64c8_match_images_helpers import *

def canonical_map(data):
    counts={}
    for ownername,label in(('generated_D3040','actual-target-v9'),('generated_13BB20','actual-caller-v9')):
        private=(O/(label+'-make')/('src/game/'+ownername+'.c.o')).relative_to(C).as_posix().encode();public=('build/src/game/'+ownername+'.c.o').encode()
        counts[ownername]=data.count(private);assert counts[ownername]>0;data=data.replace(private,public)
    return data,counts


def prepare_images():
    selected=actual(SOURCE,O/'selected-source-v6.c','actual-target-v9',O/'selected-v6-generated.o')
    caller=actual('src/game/generated_13BB20.c',O/'selected-caller-v6.c','actual-caller-v9',O/'selected-caller-v6-padded.o')
    auto=definitions();key='build/src/game/generated_D3040.c.o';ckey='build/src/game/generated_13BB20.c.o'
    before,bmap=link({key:B/('conker/'+key),ckey:B/('conker/'+ckey)},'independent-baseline-v9',B/'conker/undefined_funcs_auto.txt')
    assert before.read_bytes()==(B/'conker/build/conker.us.elf').read_bytes()
    q=subprocess.run(['python3','-B',str(B/'tools/progress.py'),str(C),str(bmap),'.game','--version','us'],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and q.stdout.encode()==(B/'conker/progress.game.csv').read_bytes()
    reference,_=link({key:O/'original-substitution-v6-generated.o',ckey:B/('conker/'+ckey)},'independent-original-v9',auto)
    candidate,_=link({key:selected,ckey:caller},'candidate-link-v9',auto)
    assert candidate.read_bytes()==reference.read_bytes()
    expected,_=predict(before.read_bytes(),candidate.read_bytes());(O/'predicted-v9.elf').write_bytes(expected)

def main():
    assert not(O/'image-qualification-v11.json').exists()
    for n in('ABI-qualification-v5.json','objects-qualification-v6.json','guest-progress-v7.json','native-progress-v8.json','rebases-v10.json'):assert json.loads((O/n).read_bytes())['passed']
    a=(O/'independent-baseline-v9.elf').read_bytes();b=(O/'candidate-link-v9.elf').read_bytes();assert a==(B/'conker/build/conker.us.elf').read_bytes()and b==(O/'independent-original-v9.elf').read_bytes()
    expected,moved=predict(a,b);assert expected==(O/'predicted-v9.elf').read_bytes()
    raw=(O/'candidate-link-v9.map').read_bytes();canonical,counts=canonical_map(raw);mapfile=O/'canonical-progress-v11.map';mapfile.write_bytes(canonical)
    command=['python3','-B',str(B/'tools/progress.py'),str(C),str(mapfile),'.game','--version','us'];q=subprocess.run(command,cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr
    game=O/'selected-progress-game-v11.csv';game.write_bytes(q.stdout.encode());oldgame=(B/'conker/progress.game.csv').read_bytes()
    oldrow=b'us,game,generated_D3040,func_150A6360,353002336,416,c\n';newrow=b'us,game,generated_D3040,func_150A6360,353002336,360,c\nus,game,generated_D3040,func_150A64C8,353002696,56,c\n'
    assert oldgame.count(oldrow)==1 and game.read_bytes()==oldgame.replace(oldrow,newrow)
    combined=O/'selected-progress-v11.csv';combined.write_bytes((B/'conker/progress.init.csv').read_bytes()+game.read_bytes()+(B/'conker/progress.debugger.csv').read_bytes())
    q=subprocess.run(['python3','tools/match_progress.py',str(combined),str(O/'predicted-v9.elf'),'conker/conker.us.bin','--version','us','--objdump','mips-linux-gnu-objdump','--list'],cwd=R,capture_output=True,text=True);(O/'selected-recount-v11.txt').write_text(q.stdout+q.stderr);assert q.returncode==0 and '4889 / 5527'in q.stdout,q.stdout[:1000]
    fixed=0;after={n:r for _,n,r,_ in symbol_rows(b)if r[3]&15==2 and r[2]and r[5]}
    for _,n,r,_ in symbol_rows(a):
        if n==FN or r[3]&15!=2 or not r[2]or not r[5]:continue
        assert after[n][1:]==r[1:];address,size=r[1:3];x=elf_slot_offset(a,address,size);y=elf_slot_offset(b,address,size);assert a[x:x+size]==b[y:y+size],n;fixed+=1
    protected=audit_layout(O/'predicted-v9.elf',C);assert protected['exact']and protected['different_bytes']==0
    at=elf_slot_offset(a,0x150a64c8,56);codechanges=sum(x!=y for x,y in zip(a[at:at+56],b[at:at+56]));changes=sum(x!=y for x,y in zip(a,b))
    row=dict(passed=True,actual_target_Make_stages=5,actual_caller_Make_stages=5,fresh_GNU_links_with_literal_baseline_and_reference_identity=3,baseline_full_ELF_and_Game_progress_reproduced=True,independent_original_substitution_equal=True,whole_image_exclusions=0,ELF_growth=0,code_changed_bytes=codechanges,metadata_changed_bytes=changes-codechanges,changed_bytes=changes,symbol_string_permutation_positions=moved,only_extent_change=[FN,12,56],only_section_index_change=[FN,'SHN_ABS',5],other_named_functions_fixed=fixed,protected_data=protected,actual_Splat_parser_writer_and_missing_defined_control_passed=True,remaining_unresolved_alias_retained=True,progress_private_owner_path_replacements=counts,progress_classifier_uses_actual_C_owners=True,progress_parent_length=[416,360],new_progress_row_length=56,all_other_progress_rows_fixed=True,proposed_total='4889/5527',proposed_Game='4216/4854',predicted_ELF_SHA256=sha(O/'predicted-v9.elf'),source_installed=False,matching_credit=0)
    (O/'image-qualification-v11.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
