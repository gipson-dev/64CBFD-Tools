from tools.experiments import game_triple_transform_constructor_151669a0_packet as target_packet
"""Independent full GNU links and a finite symbol/string serialization ledger."""
from concurrent.futures import ThreadPoolExecutor
import collections,difflib,json,struct,subprocess
from tools.experiments import game_triple_transform_constructor_151669a0_compile as m
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_one_shot_timer_match import canonical_symbols,symbol_rows
from tools.check_game_data_layout import audit_layout
O=m.O;B=m.B;R=m.R;C=m.C
def link(label,owner):
    s=(B/'conker/build/conker.ld').read_text();old='build/src/game/generated_193E50.c.o';assert s.count(old)==1;s=s.replace(old,owner.relative_to(C).as_posix());script=O/(label+'.ld');elf=O/(label+'.elf');script.write_text(s)
    q=subprocess.run(['mips-linux-gnu-ld','-T',script.relative_to(C).as_posix(),*['-T'+n for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-link.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr;return elf
def main():
    target_packet.prepare()
    with ThreadPoolExecutor(max_workers=2)as pool:
        jobs=[pool.submit(link,'replay-reference-image',O/'replay-independent-original-generated-owner.o'),pool.submit(link,'replay-proposed-image',O/'replay-actual-make/src/game/generated_193E50.c.o')];results=[j.result()for j in jobs]
    before=(B/'conker/build/conker.us.elf').read_bytes();after=results[1].read_bytes();assert after==results[0].read_bytes()and len(after)==len(before)
    oldsec,newsec=sections(B/'conker/build/conker.us.elf'),sections(results[1]);assert set(oldsec)==set(newsec);changed=[n for n in oldsec if oldsec[n]!=newsec[n]];assert set(changed)<={'.game','.symtab','.strtab'}
    removed=list((canonical_symbols(before)-canonical_symbols(after)).elements());added=list((canonical_symbols(after)-canonical_symbols(before)).elements());assert len(removed)==len(added)==1 and removed[0][0]==added[0][0]==m.FN and removed[0][2]==12 and added[0][2]==432
    game=bytearray(oldsec['.game'][1]);game[0x1669A0:0x166b50]=(O/'original-slot.bin').read_bytes();assert bytes(game)==newsec['.game'][1]
    oldnames=[r[1]for r in symbol_rows(before)];newnames=[r[1]for r in symbol_rows(after)];a=oldsec['.strtab'][1].split(b'\0');b=newsec['.strtab'][1].split(b'\0');assert collections.Counter(a)==collections.Counter(b)
    def ledger(left,right):
        changes=[]
        for tag,a,z,b,y in difflib.SequenceMatcher(None,left,right,autojunk=False).get_opcodes():
            if tag!='equal':changes.append(dict(operation=tag,old_range=[a,z],new_range=[b,y],old=left[a:z],new=right[b:y]))
        return changes
    protected=audit_layout(results[1],C);assert protected['exact']
    q=dict(before_bytes=len(before),after_bytes=len(after),length_delta=0,changed_sections=changed,canonical_definition_change=dict(removed=removed,added=added),symbol_sequence_changes=ledger(oldnames,newnames),string_sequence_changes=ledger([x.decode()for x in a],[x.decode()for x in b]),all_other_definitions_and_loaded_sections_preserved=True,protected_data=protected,independent_ASM_and_C_complete_images_equal=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-image-probe.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if 'sequence'in k or k in('length_delta','changed_sections')}),flush=True)
if __name__=='__main__':main()
