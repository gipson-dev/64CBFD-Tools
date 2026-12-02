"""Pinned three-stage generated-owner context for the randomized owner edge sampler."""
from pathlib import Path
import hashlib,json,struct
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_packet as target_packet
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
FN='func_150B0A60';SOURCE='src/game/generated_DDB60.c'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

BODY='f32 func_150ADA68(void);\nextern f32 D_8009F870;\n\n/* Sample an oriented edge position and its heading around an owner. */\nvoid func_150B0A60(u8 *owner, u8 *context, f32 *forward, f32 *side,\n                   f32 *position, s16 *heading) {\n    f32 edge;\n    f32 fraction;\n    f32 offset;\n\n    *heading = (s32)(*(f32 *)(owner + 0x40) * D_8009F870 - 128.0f);\n    edge = func_150ADA68() * 248.0f;\n    fraction = func_150ADA68() + -0.5f;\n    if (edge < 122.0f) {\n        offset = -31.5f;\n        position[0] = forward[0] * offset + (side[0] * fraction) * 122.0f;\n        position[1] = 0.0f;\n        position[2] = forward[1] * offset + (side[1] * fraction) * 122.0f;\n    } else {\n        edge -= 122.0f;\n        offset = 61.0f;\n        if (edge < 63.0f) {\n            offset = -offset;\n            *heading += 64;\n        } else {\n            *heading -= 64;\n        }\n        position[0] = (forward[0] * 63.0f) * fraction + side[0] * offset;\n        position[1] = 0.0f;\n        position[2] = (forward[1] * 63.0f) * fraction + side[1] * offset;\n    }\n    position[0] += *(f32 *)(owner + 0x14);\n    position[1] += *(f32 *)(context + 0x118);\n    position[2] += *(f32 *)(owner + 0x1C);\n}'
