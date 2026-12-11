"""Qualify the whole real caller after its declaration-only ABI correction."""
from tools.tests.game_directional_callback_emitter_150e68b0_match_objects import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition

CALLER_SOURCE='src/game/generated_CDE80.c'

def caller_compile(source,label):
    where=O/(label+'-make');target=where/(CALLER_SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+relative(where),relative(target)],cwd=C,capture_output=True,text=True)
    (O/(label+'-dry.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)==5 and rows[3][1].endswith('/pad_generated_object.py')and rows[3][3]=='asm/CDE80.s'
    assert rows[0][1].endswith('/asm_processor.py')and rows[2][1].endswith('/asm_processor.py')and '--post-process'in rows[2]
    assert rows[1][0].endswith('/cc')and all(s in rows[1]for s in('-O2','-g3','-mips2','-o32'))
    for i,row in enumerate(rows):
        args=[relative(source)if x==CALLER_SOURCE else relative(B/'conker/asm/CDE80.s')if x=='asm/CDE80.s'else relative(B/'conker/retail_word_patches.us.csv')if x=='retail_word_patches.us.csv'else x for x in row]
        redirection=None
        if '>'in args:
            at=args.index('>');redirection=C/args[at+1];assert not redirection.exists();args=args[:at]
        q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-stage%d.log'%i)).write_text(q.stderr if redirection else q.stdout+q.stderr);assert q.returncode==0,(q.stdout+q.stderr)[-3500:]
        if redirection:redirection.write_text(q.stdout)
    padded=O/(label+'.o');assert not padded.exists();padded.write_bytes(target.read_bytes());raw=O/(label+'-raw.o');assert not raw.exists();raw.write_bytes((C/rows[1][rows[1].index('-o')+1]).read_bytes())
    return raw,padded

def main():
    dest=O/'inventory-v18.json';assert not dest.exists()
    survey=json.loads((O/'survey-v3.json').read_bytes());assert survey['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes();padded=O/'selected-v17-generated.o'
    actual=[]
    for row in survey['helpers']:
        va=int(row['VA'],16);length=row['words']*4;gold=rom[int(row['ROM'],16):][:length];assert elf[elf_slot_offset(elf,va,length):][:length]==gold,row['function'];actual.append(row['function'])
    data=[]
    for va,length in[(0x80088A20,28),(0x800A1190,64),(0x800A12F8,12)]:
        part=elf[elf_slot_offset(elf,va,length):][:length];off=(0x22AC10+va-0x80086150)if va<0x8008B0D0 else(0x22FB90+va-0x8008B0D0)
        assert rom[off:off+length]==part,hex(va);data.append(dict(VA=hex(va),ROM=hex(off),bytes=length,SHA256=hashlib.sha256(part).hexdigest()))
    # Only four descriptor records are real. The later data are callback ranges,
    # not extra descriptors; the preliminary 22-row byte survey was not a bound.
    assert [r['selectors']for r in survey['descriptors'][:4]]==[[-1,-1,-1],[0,0,0],[1,0,0],[2,1,1]]
    native=(O/'candidate-v4-caller.c').read_text();before=(B/('conker/'+CALLER_SOURCE)).read_text()
    assert native==before.replace('s32 func_150E68B0(struct127 *, s32, GeneratedCDE80Record *, u8);','void func_150E68B0(struct127 *, s32, void *, u8);')
    baseline_raw,baseline_padded=caller_compile(B/('conker/'+CALLER_SOURCE),'caller-baseline-v18')
    selected_raw,selected_padded=caller_compile(O/'candidate-v4-caller.c','caller-selected-v18')
    old=B/('conker/build/'+CALLER_SOURCE+'.o')
    assert baseline_padded.read_bytes()==selected_padded.read_bytes()==old.read_bytes()
    count=same_functions(baseline_raw,selected_raw);assert normalized_pools(baseline_raw)==normalized_pools(selected_raw)
    callrow=survey['caller'];va=int(callrow['VA'],16);truth=(O/(callrow['function']+'-original.bin')).read_bytes()
    assert elf[elf_slot_offset(elf,va,len(truth)):][:len(truth)]==truth
    assert struct.pack('>110I',*bound_blob(*payload(selected_padded,callrow['function']),SYMBOLS))==truth
    result=dict(passed=True,actual_descriptor_records=4,preliminary22_rows_were_byte_survey_not_array_bound=True,protected_original_data=data,all_seven_callback_bodies_plus_RNG_and_factory_current_literal=True,complete_literal_helpers=actual,caller_function=callrow['function'],caller_words=110,caller_owner_functions=count,caller_return_ignored=True,caller_root_decl_only_changed=True,whole_caller_padded_object_byte_identical=True,caller_pools_fixed=True,caller_selected_source_SHA256=sha(O/'candidate-v4-caller.c'),caller_raw_SHA256=sha(selected_raw),caller_padded_SHA256=sha(selected_padded),local_factory_return_refined_to_actual_struct260_pointer=True,forwarder_point_pointer_refined_without_instruction_changes=True,historical_source_return_declaration_not_proved=True,all_computed_caller_proof=False,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
