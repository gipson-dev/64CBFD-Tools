"""Two whole-image links and a complete byte prediction with exact metadata cycles."""
from pathlib import Path
from tools.experiments import game_actor_corner_quad_1506e2cc_packet as target_packet
from concurrent.futures import ThreadPoolExecutor
import collections,hashlib,json,shutil,struct,subprocess,sys,time
root=target_packet.ROOT;out=target_packet.OUT;baseline=out/'baseline';conker=root/'conker'
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_one_shot_timer_match import canonical_symbols
from tools.check_game_data_layout import audit_layout
from tools.experiments.game_actor_state_tick_integration import symbol_rows
TARGETS={'func_1506E2CC':(0x1506e2cc,416)}

SERIALIZATION_CYCLES=[]

def prediction(before):
    expected=bytearray(before);all_rows=symbol_rows(before);rows={}
    for name in [n for group in SERIALIZATION_CYCLES for n in group]+['func_1506E2CC']:
        hits=[row for row in all_rows if row[1]==name];assert len(hits)==1,name;rows[name]=hits[0]
    for group in SERIALIZATION_CYCLES:
        entries=[rows[name]for name in group]
        assert all(entries[i+1][0]==entries[i][0]+16 and entries[i+1][3]==entries[i][3]+len(group[i])+1 for i in range(len(group)-1))
        first=entries[0][3];old=b''.join(n.encode()+b'\0'for n in group);assert before[first:first+len(old)]==old
        order=group[1:]+group[:1];replacement=b''.join(n.encode()+b'\0'for n in order);assert len(old)==len(replacement)
        expected[first:first+len(old)]=replacement;string_base=first-entries[0][2][0];position=first
        for slot,name in zip(entries,order):
            fields=(position-string_base,*rows[name][2][1:]);struct.pack_into('>IIIBBH',expected,slot[0],*fields);position+=len(name)+1
    offset,name,fields,string=rows['func_1506E2CC'];assert fields[1:3]==(0x1506e2cc,12);struct.pack_into('>I',expected,offset+8,416)
    h=struct.unpack_from('>16sHHIIIIIHHHHHH',before);headers=[struct.unpack_from('>10I',before,h[6]+i*h[11])for i in range(h[12])];sh=headers[fields[-1]];code_offset=sh[4]+0x1506e2cc-sh[3]
    original=(out/'original-function.bin').read_bytes();assert len(original)==416;expected[code_offset:code_offset+416]=original
    return bytes(expected)

def link(label,owner):
    text=(baseline/'conker/build/conker.ld').read_text();old='build/src/game_981E0.c.o';assert text.count(old)==1
    text=text.replace(old,owner.relative_to(conker).as_posix())
    for caller in ('game_A28B0',):
        private=out/('pad-probe/'+caller+'-after.o')
        assert private.read_bytes()==(baseline/('conker/build/src/'+caller+'.c.o')).read_bytes()
        old='build/src/'+caller+'.c.o';assert text.count(old)==1
        text=text.replace(old,private.relative_to(conker).as_posix())
    script=out/(label+'.ld');script.write_text(text);elf=out/(label+'.elf')
    args=['mips-linux-gnu-ld','-T',script.relative_to(conker).as_posix(),*['-T'+n for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(conker).as_posix()]
    start=time.monotonic();result=subprocess.run(args,cwd=conker,capture_output=True,text=True)
    (out/(label+'-link.txt')).write_text(result.stdout+result.stderr);assert result.returncode==0,result.stderr
    return elf,dict(label=label,exit=result.returncode,seconds=round(time.monotonic()-start,3),command=args)

def main():
    target_packet.prepare()
    assert json.loads((out/'actual-make.json').read_bytes())['independent_original_ASM_target_in_unchanged_whole_owner_equal']
    reference_owner=out/'independent-original-owner/src/game_981E0.c.o';reference_owner.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(out/'independent-original-owner.o',reference_owner)
    assert reference_owner.read_bytes()==(out/'independent-original-owner.o').read_bytes()
    with ThreadPoolExecutor(max_workers=2)as pool:
        futures=[pool.submit(link,'reference-image',reference_owner),
                 pool.submit(link,'proposed-image',out/'actual-owner/src/game_981E0.c.o')]
        results=[f.result()for f in futures]
    reference,selected=results[0][0],results[1][0];assert reference.read_bytes()==selected.read_bytes()
    before=(baseline/'conker/build/conker.us.elf').read_bytes();after=selected.read_bytes();assert len(before)==len(after)
    old_sections,new_sections=sections(baseline/'conker/build/conker.us.elf'),sections(selected);assert set(old_sections)==set(new_sections)
    changed=[n for n in old_sections if old_sections[n]!=new_sections[n]];assert set(changed)<={'.game','.symtab','.strtab'},changed
    assert collections.Counter(old_sections['.strtab'][1].split(b'\0'))==collections.Counter(new_sections['.strtab'][1].split(b'\0'))
    game_start=old_sections['.game'][0];ranges=[(va-game_start,va-game_start+n)for va,n in TARGETS.values()]
    delta=[i for i,(a,b)in enumerate(zip(old_sections['.game'][1],new_sections['.game'][1]))if a!=b]
    assert delta and all(any(lo<=i<hi for lo,hi in ranges)for i in delta)
    old,new=canonical_symbols(before),canonical_symbols(after);removed=list((old-new).elements());added=list((new-old).elements())
    assert len(removed)==len(added)==1 and all(row[0]in TARGETS for row in removed+added),(removed,added)
    for row in removed:assert row[1]==TARGETS[row[0]][0]and row[2]==12
    for row in added:assert row[1:3]==TARGETS[row[0]]
    predicted=prediction(before);assert predicted==after,'Full byte prediction differs; no metadata mask is permitted'
    (out/'strict-predicted-image.elf').write_bytes(predicted)
    protected=audit_layout(selected,conker);assert protected['exact']
    q=dict(independent_original_ASM_complete_reference_equal=True,actual_private_GNU_Make_owner=True,
           whole_image_exclusions=0,changed_bytes=sum(a!=b for a,b in zip(before,after)),target_code_changed_bytes=len(delta),
           changed_ELF_sections=changed,target_size_and_explicit_serialization_cycles_only=True,symbol_serialization_cycles=SERIALIZATION_CYCLES,named_definition_changes=dict(removed=removed,added=added),
           all_other_named_definitions_addresses_extents_and_string_multiplicities_preserved=True,
           exported_definition_count=json.loads((out/'pad-probe.json').read_bytes())['exported_definitions_preserved'],protected_data=protected,links=[row for elf,row in results],
           predicted_ELF_sha256=hashlib.sha256(after).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (out/'private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
