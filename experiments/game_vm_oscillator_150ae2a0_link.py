from tools.experiments import game_vm_oscillator_150ae2a0_packet as target_packet
"""Two complete links and a bounded ledger of the corrected function metadata."""
from concurrent.futures import ThreadPoolExecutor
import collections,json,struct,subprocess
from tools.experiments import game_vm_oscillator_150ae2a0_compile as m
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_one_shot_timer_match import canonical_symbols,symbol_rows
from tools.check_game_data_layout import audit_layout
O=m.O;B=m.B;R=m.R;C=m.C

def link(label,owner):
    text=(B/'conker/build/conker.ld').read_text();old='build/src/game/generated_DAFA0.c.o';assert text.count(old)==1;text=text.replace(old,owner.relative_to(C).as_posix());script=O/(label+'.ld');elf=O/(label+'.elf');script.write_text(text)
    args=['mips-linux-gnu-ld','-T',script.relative_to(C).as_posix(),*['-T'+n for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(C).as_posix()]
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-link.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr;return elf,args

def main():
    target_packet.prepare()
    assert not json.loads((O/'replay-owner.json').read_bytes())['actual_Make_pending']
    with ThreadPoolExecutor(max_workers=2)as pool:
        jobs=[pool.submit(link,'replay-reference-image',O/'replay-independent-original-generated-owner.o'),pool.submit(link,'replay-proposed-image',O/'replay-actual-make/src/game/generated_DAFA0.c.o')];results=[j.result()for j in jobs]
    assert results[0][0].read_bytes()==results[1][0].read_bytes()
    before=(B/'conker/build/conker.us.elf').read_bytes();after=results[1][0].read_bytes();oldsec,newsec=sections(B/'conker/build/conker.us.elf'),sections(results[1][0]);assert set(oldsec)==set(newsec)
    changed=[n for n in oldsec if oldsec[n]!=newsec[n]];assert set(changed)<={'.game','.symtab','.strtab'},changed
    old,new=canonical_symbols(before),canonical_symbols(after);removed=list((old-new).elements());added=list((new-old).elements())
    assert {row[0]for row in removed}=={'func_150ADAF0','func_150AE280'}and{row[0]for row in added}=={'func_150ADAF0','func_150AE280','func_150AE2A0'},(removed,added)
    assert len(removed)==2 and len(added)==3
    strings_old=oldsec['.strtab'][1].split(b'\0');strings_new=newsec['.strtab'][1].split(b'\0');assert collections.Counter(strings_new)-collections.Counter(strings_old)==collections.Counter({b'func_150AE2A0':1})and not(collections.Counter(strings_old)-collections.Counter(strings_new))
    expected=bytearray(oldsec['.game'][1]);start=0x150adaf0-oldsec['.game'][0];expected[start:start+2156]=(O/'original-owner.bin').read_bytes()[:2156];assert bytes(expected)==newsec['.game'][1]
    oldrows=symbol_rows(before);newrows=symbol_rows(after);oldnames=[x[1]for x in oldrows];newnames=[x[1]for x in newrows]
    # Preserve a declarative sequence observation for a separate reconstruction
    # from the old ELF. Do not mask or overwrite arbitrary metadata sections.
    import difflib
    symdiff=[dict(operation=tag,old_range=[a,z],new_range=[b,y],old=oldnames[a:z],new=newnames[b:y])for tag,a,z,b,y in difflib.SequenceMatcher(None,oldnames,newnames,autojunk=False).get_opcodes()if tag!='equal']
    strdiff=[dict(operation=tag,old_range=[a,z],new_range=[b,y],old=[s.decode()for s in strings_old[a:z]],new=[s.decode()for s in strings_new[b:y]])for tag,a,z,b,y in difflib.SequenceMatcher(None,strings_old,strings_new,autojunk=False).get_opcodes()if tag!='equal']
    h=lambda d:struct.unpack_from('>16sHHIIIIIHHHHHH',d)
    headers=lambda d:[struct.unpack_from('>10I',d,h(d)[6]+i*h(d)[11])for i in range(h(d)[12])]
    protected=audit_layout(results[1][0],C);assert protected['exact']
    q=dict(independent_original_ASM_and_C_complete_images_equal=True,before_bytes=len(before),after_bytes=len(after),length_delta=len(after)-len(before),changed_sections=changed,changed_named_definitions=dict(removed=removed,added=added),all_other_named_definitions_unchanged=True,all_loaded_sections_equal_except_exact2156_byte_restoration_window=True,symbol_sequence_changes=symdiff,string_sequence_changes=strdiff,before_ELF_header=list(h(before)[1:]),after_ELF_header=list(h(after)[1:]),before_section_headers=headers(before),after_section_headers=headers(after),protected_data=protected,predicted_reconstruction_pending=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-image-serialization-probe.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('before_section_headers','after_section_headers','symbol_sequence_changes','string_sequence_changes')}),flush=True)
if __name__=='__main__':main()
