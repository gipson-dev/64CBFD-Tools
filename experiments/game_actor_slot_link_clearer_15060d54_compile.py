"""Pinned five-stage normal-owner context for the actor slot link clearer."""
from pathlib import Path
import hashlib,json,struct
from tools.experiments import game_actor_slot_link_clearer_15060d54_packet as target_packet
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
FN='func_15060D54';SOURCE='src/game_83300.c'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

DECL=''
BODY="extern struct127 D_800CC5FC[24];\nextern u8 D_800CC335;\n\n/* Clear occupied actors' one-based links, using the retail wrapped address difference. */\nvoid func_15060D54(struct127 *removed) {\n    s32 index;\n\n    if (D_800CC2D0[0].interaction_state != 0 &&\n        ((s32)((u32)removed - (u32)D_800CC2D0) / 0x32C) + 1 == D_800CC335) {\n        D_800CC335 = 0;\n    }\n    for (index = 0; index < 24; index++) {\n        if (D_800CC5FC[index].interaction_state != 0 &&\n            ((s32)((u32)removed - (u32)D_800CC2D0) / 0x32C) + 1 == D_800CC5FC[index].unk65) {\n            D_800CC5FC[index].unk65 = 0;\n        }\n    }\n}\n"
