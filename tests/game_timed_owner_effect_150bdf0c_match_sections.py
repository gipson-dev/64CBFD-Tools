"""Audit complete primary/secondary text, bindings, pools and raw metadata."""
from tools.experiments.game_timed_owner_effect_150bdf0c_match import *
from collections import Counter
from tools.experiments.game_actor_classifier_candidates import sections

def audit_pair(old,new):
    left,right=sections(old),sections(new);assert set(left)==set(right)
    prior,fs,pr=parse_object(old);current,gs,gr=parse_object(new);assert set(fs)==set(gs)and len(fs)==8
    assert same_functions(old,new,(FN,))==7 and normalized_pools(old)==normalized_pools(new)
    def text_ownership(blob,functions,refs):
        last=0;gaps=0
        for name,f in sorted(functions.items(),key=lambda row:row[1]['value']):
            start=f['value'];end=start+f['size'];assert last<=start<end<=len(blob)
            assert not any(blob[last:start]);gaps+=start-last;last=end
        assert not any(blob[last:]);gaps+=len(blob)-last
        for at in refs:assert sum(f['value']<=at<f['value']+f['size']for f in functions.values())==1
        return gaps
    gaps=[text_ownership(prior,fs,pr),text_ownership(current,gs,gr)]
    changes={n for n in left if left[n]!=right[n]}
    assert changes=={'.text','.symtab','.strtab','.rel.text','.options','.reginfo','.mdebug'},changes
    a,b=struct.unpack('>6I',left['.reginfo'][1]),struct.unpack('>6I',right['.reginfo'][1])
    assert a[0]^b[0]==1<<13 and a[0]&(1<<13)==0 and a[1:]==b[1:]
    for ss in(left,right):assert ss['.options'][1][:8]==b'\x01\x20\x00\x00\x00\x00\x00\x00'and ss['.options'][1][8:]==ss['.reginfo'][1]
    source=(B/'tools/tests/game_actor_effect_dispatch_151c9ba0_match_interfaces.py').read_text()
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name=='gpr_effects');scope={}
    exec(compile(ast.get_source_segment(source,node),'<frozen-MIPS-GPR-operands>','exec'),scope)
    def uses(blob):
        values=set()
        for w in struct.unpack('>'+str(len(blob)//4)+'I',blob):
            read,write=scope['gpr_effects'](w);values|=read|write
        return values
    assert 13 not in uses(prior)and 13 in uses(current)
    old_refs={n for rows in pr.values()for k,n in rows};new_refs={n for rows in gr.values()for k,n in rows}
    additions=new_refs-old_refs
    assert additions=={'D_800A0000','D_800A0004','func_150ADA20','func_150ADA68','func_1515548C'},additions
    def symbols(path,functions,expected_file,extra=False):
        rows=list(symbol_rows(path.read_bytes()));result=[];covered=bytearray(len(sections(path)['.strtab'][1]));covered[0]=1
        for pos,name,row,index in rows:
            encoded=name.encode()+b'\0';start=row[0];assert sections(path)['.strtab'][1][start:start+len(encoded)]==encoded
            covered[start:start+len(encoded)]=b'\x01'*len(encoded)
            fields=list(row[1:])
            if extra and name in additions:
                expected=[0,4,17,0,0]if name.startswith('D_')else[0,0,18,0,0]
                assert fields==expected,(name,fields);continue
            if row[3]&15==4:
                assert Path(name).name==expected_file,(name,expected_file);name='<measured-C-source>'
            if name in functions:
                assert fields[0:2]==[functions[name]['value'],functions[name]['size']]
                fields[0]=0
                if name==FN:fields[1]=0
            elif row[3]&15==3 and name=='.text':
                assert fields[0]==0 and fields[1]==len(sections(path)['.text'][1])
                fields[1]=0  # Entire extent is covered by functions and proved zero gaps.
            result.append((name,tuple(fields)))
        pool=sections(path)['.strtab'][1];assert all(flag or pool[i]==0 for i,flag in enumerate(covered))
        return Counter(result)
    before_symbols=symbols(old,fs,'generated_EB340.c');after_symbols=symbols(new,gs,'candidate-v5.c',True)
    assert before_symbols==after_symbols,dict(before_only=list((before_symbols-after_symbols).items()),after_only=list((after_symbols-before_symbols).items()))
    return dict(old_SHA256=sha(old),new_SHA256=sha(new),functions=8,non_target_functions_unchanged=7,
                complete_text_function_and_zero_gap_accounting=True,zero_gap_bytes=gaps,
                every_text_relocation_owned_by_exactly_one_function=True,all_pools_unchanged=True,
                reginfo_and_options_only_add_real_GPR_T5_use=True,all_other_register_and_GP_metadata_fixed=True,
                complete_symbol_records_and_string_bytes_accounted=True,new_target_externals=sorted(additions),
                changed_sections=sorted(changes),debug_mdebug_changes_explicit=True,
                non_debug_section_identities={n:dict(before_SHA256=hashlib.sha256(left[n][1]).hexdigest(),after_SHA256=hashlib.sha256(right[n][1]).hexdigest())for n in left if n!='.mdebug'})

def main():
    dest=O/'sections-v10.json';assert not dest.exists()
    rows={profile:audit_pair(O/('baseline-v2-'+profile+'owner.o'),O/('candidate-v5-'+profile+'owner.o'))for profile in('','float-')}
    result=dict(passed=True,profiles=rows,secondary_used_interpolation_body_and_bindings_preserved=True,
                secondary_target_unused_by_existing_frozen_owner_recipe=True,no_secondary_runtime_section_excluded_from_audit=True,
                full_padded_owner_original_substitution_and_image_gates_still_required=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='profiles'}),flush=True)

if __name__=='__main__':main()
