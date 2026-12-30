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


def original_registers(code):
    """Undo only the t5-t9 rotation in the geometry loop."""
    undo = {15: 13, 13: 14, 24: 15, 25: 24, 14: 25}
    result = bytearray(code)
    changes = 0
    for index in range(211, 601):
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
    assert changes == 184
    return result


def verify(source, compact, padded):
    pin = ribbon.PIN
    old = "if (previous < 0)"
    new = ("/* Keep the wrap test explicit for the retail temporary registers. */\n"
           "                if ((previous < 0) != 0)")
    assert pin["body"].count(old) == 1
    body = pin["body"].replace(old, new)
    assert source.read_text().count(pin["replacement"].replace(old, new)) == 1
    streams = {"retail": ribbon.retail()}
    for label, obj, digest, refs in [
        ("raw", compact, "fc5c8e66b8294566429b28ef3e5a775ac47aca11e691a11eea3ff54defc36ce2", "refs"),
        ("padded", padded, pin["normalized_sha256"], "normalized_refs"),
    ]:
        code, relocations = payload(obj, ribbon.NAME)
        assert sha256(code).hexdigest() == digest
        if label == "raw":
            assert sha256(original_registers(code)).hexdigest() == pin["raw_sha256"]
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
