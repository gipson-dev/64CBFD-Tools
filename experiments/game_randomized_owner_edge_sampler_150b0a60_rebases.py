"""Sixteen real GNU links for the independent original and three normalized streams."""

import csv, io, json, struct, subprocess

from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_compile as m
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_packet as target_packet

from tools.experiments.game_randomized_owner_edge_sampler_150b0a60_owner import assemble

from tools.experiments.game_local_vector_transform_15117da4_match import assembly

from tools.experiments.game_actor_classifier_candidates import sections

def normalize(data,refs):

    rows={int(x['offset'],0):x for x in csv.DictReader(io.StringIO((m.O/'replay-proposed-guards.csv').read_text()))if x['function']==m.FN}
    assert len(rows)==5
    decode=lambda s:[]if s in('', '-')else[tuple(x.split(':',1))for x in s.split(';')]
    out=bytearray();bindings={}
    def emit(word,rr):
        at=len(out);out.extend(struct.pack('>I',word))
        if rr:bindings[at]=rr
    for off in range(0,len(data),4):
        word=struct.unpack_from('>I',data,off)[0];rr=refs.get(off,[]);row=rows.get(off)
        if row:
            assert word==int(row['expected'],0)and rr==decode(row['expected_relocations'])
            emit(int(row['replacement'],0),decode(row['replacement_relocations']))
            if row['insert_after']:emit(int(row['insert_after'],0),decode(row['insert_after_relocations']))
        else:emit(word,rr)
    assert len(out)==468
    return bytes(out),bindings


def main():
    target_packet.prepare()

    proof=json.loads((m.O/"replay-pad-screen.json").read_bytes())

    assert proof["guard_rows"]==5

    assert proof["proposed_guard_SHA256"]==__import__("hashlib").sha256((m.O/"replay-proposed-guards.csv").read_bytes()).hexdigest()

    syms={n:row[1]for _,n,row,_ in m.symbol_rows((m.B/"conker/build/conker.us.elf").read_bytes())if n}

    streams=[];name="rebase_randomized_owner_edge_sampler"

    for label,path in(

        ("original",m.O/"replay-original-target.o"),

        ("raw-normalized",m.O/"selected-owner.o"),

        ("generic",m.O/"replay-selected-generic-owner.o"),

        ("generated",m.O/"replay-selected-generated-owner.o"),

    ):

        data,refs=m.payload(path,m.FN)

        if label=="raw-normalized":data,refs=normalize(data,refs)

        obj=assemble(assembly(data,refs,name),"snapshot-rebase-"+label)

        streams.append((label,obj,data,refs))

    assert all((data,refs)==streams[0][2:]for _,_,data,refs in streams)

    assert {kind for _,_,_,refs in streams for rows in refs.values()for kind,_ in rows}=={"R_MIPS_HI16","R_MIPS_LO16","R_MIPS_26"}

    out=m.O/"replay-snapshot-rebases";out.mkdir(exist_ok=True);links=0

    for group in range(4):

        entry=0x150B0A60+group*0x1000000;truth=None

        for label,obj,data,refs in streams:

            names=sorted({n for rows in refs.values()for _,n in rows})

            places={n:syms[n]+group*0x10100 if any(k=="R_MIPS_26"and s==n for rows in refs.values()for k,s in rows)

                    else(0x80007FF0,0x80008010,0x8000FFF0,0x80010010)[group]+0x10010*i

                    for i,n in enumerate(names)}

            script=out/(str(group)+"-"+label+".ld");elf=script.with_suffix(".elf")

            script.write_text("\n".join(n+" = "+hex(v)+";"for n,v in places.items())+

                "\nSECTIONS { .text "+hex(entry)+" : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n")

            p=subprocess.run(["mips-linux-gnu-ld","-EB","-m","elf32btsmip","-T",str(script),

                "-e",name,str(obj),"-o",str(elf)],cwd=m.R,capture_output=True,text=True)

            assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr

            at,text=sections(elf)[".text"];words=m.bound_blob(data,refs,places)

            assert at==entry and text[:468]==struct.pack(">117I",*words)

            assert text[468:]==bytes(len(text)-468)

            if truth is None:truth=words

            else:assert truth==words

            links+=1

    q=dict(actual_GNU_links=links,placement_groups=4,relocation_sites=len(streams[0][3]),

        HI16_LO16_relocations=sum(k in("R_MIPS_HI16","R_MIPS_LO16")for rows in streams[0][3].values()for k,_ in rows),

        independent_original_checked_raw_derivation_and_both_padders_equal=True,

        moved_constant_bindings_and_HI16_LO16_carries_qualified=True,

        all117_linked_words_equal=True,source_installed=target_packet.installed(),matching_credit=0)

    (m.O/"replay-snapshot-rebase-screen.json").write_text(json.dumps(q,indent=2)+"\n")

    print(json.dumps(q),flush=True);return q
