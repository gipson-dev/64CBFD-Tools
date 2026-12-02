"""Pinned direct actor steering C and retail slot context."""
from pathlib import Path
import hashlib,json,struct
from tools.experiments import game_actor_pivot_steering_1512d390_packet as target_packet
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline';TOOLROOT=target_packet.TOOLROOT
FN='func_1512D390';SOURCE='src/game/generated_15A840.c';WORDS=115;SLOT_WORDS=116
ENTRY=int(target_packet.MANIFEST['entry'],0);END=int(target_packet.MANIFEST['end'],0);SLOT_END=int(target_packet.MANIFEST['slot_end'],0)
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

BODY="#include <ultra64.h>\n\ntypedef struct {\n    u8 pad0[0x14];\n    s32 direction;\n    u8 pad18[0xC];\n    u32 ticks;\n    f32 angle;\n} PivotSteering1512D390;\n\nextern f32 D_800BE9A4;\nextern f32 D_800A36E0;\nvoid func_1508EF80(f32 *, f32 *, f32, f32 *);\n\n/* Accelerate or damp the actor's steering angle, then rotate around its pivot. */\nvoid func_1512D390(u8 *actor) {\n    u16 buttons;\n    PivotSteering1512D390 *state;\n\n    buttons = **(u16 **)(actor + 0x36C);\n    state = (PivotSteering1512D390 *)(actor + 0x69C);\n    if ((buttons & 3) && !(*(u32 *)(actor + 0x84) & 0x200000)) {\n        if (*(u32 *)(actor + 0x698) == 0) {\n            *(s32 *)(actor + 0x6B0) = (buttons & 1) ? 1 : -1;\n            state->ticks++;\n            state->angle += (f32)*(s32 *)(actor + 0x6B0) * 0.5f * D_800BE9A4;\n            state->angle = state->angle < -10.0f ? -10.0f :\n                state->angle > 10.0f ? 10.0f : state->angle;\n            if (*(u32 *)(actor + 0x2C) & 0x400) {\n                state->ticks = 20;\n            } else {\n                func_1508EF80((f32 *)(actor + 0x2F8), (f32 *)(actor + 0x2A4),\n                    state->angle * D_800BE9A4 / 2.5f, (f32 *)(actor + 0x2F8));\n            }\n        }\n    } else if (state->angle != 0.0f) {\n        state->angle -= state->angle * D_800A36E0 * D_800BE9A4;\n        func_1508EF80((f32 *)(actor + 0x2F8), (f32 *)(actor + 0x2A4),\n            state->angle * D_800BE9A4 / 2.5f, (f32 *)(actor + 0x2F8));\n    }\n}\n"
