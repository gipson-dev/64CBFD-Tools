from tools.experiments import game_linked_effect_constructor_151cd4c0_packet as target_packet
"""Private checked normalization, both whole-owner padders and original ASM."""
import csv, hashlib, io, json, shutil, struct, subprocess, sys
from tools.experiments import game_linked_effect_constructor_151cd4c0_compile as m
from tools import pad_generated_object as pg
sys.modules["pad_generated_object"]=pg
from tools import pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
from tools.tests.game_owner_pool import normalized_pools

OWNER="generated_1FA770"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def assemble(text,label):
    label="replay-"+label
    src=m.O/(label+".s");obj=src.with_suffix(".o");src.write_text(text)
    p=subprocess.run(["mips-linux-gnu-as","-EB","-mtune=vr4300","-march=vr4300","-mabi=32",
        "-I","conker/include","-o",str(obj),str(src)],cwd=m.R,capture_output=True,text=True)
    assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr
    return obj

def emit(raw,kind,guards,overrides=None):
    if kind=="generic":
        return restore_labels(pc.emit_padded_assembly(raw,m.B/"conker/retail_layout.us.txt",OWNER,
            word_patches_path=guards,function_objects=overrides),m.O/"original-owner.s")
    return pg.emit_padded_assembly(raw,m.O/"original-owner.s",filename=OWNER,
        word_patches_path=guards,function_objects=overrides)

def main():
    target_packet.prepare()
    norm=json.loads((m.O/"replay-normalization-screen.json").read_bytes())
    symbolic=json.loads((m.O/"replay-complete-effect-first-explicit-symbolic-proof.json").read_bytes())
    guest=json.loads((m.O/"replay-complete-effect-first-explicit-guest-screen.json").read_bytes())
    assert norm["closed_dataflow_instruction_multiset_equal"] and symbolic["paths"]==2 and len(symbolic["effective_controls"])==4
    assert guest["cases"]==672 and guest["all80_payload_bytes_equal"]
    raw=m.O/"complete-effect-first-explicit-owner.o";before=m.O/"baseline-recipe-owner.o"
    baseline_guards=m.B/"conker/retail_word_patches.us.csv"
    prior=baseline_guards.read_bytes();assert prior.endswith(b"\n")
    assert prior==(m.R/"conker/retail_word_patches.us.csv").read_bytes()
    assert m.same_functions(before,raw,{m.FN})==51
    assert normalized_pools(before)==normalized_pools(raw)
    original=assemble((m.O/"original-func_151cd4c0.s").read_text().replace(
        "endlabel "+m.FN,".size "+m.FN+",.-"+m.FN),"snapshot-original-target")
    a,ar=m.payload(raw,m.FN);b,br=m.payload(original,m.FN)
    assert len(a)==len(b)==436
    symbols={n:row[1]for _,n,row,_ in m.symbol_rows((m.B/"conker/build/conker.us.elf").read_bytes())if n}
    assert struct.pack(">109I",*m.bound_blob(b,br,symbols))==(m.O/"original-function.bin").read_bytes()
    fields=next(csv.reader(io.StringIO(prior.decode())))
    def refs(rows,off):return "|".join(kind+":"+name for kind,name in rows.get(off,[])) or "-"
    rows=[]
    for off in range(0,len(a),4):
        av,bv=struct.unpack_from(">I",a,off)[0],struct.unpack_from(">I",b,off)[0]
        old,new=refs(ar,off),refs(br,off)
        if av==bv and old==new:continue
        rows.append(dict(filename=OWNER,function=m.FN,offset=hex(off),expected=f"0x{av:08X}",
            replacement=f"0x{bv:08X}",expected_relocations=old,replacement_relocations=new,
            note="Normalize closed call-frame size, register allocation and instruction schedule",
            insert_after="",insert_after_relocations="",omit="false"))
    assert len(rows)==85,len(rows)
    suffix=io.StringIO(newline="")
    writer=csv.DictWriter(suffix,fieldnames=fields,lineterminator="\n");writer.writerows(rows)
    guards=m.O/"replay-snapshot-proposed-guards.csv";guards.write_bytes(prior+suffix.getvalue().encode())
    outputs={}
    for phase,obj,guard in(("before",before,baseline_guards),("snapshot",raw,guards)):
        for kind in("generic","generated"):
            result=assemble(emit(obj,kind,guard),phase+"-"+kind+"-snapshot-owner")
            outputs[phase,kind]=result
            if phase=="before":
                assert result.read_bytes()==(m.O/"before-owner.o").read_bytes(),(phase,kind)
            else:
                assert m.payload(result,m.FN)==(b,br),(phase,kind)
                assert m.same_functions(m.O/"before-owner.o",result,{m.FN})==51
                assert normalized_pools(m.O/"before-owner.o")==normalized_pools(result)
                independent=assemble(emit(obj,kind,baseline_guards,{m.FN:original}),
                                     "independent-original-"+kind+"-snapshot-owner")
                assert independent.read_bytes()==result.read_bytes(),kind
    assert outputs["snapshot","generated"].read_bytes()==outputs["snapshot","generic"].read_bytes()
    # A wrong expected instruction must fail rather than silently preserving or
    # applying a guard to another source. The complete prior prefix stays fixed.
    bad=[dict(r)for r in rows];bad[0]["expected"]=hex(int(bad[0]["expected"],16)^1)
    buf=io.StringIO(newline="");w=csv.DictWriter(buf,fieldnames=fields,lineterminator="\n");w.writerows(bad)
    badguards=m.O/"replay-snapshot-wrong-expected.csv";badguards.write_bytes(prior+buf.getvalue().encode())
    try:emit(raw,"generated",badguards)
    except ValueError:guard_control=True
    else:raise AssertionError("Incorrect expected-word guard was accepted")
    q=dict(function=m.FN,raw_words=109,retail_slot_words=109,raw_frame=192,retail_frame=184,
        direct_words=24,checked_normalization_words=85,insertions=0,omissions=0,alignment_words=0,
        closed_dataflow_instruction_multiset_equal=True,
        symbolic_two_path_call_boundary_equivalence=True,
        guest_cases_with_all_request_and_payload_bytes_equal=672,
        both_padders_all109_words_and_bindings_equal_original=True,
        independent_original_substitution_whole_owner_every_byte_equal=True,
        all51_raw_and_padded_neighbors_unchanged=True,raw_and_padded_literal_pools_unchanged=True,
        all_original_ASM_jump_labels_retained=True,prior_guard_prefix_byte_preserved=True,
        wrong_expected_word_control_failed_closed=guard_control,
        raw_source_sha256=sha(m.O/"selected-snapshot-source.c"),
        raw_owner_sha256=sha(raw),padded_owner_sha256=sha(outputs["snapshot","generated"]),
        private_guard_sha256=sha(guards),source_installed=target_packet.installed(),matching_credit=0,
        pending="SDK32 source/ABI check, original caller, relocation rebases, strict image, two-root packet, production/recount/docs/graph/commit")
    (m.O/"replay-snapshot-pad-screen.json").write_text(json.dumps(q,indent=2)+"\n")
    print(json.dumps(q),flush=True)
    return q
