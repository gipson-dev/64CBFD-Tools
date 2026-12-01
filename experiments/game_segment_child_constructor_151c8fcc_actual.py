from tools.experiments import game_segment_child_constructor_151c8fcc_packet as target_packet
"""Replay the five real owner stages with the qualified private guard suffix."""
import json,shlex,subprocess,shutil,re,struct,time
from tools.experiments import game_segment_child_constructor_151c8fcc_compile as m
from tools.experiments.game_actor_classifier_candidates import sections
def main():
    target_packet.prepare()
    recipe=json.loads((m.O/"explicit-snapshot-commands.json").read_bytes())
    recipe=[[str(target_packet.TOOLROOT/x[9:]) if x.startswith("../tools/") else x for x in row]for row in recipe]
    assert len(recipe)==5
    old=(m.O/"explicit-snapshot-make").relative_to(m.C).as_posix()
    new=old
    guards=(m.O/"snapshot-proposed-guards.csv").relative_to(m.C).as_posix()
    canonical_input=old+"/src/game/generated_1F4650.c"
    # ECOFF records both the input path and the entire cc command (including -o).
    # Replay those exact owned paths, archiving prior scratch outputs first.
    recipe=[[x if x==canonical_input else x.replace(old,new)if old in x else guards if x=="retail_word_patches.us.csv"else x
             for x in row]for row in recipe]
    target=m.C/new/"src/game/generated_1F4650.c.o";target.parent.mkdir(parents=True,exist_ok=True)
    if (m.O/"snapshot-recipe-delta.json").exists() and not(m.O/"path-changed-raw-owner.o").exists():
        shutil.copyfile(target.with_suffix(".o.compact"),m.O/"path-changed-raw-owner.o")
        shutil.copyfile(m.O/"replay-snapshot-qualified-actual-Make.log",m.O/"before-canonical-input-path-Make.log")
    changed=m.O/"snapshot-qualified-make/src/game/generated_1F4650.c.o.compact"
    if changed.exists() and not(m.O/"output-path-changed-raw-owner.o").exists():
        shutil.copyfile(changed,m.O/"output-path-changed-raw-owner.o")
        shutil.copyfile(m.O/"replay-snapshot-qualified-actual-Make.log",m.O/"before-canonical-all-paths-Make.log")
    for suffix in("",".o.compact",".o.padded.s",".o"):
        prior=m.C/old/("src/game/generated_1F4650.c"+suffix)
        assert prior.resolve().is_relative_to(m.O.resolve()) and prior.stat().st_nlink==1
        archived=m.O/("before-qualified-replay-"+prior.name)
        if not archived.exists():shutil.copyfile(prior,archived)
    mk=m.O/"snapshot-qualified-actual.mk"
    mk.write_text("SHELL := /bin/sh\n.PHONY: all\nall:\n"+"".join(
        "\t"+" ".join(">"if x==">"else shlex.quote(x)for x in row)+"\n"for row in recipe))
    started=int(time.time())
    q=subprocess.run(["make","--no-print-directory","-f",str(mk),"all"],cwd=m.C,capture_output=True,text=True)
    finished=int(time.time())
    (m.O/"replay-snapshot-qualified-actual-Make.log").write_text(q.stdout+q.stderr)
    assert q.returncode==0,q.stderr
    fresh=target.with_suffix(".o.compact")
    old_raw=(m.O/"selected-snapshot-owner.o").read_bytes();new_raw=fresh.read_bytes()
    # The -g3 local string table records a decimal compilation timestamp for each
    # of 39 source records. Prove the ENTIRE raw object using only these typed
    # metadata substitutions, including unchanged lengths, offsets and all code.
    def debug_extent(data):
        h=struct.unpack_from(">16sHHIIIIIHHHHHH",data)
        ss=[struct.unpack_from(">10I",data,h[6]+i*h[11])for i in range(h[12])]
        st=ss[h[13]];names=data[st[4]:st[4]+st[5]]
        hits=[s for s in ss if names[s[0]:].split(b"\0",1)[0]==b".mdebug"]
        assert len(hits)==1
        return hits[0][4],hits[0][5]
    offset,size=debug_extent(old_raw)
    assert debug_extent(new_raw)==(offset,size) and len(old_raw)==len(new_raw)
    old_debug,new_debug=old_raw[offset:offset+size],new_raw[offset:offset+size]
    marker=canonical_input.encode()+b"\0"
    def timestamp_field(data):
        hits=[match.end()for match in re.finditer(re.escape(marker),data)
              if data[match.end():match.end()+10].isdigit()and data[match.end()+10:match.end()+11]==b"\0"]
        assert len(hits)==1,hits
        return hits[0]
    a=timestamp_field(old_debug);b=timestamp_field(new_debug)
    old_tag,new_tag=old_debug[a:a+10],new_debug[b:b+10]
    assert a==b and old_tag.isdigit() and new_tag.isdigit()
    assert old_debug[a+10]==new_debug[b+10]==0
    assert started<=int(new_tag)<=finished,(started,new_tag,finished)
    positions=[match.start()+1 for match in re.finditer(b"\0"+old_tag+b"\0",old_debug)]
    assert len(positions)==39 and a in positions
    predicted=bytearray(old_raw)
    for at in positions:
        assert new_debug[at:at+11]==new_tag+b"\0"
        predicted[offset+at:offset+at+10]=new_tag
    assert bytes(predicted)==new_raw,"Unexpected raw-object delta outside qualified timestamp fields"
    assert m.same_functions(m.O/"selected-snapshot-owner.o",fresh,set())==46
    metadata=dict(source_record_timestamp_fields=39,old_timestamp=old_tag.decode(),
        new_timestamp=new_tag.decode(),fresh_process_epoch_bounds=[started,finished],
        all_raw_object_bytes_equal_independent_metadata_prediction=True,
        every_function_and_binding_unchanged=True,comparison_exclusions=0)
    (m.O/"replay-snapshot-raw-debug-timestamp-audit.json").write_text(json.dumps(metadata,indent=2)+"\n")
    assert target.read_bytes()==(m.O/"replay-snapshot-generated-snapshot-owner.o").read_bytes()
    shutil.copyfile(target.with_suffix(".o.compact"),m.O/"replay-actual-selected-snapshot-owner.o")
    shutil.copyfile(target,m.O/"replay-actual-proposed-snapshot-owner.o")
    report=dict(actual_Make_commands=5,actual_Make_exit=0,
        fresh_raw_owner_every_byte_equal_metadata_prediction=True,
        fresh_raw_code_and_bindings_equal_selected=True,
        qualified_embedded_compilation_timestamp_fields=39,
        fresh_padded_owner_every_byte_equal_both_padders=True,
        canonical_real_compiler_input_and_output_paths_preserved=True,comparison_exclusions=0,
        unchanged_O2_g3_mips2_o32_profile=True,source_installed=target_packet.installed(),matching_credit=0)
    (m.O/"replay-snapshot-qualified-actual-commands.json").write_text(json.dumps(recipe,indent=2)+"\n")
    (m.O/"replay-snapshot-actual-recipe.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report),flush=True)
    return report
