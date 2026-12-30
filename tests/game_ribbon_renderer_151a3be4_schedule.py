"""Exercise the scheduled camera-facing ribbon with the original replay models.

Run as a module with the owner source, its IDO compact object and padded object.
"""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys

from tools.experiments import game_ribbon_renderer_151a3be4_recovery as ribbon
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import game_ribbon_renderer_151a3be4_callers as callers
from tools.tests import game_ribbon_renderer_151a3be4_native as native
from tools.tests import game_ribbon_renderer_151a3be4_oracle as guest


def remap(code, undo, start, stop, expected):
    result = bytearray(code)
    changes = 0
    for index in range(start, stop):
        offset = index * 4
        word = int.from_bytes(code[offset:offset + 4], "big")
        opcode = word >> 26
        if opcode == 0:
            fields = (21, 16, 11)
        elif opcode == 17:  # Only mfc1 and mtc1 use a GPR.
            fields = (16,) if (word >> 21 & 31) in (0, 4) else ()
        elif opcode == 3:
            fields = ()
        elif opcode in (1, 49):  # REGIMM selector or lwc1 destination.
            fields = (21,)
        else:
            fields = (21, 16)
        restored = word
        for shift in fields:
            reg = word >> shift & 31
            restored ^= (reg ^ undo.get(reg, reg)) << shift
        changes += restored != word
        result[offset:offset + 4] = restored.to_bytes(4, "big")
    assert changes == expected
    return result


def check_schedule(code, fitted):
    # Only the backward index and sample pointer change in the first 124 words.
    opening = remap(code, {4: 2, 2: 3}, 82, 113, 14)
    assert opening[:496] == fitted[:496]

    # Recover the previously verified suffix through the two temporary rotations.
    previous = remap(code, {14: 13, 15: 14, 24: 15, 25: 24, 13: 25}, 124, 601, 208)
    # Check the zero-normal moves directly before reconstructing the older
    # compiler order solely for the historical suffix hash.
    for first, last in ((292, 295), (426, 429)):
        i, j = first * 4, last * 4
        assert code[i:i+4] == fitted[i:i+4]
        assert code[j:j+4] == fitted[j:j+4]
        previous[i:i+4], previous[j:j+4] = previous[j:j+4], previous[i:i+4]
    original = remap(previous, {15: 13, 13: 14, 24: 15, 25: 24, 14: 25}, 211, 601, 184)
    assert sha256(original[496:]).hexdigest() == (
        "f2e0c8b732cee6b1965c71fd70345c5cfe52b105795743c3ca2237340d6d9d6a"
    )


def verify(source, compact, padded):
    pin = ribbon.PIN
    text = source.read_text()
    signature = "Gfx *func_151A3BE4("
    assert text.count(signature) == 1
    start = text.index(signature)
    assert text[:start].endswith(pin["replacement"].split(signature, 1)[0])
    body = text[start:text.index("\n}", start) + 2] + "\n"
    assert sha256(body.encode()).hexdigest() == "622ef49bfed3ceaaa5adf7527d7c3a777c1964a8868d8ae97582be48cf549af2"
    streams = {"retail": ribbon.retail()}
    for label, obj, digest, refs in [
        ("raw", compact, "25003cd44ef61df2e42473deffb0c83dd3844ef3a1d3a0ece3ef8aa714772250", "normalized_refs"),
        ("padded", padded, pin["normalized_sha256"], "normalized_refs"),
    ]:
        code, relocations = payload(obj, ribbon.NAME)
        assert sha256(code).hexdigest() == digest
        if label == "raw":
            check_schedule(code, payload(padded, ribbon.NAME)[0])
        assert relocations == {
            int(offset): list(map(tuple, entries)) for offset, entries in pin[refs].items()
        }
        streams[label] = bound_blob(code, relocations, ribbon.symbols())
    assert streams["padded"] == streams["retail"]
    with TemporaryDirectory() as temp, patch.object(ribbon, "programs", return_value=streams), \
            patch.dict(pin, body=body), patch.object(guest, "O", Path(temp)), \
            patch.object(callers, "O", Path(temp)), patch.object(native, "O", Path(temp)):
        assert guest.main()["cases_per_stream"] == 1052
        assert callers.main()["cases_per_stream"] == 2048
        assert len(native.main()["runs"]) == 15


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
