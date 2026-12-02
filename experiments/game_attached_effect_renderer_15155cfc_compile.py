"""Pinned stock three-stage owner context for the ten-effect burst."""
from pathlib import Path
import hashlib,json,struct
from tools.experiments import game_attached_effect_renderer_15155cfc_packet as target_packet
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
FN='func_15155CFC';SOURCE='src/game/generated_182C30.c'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

DECL='typedef struct {\n    u8 retained00[0x10];\n    u8 actorSlot, state, phase;\n    u8 retained13[5];\n    Mtx matrices[2];\n    f32 height;\n    u8 retained9C[4];\n} AttachedEffect15155CFC;\nextern struct127 D_800CC2D0[26];\nextern struct108 *D_800DBFF0;\nextern u8 D_800BE9C0;\nextern Gfx **D_800E03E0;\nu8 *func_15096934(u8 *);\nf32 func_15048A40(u8);\nvoid func_15043D90(Mtx *, f32, f32, f32, f32, f32, f32, f32, f32, f32);\n\n'
BODY='/* Draw the active attached effect above its actor with the live frame matrix. */\nGfx *func_15155CFC(Gfx *commands, AttachedEffect15155CFC *owner, s16 view) {\n    u32 state;\n    u32 actorSlot;\n    struct127 *actor;\n    f32 heading;\n    f32 heightOffset;\n    f32 wave;\n\n    state = owner->state;\n    actorSlot = owner->actorSlot;\n    if (state == 1 || state == 3) {\n        actor = &D_800CC2D0[actorSlot];\n        heightOffset = actor->unk31C->unk75 == 5 ? 85.0f : 0.0f;\n        heading = D_800DBFF0[view].unk380;\n        commands = (Gfx *)func_15096934((u8 *)commands);\n        wave = func_15048A40(owner->phase);\n        func_15043D90(&owner->matrices[D_800BE9C0],\n                     0.0f, heading, 0.0f, 2.25f, 2.25f, 2.25f,\n                     actor->x_position,\n                     wave * 15.0f + (actor->y_position + 160.0f + heightOffset + owner->height),\n                     actor->z_position);\n        gSPMatrix(commands++, &owner->matrices[D_800BE9C0],\n                  G_MTX_MODELVIEW | G_MTX_LOAD | G_MTX_NOPUSH);\n        gSPClearGeometryMode(commands++, G_ZBUFFER);\n        gSPDisplayList(commands++, *D_800E03E0);\n        gSPSetGeometryMode(commands++, G_ZBUFFER);\n    }\n    return commands;\n}\n'
