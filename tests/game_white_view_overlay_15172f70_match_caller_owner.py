"""Qualify the scoped pointer declaration/call repair in its complete C owner."""
from tools.experiments.game_white_view_overlay_15172f70_match import *
from tools.experiments.game_actor_classifier_candidates import sections
NAME='src/game_45B80.c';CALLER='func_150198FC'
def recipes(label):
    folder=O/(label+'-make');target=folder/(NAME+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+relative(folder),relative(target)],cwd=C,capture_output=True,text=True);(O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];assert len(rows)==3 and rows[0][0].endswith('/cc')and rows[1][1].endswith('pad_c_object.py')and rows[2][0].endswith('-as'),rows
    return rows
def build(source,label):
    rows=recipes(label);commands=[];out={}
    for i,row in enumerate(rows):
        cmd=[relative(source)if arg==NAME else relative(B/'conker/retail_layout.us.txt')if arg=='retail_layout.us.txt'else relative(B/'conker/retail_word_patches.us.csv')if arg=='retail_word_patches.us.csv'else arg for arg in row]
        q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);(O/(label+'-stage%d.log'%i)).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,i,(q.stdout+q.stderr)[-5000:]);commands.append(cmd)
        if i in(0,2):
            p=C/row[row.index('-o')+1];kind='raw'if i==0 else'padded';copy=O/(label+'-'+kind+'.o');assert not copy.exists();copy.write_bytes(p.read_bytes());out[kind]=copy
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=rows,executed_stages=commands,compiler_invocations=1),indent=2)+'\n');return out
def main():
    dest=O/'caller-owner-v11.json';assert not dest.exists()
    source=B/('conker/'+NAME);s=source.read_text();old_decl='s32  func_15172F70(s32 arg0);';old_call='commands = (Gfx *)func_15172F70((s32)commands);';assert s.count(old_decl)==s.count(old_call)==1
    new=s.replace(old_decl,'Gfx *func_15172F70(Gfx *commands);').replace(old_call,'commands = func_15172F70(commands);');p=O/'selected-caller-v11.c';assert not p.exists();p.write_text(new)
    before=build(source,'caller-baseline-v11');after=build(p,'caller-selected-v11');gold=B/('conker/build/'+NAME+'.o')
    assert before['padded'].read_bytes()==after['padded'].read_bytes()==gold.read_bytes()
    count=same_functions(before['raw'],after['raw']);assert count==len(parse_object(before['raw'])[1]);assert parse_object(before['raw'])==parse_object(after['raw'])and normalized_pools(before['raw'])==normalized_pools(after['raw'])
    a,b=sections(before['raw']),sections(after['raw']);assert set(a)==set(b)
    for name in a:
        if name!='.mdebug':assert a[name]==b[name],('Changed dependent runtime section',name)
    parent=(O/('original-parent-'+CALLER+'.bin')).read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,0x150198FC,len(parent));exact=elf[at:at+len(parent)]==parent
    window=parent[0x15019B28-0x150198FC:0x15019B38-0x150198FC];words=struct.unpack('>4I',window);assert words==(0x0D45CBDC,0x00402025,0x0D4607B8,0x00402025);w=O/'original-caller-window-v11.bin';assert not w.exists();w.write_bytes(window)
    row=dict(passed=True,source_path='conker/'+NAME,selected_source=p.name,selected_C_SHA256=sha(p),typed_root_API='Gfx *(Gfx *)',one_declaration_and_one_cast_call_only=True,complete_caller_owner_functions=count,all_raw_function_payloads_bindings_pools_and_non_mdebug_sections_literal_equal=True,baseline_and_selected_complete_padded_owner_canonical_byte_identical=True,padded_SHA256=sha(gold),actual_Make_stages_per_source=3,compiler_invocations=2,original_parent_words=len(parent)//4,original_parent_frame=40,complete_original_parent_equals_canonical=exact,original_parent_SHA256=sha(O/('original-parent-'+CALLER+'.bin')),actual_ROM_call='0x46FD8',window_entry='0x15019B28',window_words=4,root_return_forwarded_in_next_authentic_JAL_delay=True,next_provider='func_15181EE0',bounded_window_entry_not_full_parent_execution=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
