"""Native-preflight-gated coefficient command recovery and immutable witnesses."""
from pathlib import Path
import hashlib,json,os,shutil,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-view-coefficient-commands-1515d6d0-n219-private';B=PACKET/'baseline';FN='func_1515D6D0';SRC='conker/src/game/generated_18A8F0.c';FLAGS=('-O2','-g3','-Wo,-loopunroll,0')
BEFORE='before-retail-profile.o';DIAGNOSTICS='before-retail-profile-diagnostics.txt'
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
MANIFEST=json.loads((TOOLROOT/'experiments/game_view_coefficient_commands_1515d6d0_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);proof=json.loads(receipt.read_bytes())
assert sha(receipt)==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and proof['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert proof['all_inputs_valid'] and proof['manifest_sha256']==sha(TOOLROOT/'experiments/game_view_coefficient_commands_1515d6d0_manifest.json')
assert proof['function']==FN and proof['checked_inputs']==len(MANIFEST['inputs'])
O=Path(os.environ['CBFD_REPLAY_OUTPUT']).resolve();assert PACKET in O.parents and O.name.startswith('replay-') and not O.exists();O.mkdir()
for name,digest in MANIFEST['qualified_inputs'].items():
 source=PACKET/'qualified-inputs'/name;assert sha(source)==digest;dst=O/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dst)
from tools.experiments.game_active_record_lookup_match import compile_owner
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
BODY = "/* Append the view's matrix coefficients to the display list.\n * Reload each coefficient after the command-word store for guest alias order. */\ns32 func_1515D6D0(s32 commands_address, s32 view) {\n    Gfx *gfx = (Gfx *)commands_address;\n\n    gSPNumLights(gfx++, 0);\n    gSPSetGeometryMode(gfx++, G_LIGHTING);\n    func_1515EF74((u8 *)((u32)D_800BE628 + (u32)view * 0x180U +\n                         D_800BE9C0 * 0x40U + 0x100U));\n    /* Index 0x10 is the retail microcode's coefficient command index. */\n    gMoveWd(gfx++, 0x10, 0, ((u32)(D_800DCD10[0] >> 16) << 16) | ((D_800DCD10[1] >> 16) & 0xFFFF));\n    gMoveWd(gfx++, 0x10, 8, ((u32)(D_800DCD10[0] >> 16) << 16) | ((D_800DCD10[1] >> 16) & 0xFFFF));\n    gMoveWd(gfx++, 0x10, 4, (u32)(D_800DCD10[2] >> 16) << 16);\n    gMoveWd(gfx++, 0x10, 12, (u32)(D_800DCD10[2] >> 16) << 16);\n    gMoveWd(gfx++, 0x10, 16, ((u32)D_800DCD10[0] << 16) | (D_800DCD10[1] & 0xFFFF));\n    gMoveWd(gfx++, 0x10, 24, ((u32)D_800DCD10[0] << 16) | (D_800DCD10[1] & 0xFFFF));\n    gMoveWd(gfx++, 0x10, 20, (u32)D_800DCD10[2] << 16);\n    gMoveWd(gfx++, 0x10, 28, (u32)D_800DCD10[2] << 16);\n    gMoveWd(gfx++, 0x10, 32, 0);\n    gMoveWd(gfx++, 0x10, 36, (u32)D_800DCD10[3] << 16);\n    gMoveWd(gfx++, 0x10, 40, 0);\n    gMoveWd(gfx++, 0x10, 44, (u32)D_800DCD10[3] << 16);\n    return (s32)gfx;\n}"
DECLS = 'extern s32 D_800BE628;\nextern u8 D_800BE9C0;\nvoid func_1515EF74(u8 *);\n\n'
def recover(body=BODY):
    text = (B / SRC).read_text()
    stub = 's32 ' + FN + '() {\n    return 0;\n}'
    assert text.count(stub) == 1
    return text.replace(stub, DECLS + body)
