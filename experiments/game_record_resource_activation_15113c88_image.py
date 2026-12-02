"""Independent original/C full links and every-byte image prediction, no exclusions."""

from concurrent.futures import ThreadPoolExecutor

from collections import Counter,defaultdict

import hashlib,json,struct,subprocess

from tools.experiments import game_record_resource_activation_15113c88_compile as m
from tools.experiments import game_record_resource_activation_15113c88_packet as target_packet

from tools.tests.test_game_one_shot_timer_match import canonical_symbols,symbol_rows

from tools.experiments.game_actor_classifier_candidates import sections

from tools.check_game_data_layout import audit_layout

def link(label,owner):
    label="replay-"+label

    text=(m.B/"conker/build/conker.ld").read_text()

    old="build/src/game/generated_13D350.c.o";assert text.count(old)==1

    text=text.replace(old,owner.relative_to(m.C).as_posix())

    oldcaller='build/src/game_45B80.c.o';assert text.count(oldcaller)==1

    assert(m.O/'replay-actual-caller-proposed-owner.o').read_bytes()==(m.B/'conker/build/src/game_45B80.c.o').read_bytes()

    text=text.replace(oldcaller,(m.O/'replay-actual-caller-proposed-owner.o').relative_to(m.C).as_posix())

    script=m.O/(label+".ld");elf=script.with_suffix(".elf");script.write_text(text)

    q=subprocess.run(["mips-linux-gnu-ld","-T",script.relative_to(m.C).as_posix(),

        *["-T"+n for n in("undefined_syms.us.txt","undefined_funcs.us.txt","undefined_syms_auto.txt","undefined_funcs_auto.txt")],

        "--no-check-sections","--no-warn-mismatch","-o",elf.relative_to(m.C).as_posix()],

        cwd=m.C,capture_output=True,text=True)

    (m.O/(label+"-link.log")).write_text(q.stdout+q.stderr)

    assert q.returncode==0,q.stderr

    return elf

def headers(data):

    h=struct.unpack_from(">16sHHIIIIIHHHHHH",data)

    ss=[struct.unpack_from(">10I",data,h[6]+i*h[11])for i in range(h[12])]

    string=ss[h[13]];names=data[string[4]:string[4]+string[5]]

    return ss,lambda s:names[s[0]:].split(b"\0",1)[0]

def main():
    target_packet.prepare()

    actual=json.loads((m.O/"replay-snapshot-actual-recipe.json").read_bytes())

    assert actual["actual_Make_commands"]==8 and actual["comparison_exclusions"]==0

    assert actual["fresh_padded_target_every_byte_equal_both_padders"] and actual["fresh_padded_caller_every_byte_equal_original_production"]

    with ThreadPoolExecutor(max_workers=2)as pool:

        jobs=[pool.submit(link,"snapshot-reference-image",m.O/"replay-independent-original-generic-owner.o"),

              pool.submit(link,"snapshot-proposed-image",m.O/"replay-actual-proposed-owner.o")]

        reference_path,proposed_path=[j.result()for j in jobs]

    before=(m.B/"conker/build/conker.us.elf").read_bytes()

    independent=reference_path.read_bytes();after=proposed_path.read_bytes()

    assert independent==after and len(after)==len(before)

    removed=list((canonical_symbols(before)-canonical_symbols(after)).elements())

    added=list((canonical_symbols(after)-canonical_symbols(before)).elements())

    assert len(removed)==len(added)==1 and removed[0][0]==added[0][0]==m.FN

    assert removed[0][2]==12 and added[0][2]==460

    ss,name=headers(before);other,_=headers(independent);assert ss==other

    game=next(s for s in ss if name(s)==b".game");assert game[3]==0x15000000

    begin=game[4]+0x113C88;end=game[4]+0x113E54

    predicted=bytearray(before);slot=(m.O/"original-func_15113C88.bin").read_bytes()

    assert len(slot)==460;predicted[begin:end]=slot

    matches=[row for row in symbol_rows(before)if row[1]==m.FN];assert len(matches)==1

    at,_,fields,_=matches[0];assert fields[1:3]==(0x15113C88,12)

    struct.pack_into(">I",predicted,at+8,460)

    baseline_rows=symbol_rows(bytes(predicted));reference_rows=symbol_rows(independent)

    canonical=lambda rows:Counter((n,*f[1:])for _,n,f,_ in rows)

    assert canonical(baseline_rows)==canonical(reference_rows)and len(baseline_rows)==len(reference_rows)

    sym=next(s for s in ss if s[1]==2);strings=ss[sym[6]]

    old_strings=bytes(predicted[strings[4]:strings[4]+strings[5]])

    new_strings=independent[strings[4]:strings[4]+strings[5]]

    assert Counter(old_strings.split(b"\0"))==Counter(new_strings.split(b"\0"))

    definitions=defaultdict(list)

    for _,n,f,_ in baseline_rows:definitions[(n,*f[1:])].append(f)

    for offset,n,f,_ in reference_rows:

        prior=definitions[(n,*f[1:])].pop()

        assert prior[1:]==f[1:]

        assert new_strings[f[0]:].split(b"\0",1)[0].decode()==n

        struct.pack_into(">IIIBBH",predicted,offset,f[0],*prior[1:])

    assert not any(definitions.values())

    predicted[strings[4]:strings[4]+strings[5]]=new_strings

    assert bytes(predicted)==after,"Every ELF byte; zero exclusions"

    target=m.O/"replay-snapshot-strict-predicted-image.elf";target.write_bytes(predicted)

    protected=audit_layout(target,m.C);assert protected["exact"]

    changed_sections=[n for n,v in sections(m.B/"conker/build/conker.us.elf").items()

                      if sections(target)[n]!=v]

    assert set(changed_sections)<={".game",".symtab",".strtab"}

    controls=[]

    for label,offset in(("target-code",begin),("neighbor-code",begin-4),

                         ("target-extent",at+11),("unrelated-header",24)):

        bad=bytearray(after);bad[offset]^=1

        try:assert bad==predicted

        except AssertionError:controls.append(label)

        else:raise AssertionError(("Ineffective image control",label))

    code=sum(a!=b for a,b in zip(before[begin:end],after[begin:end]))

    total=sum(a!=b for a,b in zip(before,after))

    q=dict(whole_image_exclusions=0,all_ELF_bytes_reconstructed=True,

        independent_original_ASM_and_actual_C_image_equal=True,ELF_growth_bytes=0,

        target_slot_bytes=460,target_words=115,alignment_words=0,

        changed_bytes=total,target_code_changed_bytes=code,metadata_changed_bytes=total-code,

        only_definition_change=[m.FN,12,460],changed_sections=changed_sections,

        symbol_order_positions_changed=sum(a[1]!=b[1]for a,b in zip(baseline_rows,reference_rows)),

        finite_symbol_and_string_permutation_derived_only_from_original_ASM_link=True,

        every_other_loaded_byte_definition_and_address_preserved=True,
        repaired_caller_complete_owner_included_and_byte_identical=True,

        protected_data=protected,effective_image_controls=controls,

        predicted_ELF_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),

        source_installed=target_packet.installed(),matching_credit=0)

    (m.O/"replay-snapshot-strict-image.json").write_text(json.dumps(q,indent=2)+"\n")

    print(json.dumps(q),flush=True);return q
