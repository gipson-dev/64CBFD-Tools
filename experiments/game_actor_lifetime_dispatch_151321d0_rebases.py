"""Sixteen real GNU links for the independent original and three normalized streams."""

import csv, io, json, struct, subprocess

from tools.experiments import game_actor_lifetime_dispatch_151321d0_compile as m
from tools.experiments import game_actor_lifetime_dispatch_151321d0_packet as target_packet

from tools.experiments.game_actor_lifetime_dispatch_151321d0_owner import assemble

from tools.experiments.game_local_vector_transform_15117da4_match import assembly

from tools.experiments.game_actor_classifier_candidates import sections


def main():
    target_packet.prepare()

    proof=json.loads((m.O/"replay-pad-screen.json").read_bytes())

    assert proof["guard_rows"]==44

    assert proof["proposed_guard_SHA256"]==__import__("hashlib").sha256((m.O/"replay-proposed-guards.csv").read_bytes()).hexdigest()

    syms={n:row[1]for _,n,row,_ in m.symbol_rows((m.B/"conker/build/conker.us.elf").read_bytes())if n}

    streams=[];name="rebase_actor_lifetime_dispatch"

    for label,path in(

        ("original",m.O/"replay-original-target.o"),

        ("raw-normalized",m.O/"selected-owner.o"),

        ("generic",m.O/"replay-selected-generic-owner.o"),

        ("generated",m.O/"replay-selected-generated-owner.o"),

    ):

        data,refs=m.payload(path,m.FN)
        if label=="raw-normalized":
            copy=bytearray(data)
            for row in (row for row in csv.DictReader((m.O/"replay-proposed-guards.csv").open())if row['function']==m.FN):
                off=int(row['offset'],0);assert struct.unpack_from('>I',data,off)[0]==int(row['expected'],0)
                decode=lambda value:[]if value=='-'else[tuple(item.split(':',1))for item in value.split(';')]
                assert refs.get(off,[])==decode(row['expected_relocations']);struct.pack_into('>I',copy,off,int(row['replacement'],0));repl=decode(row['replacement_relocations'])
                if repl:refs[off]=repl
                else:refs.pop(off,None)
            data=bytes(copy)



        obj=assemble(assembly(data,refs,name),"snapshot-rebase-"+label)

        streams.append((label,obj,data,refs))

    assert all((data,refs)==streams[0][2:]for _,_,data,refs in streams)

    assert {kind for _,_,_,refs in streams for rows in refs.values()for kind,_ in rows}=={"R_MIPS_HI16","R_MIPS_LO16","R_MIPS_26"}

    out=m.O/"replay-snapshot-rebases";out.mkdir(exist_ok=True);links=0

    for group in range(4):

        entry=0x151321D0+group*0x1000000;truth=None

        for label,obj,data,refs in streams:

            names=sorted({n for rows in refs.values()for _,n in rows})

            base=(0x80007FF0,0x80008010,0x8000FFF0,0x80010010)[group]
            places={}
            for n in names:
                if n in ('D_800898B0','D_80089914','D_8008997C','D_80089988'):places[n]=base+int(n[2:],16)-0x800898B0
                elif n=='D_800BE9E4':places[n]=base+0x10000
                else:places[n]=syms[n]+group*0x10100

            script=out/(str(group)+"-"+label+".ld");elf=script.with_suffix(".elf")

            script.write_text("\n".join(n+" = "+hex(v)+";"for n,v in places.items())+

                "\nSECTIONS { .text "+hex(entry)+" : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n")

            p=subprocess.run(["mips-linux-gnu-ld","-EB","-m","elf32btsmip","-T",str(script),

                "-e",name,str(obj),"-o",str(elf)],cwd=m.R,capture_output=True,text=True)

            assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr

            at,text=sections(elf)[".text"];words=m.bound_blob(data,refs,places)

            assert at==entry and text[:476]==struct.pack(">119I",*words)

            assert text[476:]==bytes(len(text)-476)

            if truth is None:truth=words

            else:assert truth==words

            links+=1

    q=dict(actual_GNU_links=links,placement_groups=4,relocation_sites=len(streams[0][3]),

        HI16_LO16_relocations=sum(k in("R_MIPS_HI16","R_MIPS_LO16")for rows in streams[0][3].values()for k,_ in rows),

        independent_original_checked_raw_derivation_and_both_padders_equal=True,

        moved_constant_bindings_and_HI16_LO16_carries_qualified=True,

        all119_linked_words_equal=True,source_installed=target_packet.installed(),matching_credit=0)

    (m.O/"replay-snapshot-rebase-screen.json").write_text(json.dumps(q,indent=2)+"\n")

    print(json.dumps(q),flush=True);return q
