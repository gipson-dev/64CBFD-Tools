"""Sixteen real GNU links for the independent original and three normalized streams."""

import csv, io, json, struct, subprocess

from tools.experiments import game_viewport_dimension_tables_15015fbc_compile as m

from tools.experiments.game_viewport_dimension_tables_15015fbc_owner import assemble

from tools.experiments.game_local_vector_transform_15117da4_match import assembly

from tools.experiments.game_actor_classifier_candidates import sections


def main():

    proof=json.loads((m.O/"pad-screen.json").read_bytes())

    assert proof["guard_rows"]==100

    assert proof["proposed_guard_SHA256"]==__import__("hashlib").sha256((m.O/"proposed-guards.csv").read_bytes()).hexdigest()

    syms={n:row[1]for _,n,row,_ in m.symbol_rows((m.B/"conker/build/conker.us.elf").read_bytes())if n}

    streams=[];name="rebase_viewport_dimension_tables"

    for label,path in(

        ("original",m.O/"original-target.o"),

        ("raw-normalized",m.O/"selected-owner.o"),

        ("generic",m.O/"selected-generic-owner.o"),

        ("generated",m.O/"selected-generated-owner.o"),

    ):

        data,refs=m.payload(path,m.FN)
        if label=="raw-normalized":
            from tools.experiments.game_viewport_dimension_tables_15015fbc_owner import normalize
            rows=[row for row in csv.DictReader((m.O/'proposed-guards.csv').open())if row['function']==m.FN]
            data,refs=normalize(data,refs,rows)

        obj=assemble(assembly(data,refs,name),"snapshot-rebase-"+label)

        streams.append((label,obj,data,refs))

    assert all((data,refs)==streams[0][2:]for _,_,data,refs in streams)

    assert {kind for _,_,_,refs in streams for rows in refs.values()for kind,_ in rows}=={"R_MIPS_HI16","R_MIPS_LO16"}

    out=m.O/"snapshot-rebases";out.mkdir(exist_ok=True);links=0

    for group in range(4):

        entry=0x15015FBC+group*0x1000000;truth=None

        for label,obj,data,refs in streams:

            names=sorted({n for rows in refs.values()for _,n in rows})

            base=(0x80007FF0,0x80008010,0x8000FFF0,0x80010010)[group]
            places={}
            for n in names:
                assert 0x800be638<=syms[n]<0x800be6b8
                places[n]=base+syms[n]-0x800be638

            script=out/(str(group)+"-"+label+".ld");elf=script.with_suffix(".elf")

            script.write_text("\n".join(n+" = "+hex(v)+";"for n,v in places.items())+

                "\nSECTIONS { .text "+hex(entry)+" : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n")

            p=subprocess.run(["mips-linux-gnu-ld","-EB","-m","elf32btsmip","-T",str(script),

                "-e",name,str(obj),"-o",str(elf)],cwd=m.R,capture_output=True,text=True)

            assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr

            at,text=sections(elf)[".text"];words=m.bound_blob(data,refs,places)

            assert at==entry and text[:424]==struct.pack(">106I",*words)

            assert text[424:]==bytes(len(text)-424)

            if truth is None:truth=words

            else:assert truth==words

            links+=1

    q=dict(actual_GNU_links=links,placement_groups=4,relocation_sites=len(streams[0][3]),

        HI16_LO16_relocations=sum(k in("R_MIPS_HI16","R_MIPS_LO16")for rows in streams[0][3].values()for k,_ in rows),

        independent_original_checked_raw_derivation_and_both_padders_equal=True,

        moved_constant_bindings_and_HI16_LO16_carries_qualified=True,

        all106_linked_words_equal=True,source_installed=False,matching_credit=0)

    (m.O/"snapshot-rebase-screen.json").write_text(json.dumps(q,indent=2)+"\n")

    print(json.dumps(q),flush=True);return q

if __name__=="__main__":main()
