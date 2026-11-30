"""Private actor snapshot renderer frame recovery; no installed match credit.

The accepted production function remains its old placeholder. This experiment
only qualifies raw owner isolation and observed compiler homes/frame. It does
not qualify the C ABI, guest/native behavior, padding or the linked image.
"""
from pathlib import Path
import hashlib
import json
import os
import struct
import subprocess

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
from tools.experiments import game_actor_callback_frame_trace as observer

ROOT = Path(os.environ.get('CBFD_CONSUMER_ROOT', Path(__file__).resolve().parents[2])).resolve()
OUT = ROOT / 'conker/build/game-huffman-parents-151f8994-n132-private/next-target-screen'
FUNCTION = 'func_151895F4'
MANIFEST_SHA256 = '183970f7ea94c031ad94ca7ac8bc6baefc31a13bac6e7bd54f0f9cf01a2d8a76'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def inputs():
    path = OUT / 'frame-audit-manifest.json'
    assert sha(path) == MANIFEST_SHA256, 'Private frame manifest drift'
    q = json.loads(path.read_bytes())
    assert not q['source_installed'] and q['matching_credit'] == 0
    for name, digest in q['accepted_inputs'].items():
        assert sha(ROOT / name) == digest, ('Production input drift', name)
    for name, digest in q['private'].items():
        assert sha(OUT / name) == digest, ('Private evidence drift', name)
    assert observer.fingerprints(ROOT) == observer.COMPILERS
    return q


def compare_owner(candidate):
    _, before, _ = parse_object(OUT / 'before-owner.o')
    _, after, _ = parse_object(candidate)
    assert set(before) == set(after) and len(before) == 15
    for name in before:
        if name != FUNCTION:
            assert payload(OUT / 'before-owner.o', name) == payload(candidate, name), name
    assert normalized_pools(OUT / 'before-owner.o') == normalized_pools(candidate)
    return len(before) - 1


def fresh_owner(label):
    inputs()
    assert label in ('primary', 'sibling')
    work = OUT / ('frame-check-' + label)
    work.mkdir(exist_ok=True)
    command = json.loads((OUT / 'index-first-commands.json').read_bytes())['executed_raw_stages'][0]
    output = work / 'owner.o'
    command[command.index('-o') + 1] = output.relative_to(ROOT / 'conker').as_posix()
    assert ' ' not in command[command.index('-o') + 1], 'IDO output path must be relative and space-free'
    result = subprocess.run(command, cwd=ROOT / 'conker', capture_output=True, text=True)
    (work / 'diagnostics.txt').write_text(result.stdout + result.stderr)
    assert result.returncode == 0, result.stderr
    assert parse_object(output) == parse_object(OUT / 'index-first-owner.o')
    assert normalized_pools(output) == normalized_pools(OUT / 'index-first-owner.o')
    neighbors = compare_owner(output)
    symbols = {n: v[1] for _, n, v, _ in symbol_rows((ROOT / 'conker/build/conker.us.elf').read_bytes()) if n}
    raw, refs = payload(output, FUNCTION)
    words = bound_blob(raw, refs, symbols)
    assert len(words) == 109 and words[0] == 0x27BDFF70
    # These private homes are now literal retail addresses; no frame rebasing.
    truth = struct.unpack('>108I', (OUT / 'original-function.bin').read_bytes())
    assert sum(a == b for a, b in zip(words, truth)) == 50
    for word in (0x27A50064, 0x8FA60064, 0xAFA30084, 0x8FA30084):
        assert word in words, hex(word)
    for home in (0xAFA00058, 0x8FA00058):
        assert any(word & 0xFFE0FFFF == home for word in words), hex(home)
    return dict(raw_words=109, retail_words=108, direct_words=50, frame=144, unchanged_raw_neighbors=neighbors,
                unchanged_initialized_pools=True, source_installed=False, matching_credit=0)


def trace(label):
    assert label in ('index-first', 'opaque-word')
    where = OUT / ('trace-v2-' + label)
    q = json.loads((where / 'receipt.json').read_bytes())
    # Replay observation parsing and all capture/owned-consumer completion gates.
    replay = observer.validate_observations(where, (where / 'debugger.txt').read_text())
    assert all(replay[k] == q[k] for k in ('events', 'inputs', 'records'))
    assert q['completed'] and q['normal_object_identity']
    assert q['source_sha256'] == sha(OUT / (label + '.c'))
    assert q['compiler_sha256'] == observer.COMPILERS
    assert parse_object(where / 'trace.o') == parse_object(OUT / (label + '-owner.o'))
    assert normalized_pools(where / 'trace.o') == normalized_pools(OUT / (label + '-owner.o'))
    # Owner order is verified independently against all raw function symbols.
    _, funcs, _ = parse_object(OUT / (label + '-owner.o'))
    ordered = sorted(funcs, key=lambda n: funcs[n]['value'])
    ordinal = ordered.index(FUNCTION)
    parts = {}
    for stage, rows in q['records'].items():
        starts = [i for i, row in enumerate(rows) if row['name'] == 'ent']
        assert len(starts) == len(ordered) == 15
        part = rows[starts[ordinal]:starts[ordinal + 1]]
        defs = [row['length'] for row in part if row['name'] == 'def' and row['storage'] == 'M']
        assert len(defs) == 1
        parts[stage] = dict(local_bytes=defs[0], records=part)
    expected = (60, 68, 144) if label == 'index-first' else (52, 56, 128)
    assert (parts['frontend']['local_bytes'], parts['optimizer']['local_bytes']) == expected[:2]
    events = [e for e in q['events'] if e['event'] == 'frame-write' and e['frame'] == expected[2]]
    assert len(events) == 1
    event = events[0]
    assert event['saved'] == 48 and event['outgoing'] == 24 and event['temporary'] == 0
    assert event['locals'] == (72 if label == 'index-first' else 56)
    assert event['saved'] + event['outgoing'] + event['locals'] == event['frame']
    if label == 'index-first':
        m = [row for row in parts['optimizer']['records'] if row['storage'] == 'M']
        assert any(row['name'] == 'lda' and row['offset'] == -44 for row in m)
        assert any(row['name'] == 'str' and row['offset'] == -56 for row in m)
        assert any(row['name'] == 'rstr' and row['offset'] == -12 for row in m)
    return dict(frontend_locals=expected[0], optimizer_locals=expected[1],
                frame=expected[2], saved=48, outgoing=24,
                observed_completed_compiler=True, normal_object_identity=True)


def main():
    import sys
    print(json.dumps(fresh_owner(sys.argv[1] if len(sys.argv) > 1 else 'primary')))
    print(json.dumps({label: trace(label) for label in ('opaque-word', 'index-first')}))


if __name__ == '__main__':
    main()
