"""Compile one complete owner-sine callback and compare every raw neighbor."""
from pathlib import Path
import hashlib, json, os, struct, subprocess, sys

R = Path(os.environ.get('CBFD_CONSUMER_ROOT', Path(__file__).resolve().parents[2])).resolve()
BUILD = 'conker/build/game-owner-sine-color-updater-150f0e48-n223-private'
B = R / BUILD / 'baseline'
O = Path(os.environ.get('CBFD_OWNER_SINE_OUT', R / BUILD / 'focused-replay')).resolve()
sys.path.insert(0, str(R))
from tools.experiments.game_remaining_donor_candidates import compile_owner
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.pad_generated_object import parse_object
from tools.tests.game_owner_pool import normalized_pools

FN = 'func_150F0E48'
SRC = 'conker/src/game/generated_11C2B0.c'
FLAGS = ('-O2', '-g3')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
DECLS = '''typedef struct {
    u8 reserved0[0x14];
    EffectRayVector position;
    u8 reserved20[0x1B];
    u8 identity;
} SineEffectSource150F0E48;

typedef struct {
    SineEffectSource150F0E48 *source;
    u8 identity;
    u8 reserved5[3];
    f32 phase[3];
} SineEffectState150F0E48;

typedef struct {
    u8 reserved0[0x2B];
    u8 alpha;
    u8 reserved2C[0xC];
    f32 first;
    f32 second;
    EffectRayVector position;
    u8 reserved4C[0x5C];
    SineEffectState150F0E48 state;
} SineEffect150F0E48;

extern f32 D_800BE9A4, D_800A1870, D_800A1874;
f32 sinf(f32);
f32 func_15144B68(f32);

'''
BODY = "/* Follow the same owner instance while cycling the effect's sine outputs. */\ns32 func_150F0E48(SineEffect150F0E48 *effect, void *unused) {\n    SineEffectSource150F0E48 *source = effect->state.source;\n    SineEffectState150F0E48 *state = &effect->state;\n\n    if (source->identity != effect->state.identity) {\n        return 0;\n    }\n    effect->position.x = source->position.x;\n    effect->position.y = source->position.y;\n    effect->position.z = source->position.z;\n    state->phase[0] += D_800A1870 * D_800BE9A4;\n    state->phase[1] += D_800A1874 * D_800BE9A4;\n    state->phase[2] += 0.25f * D_800BE9A4;\n    state->phase[0] = func_15144B68(state->phase[0]);\n    state->phase[1] = func_15144B68(state->phase[1]);\n    state->phase[2] = func_15144B68(state->phase[2]);\n    effect->first = sinf(state->phase[0]) * 243.0f + 780.0f;\n    effect->second = sinf(state->phase[1]) * 243.0f + 780.0f;\n    effect->alpha = (u32)(sinf(state->phase[2]) * 50.0f + 200.0f);\n    return 1;\n}"

def recover(body=BODY, decls=DECLS):
    text = (B / SRC).read_text()
    stub = 's32 ' + FN + '() {\n    return 0;\n}'
    assert text.count(stub) == 1
    return text.replace(stub, decls + body)

def screen(body, label, decls=DECLS):
    source = recover(body, decls)
    assert not (O / (label + '.o')).exists()
    (O / (label + '-source.c')).write_bytes(source.encode())
    obj, diag = compile_owner(R, O, source, label, flags=FLAGS)
    raw, refs = payload(obj, FN)
    truth, original_refs = payload(O / 'original-target.o', FN)
    before, after = parse_object(O / 'before.o'), parse_object(obj)
    names = set(before[1]) | set(after[1])
    changed = [n for n in names if n != FN and (n not in before[1] or n not in after[1] or payload(O / 'before.o', n) != payload(obj, n))]
    row = dict(label=label, flags=list(FLAGS), words=len(raw)//4, retail_words=118, frame=-struct.unpack_from('>h', raw, 2)[0] if raw[:2] == b'\x27\xbd' else 0, raw_exact=(raw, refs) == (truth, original_refs), word_differences=sum(a != b for a, b in zip(struct.iter_unpack('>I', raw), struct.iter_unpack('>I', truth))), bindings=refs, retail_bindings=original_refs, changed_neighbors=sorted(changed), pools_fixed=normalized_pools(O / 'before.o') == normalized_pools(obj), diagnostics_bytes=len(diag), source_sha256=sha(O / (label + '-source.c')), raw_object_sha256=sha(obj), source_installed=False, matching_credit=0)
    (O / (label + '-report.json')).write_bytes((json.dumps(row, indent=2) + '\n').encode())
    (O / (label + '-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump', '-dr', '--disassemble=' + FN, str(obj)]))
    print(json.dumps({k: v for k, v in row.items() if k not in ('bindings', 'retail_bindings')}), flush=True)
    return row

def main():
    manifest = json.loads(Path(__file__).with_name('game_owner_sine_color_150f0e48_manifest.json').read_bytes())
    assert sha(R / SRC) in (manifest['before_source_sha256'], manifest['selected_source_sha256']) and not (O / 'before.o').exists()
    compile_owner(R, O, (B / SRC).read_text(), 'before', flags=FLAGS)
    asm = '.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n' + (O / 'original-target.s').read_text()
    asm = asm.replace('endlabel ' + FN, '.size ' + FN + ',.-' + FN)
    (O / 'original-target-qualified.s').write_bytes(asm.encode())
    q = subprocess.run(['mips-linux-gnu-as', '-EB', '-mtune=vr4300', '-march=vr4300', '-mabi=32', '-I', 'conker/include', '-o', str(O / 'original-target.o'), str(O / 'original-target-qualified.s')], cwd=R, capture_output=True, text=True)
    assert q.returncode == 0 and not q.stderr, q.stderr
    assert len(payload(O / 'original-target.o', FN)[0]) == 472
    screen(BODY, 'candidate04-early-state')

def prepare_run():
    """Fresh output only; frozen inputs are supplied by the independently audited bank."""
    manifest = json.loads(Path(__file__).with_name('game_owner_sine_color_150f0e48_manifest.json').read_bytes())
    assert not O.exists() and O.parent == (R / BUILD).resolve()
    assert sha(B / SRC) == manifest['before_source_sha256']
    assert sha(R / SRC) in (manifest['before_source_sha256'], manifest['selected_source_sha256'])
    assert sha(R / 'conker/Makefile') == manifest['Makefile_sha256']
    assert sha(R / 'conker/retail_word_patches.us.csv') == manifest['guard_ledger_sha256']
    assert sha(R / 'conker/conker.us.bin') == manifest['rom_sha256']
    toolroot = Path(__file__).resolve().parents[1]
    for name, digest in manifest['task_files'].items():
        assert sha(toolroot / name) == digest, ('Task drift', name)
    O.mkdir()
    original = (B / 'conker/asm/11C2B0.s').read_text()
    a = original.index('glabel ' + FN + '\n')
    b = original.index('endlabel ' + FN, a) + len('endlabel ' + FN)
    (O / 'original-target.s').write_bytes((original[a:b] + '\n').encode())
    assert sha(O / 'original-target.s') == manifest['original_assembly_sha256']
    (O / 'before-padded-owner.o').write_bytes((B / 'conker/build/src/game/generated_11C2B0.c.o').read_bytes())
    main()
    from tools.tests import game_owner_sine_color_150f0e48_objects as objects
    objects.main()

if __name__ == '__main__':
    prepare_run()
