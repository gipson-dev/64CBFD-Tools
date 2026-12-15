"""Disassemble all retail direct call windows from the frozen ROM."""

from tools.tests.game_area_sampler_151432bc_match_guest import *
import capstone

cs = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS64 | capstone.CS_MODE_BIG_ENDIAN)
jm = json.loads((O / "map-v2.json").read_bytes())
inds = [(int(d["pc"], 16), int(d["rom"], 16)) for d in jm["sites"]]


def main():
    out = O / "callers-v18"
    out.mkdir()
    rom = (C / "conker.us.bin").read_bytes()
    assert (
        hashlib.sha256(rom).hexdigest()
        == json.loads((B / "fingerprints.json").read_bytes())["inputs"]["conker/conker.us.bin"]
    )
    for row, (pc, offset) in zip(jm["sites"], inds):
        caller = jm["callers"][row["caller"]]
        start = int(caller["start"], 16)
        size = caller["size_words"] * 4
        pos = offset - (pc - start)
        body = rom[pos : pos + size]
        assert hashlib.sha256(body).hexdigest() == caller["retail_sha256"]
        (out / (row["caller"] + ".bin")).write_bytes(body)
        lines = []
        for i in cs.disasm(body, start):
            s = "%08X %-8s %s" % (i.address, i.mnemonic, i.op_str.replace("$", ""))
            lines.append(s)

        assert len(lines) * 4 == size
        (out / (row["caller"] + ".txt")).write_text("\n".join(lines) + "\n")
