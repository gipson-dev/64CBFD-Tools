"""Qualify the legacy caller's local prototype with its complete actual owner."""
from tools.experiments.game_actor_burst_150aeeb0_match import *
from tools.experiments.game_actor_classifier_candidates import sections
CALLER_SOURCE='src/game_981E0.c';CALLER_OWNER='game_981E0'

def compile_caller(source,label):
    where=O/(label+'-make');target=where/(CALLER_SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)==5 and rows[1][0].endswith('/cc')and all(v in rows[1]for v in('-O2','-g3','-mips2','-o32')),q.stdout
    assert rows[0][1].endswith('/asm_processor.py')and rows[2][1].endswith('/asm_processor.py')and '--post-process'in rows[2]
    assert rows[3][1].endswith('/pad_c_object.py')and rows[4][0].endswith('-as')
    assert rows[3][4]==CALLER_OWNER
    actual=[]
    rp,pp=O/(label+'-raw.o'),O/(label+'-padded.o');assert not rp.exists()and not pp.exists()
    for i,row in enumerate(rows):
        args=[source.relative_to(C).as_posix()if v==CALLER_SOURCE else (B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()if v=='retail_word_patches.us.csv'else (B/'conker/retail_layout.us.txt').relative_to(C).as_posix()if v=='retail_layout.us.txt'else v for v in row]
        output=None
        if i==0:
            at=args.index('>');output=C/args[at+1];assert not output.exists();args=args[:at]
        q=subprocess.run(args,cwd=C,capture_output=True,text=True)
        (O/(label+'-stage%d.log'%i)).write_text((q.stderr if i==0 else q.stdout+q.stderr));assert q.returncode==0,q.stdout+q.stderr
        if output is not None:output.write_text(q.stdout)
        actual.append(args)
        if i==2:
            raw=C/rows[1][rows[1].index('-o')+1];rp.write_bytes(raw.read_bytes())
    pad=C/rows[4][rows[4].index('-o')+1];pp.write_bytes(pad.read_bytes())
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=rows,executed=actual),indent=2)+'\n')
    return rp,pp

def main():
    dest=O/'caller-v26.json';assert not dest.exists()
    old=(B/('conker/'+CALLER_SOURCE)).read_text();assert old.count('func_150AEEB0(D_800D154C, 0xFF);')==1
    assert 'void func_150AEEB0('not in old
    new=old.replace('void func_150B3AB0(u8 *, u8);','void func_150B3AB0(u8 *, u8);\nvoid func_150AEEB0(u8 *actor, u8 flags);').replace('func_150AEEB0(D_800D154C, 0xFF);','func_150AEEB0((u8 *)D_800D154C, 0xFF);')
    candidate=O/'caller-v26.c';assert not candidate.exists();candidate.write_bytes(new.encode())
    before,bp=compile_caller(B/('conker/'+CALLER_SOURCE),'caller-before-v26')
    after,ap=compile_caller(candidate,'caller-after-v26')
    gold=B/('conker/build/'+CALLER_SOURCE+'.o');assert bp.read_bytes()==ap.read_bytes()==gold.read_bytes()
    count=same_functions(before,after);assert normalized_pools(before)==normalized_pools(after)
    a,b=sections(before),sections(after);assert set(a)==set(b)
    changed={name for name in a if a[name]!=b[name]};assert changed<={'.mdebug','.strtab','.symtab'},changed
    # Raw named records may only change the source FILE symbol spelling.
    def records(p):
        return [(('<C-source>'if row[3]&15==4 else name),row[1:])for _,name,row,_ in symbol_rows(p.read_bytes())]
    assert records(before)==records(after)
    assert payload(bp,'func_1506F17C')[0]==(O/'inventory-v7/func_1506F17C.bin').read_bytes()or tuple(bound_blob(*payload(bp,'func_1506F17C'),SYMBOLS))==struct.unpack('>11I',(O/'inventory-v7/func_1506F17C.bin').read_bytes())
    result=dict(passed=True,caller='func_1506F17C',source=CALLER_SOURCE,local_forward_declaration_and_explicit_actor_byte_view=True,
        same_minimum_void_u8_pointer_u8_API_as_root_and_other_typed_caller=True,complete_raw_owner_functions_identical=count,
        raw_all_function_words_relocations_pools_register_masks_options_fixed=True,raw_changed_sections=sorted(changed),
        both_actual_five_stage_Make_recipes_qualified=True,padded_entire_owner_byte_identical_to_frozen=True,
        padded_SHA256=sha(ap),candidate_SHA256=sha(candidate),production_changed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
