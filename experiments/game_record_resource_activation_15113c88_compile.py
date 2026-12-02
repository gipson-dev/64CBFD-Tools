"""Pinned target and repaired-caller context for record resource activation."""
from pathlib import Path
import hashlib,json,struct
from tools.experiments import game_record_resource_activation_15113c88_packet as target_packet
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline';TOOLROOT=target_packet.TOOLROOT
FN='func_15113C88';SOURCE='src/game/generated_13D350.c';WORDS=115
ENTRY=int(target_packet.MANIFEST['entry'],0);END=int(target_packet.MANIFEST['end'],0)
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

BODY='#include "structs.h"\nextern u8 D_800C3658, D_800C35EA;\ns32 func_150859AC(s16, s16);\ns32 func_15022B08(s32, s32);\nvoid *func_1510D970(s32, void *, s32, s32, s32);\nvoid func_1516972C(struct102 *);\n\n/* Maintain each record\'s resource using its player and session gates. */\nvoid func_15113C88(void) {\n    s32 index;\n    s32 player;\n    s32 blocked;\n    s32 enabled;\n    u32 offset;\n    u8 *record;\n\n    index = 0;\n    offset = 0;\n    if (D_800DBEF0 > 0) {\n        do {\n            record = D_800DBEF4 + offset;\n            blocked = 0;\n            for (player = 0; player < D_80082FA0; player++) {\n                if (func_150859AC((s16)player, 0) != 0 && record[0x8B + player] == 0) {\n                    blocked = 1;\n                    break;\n                }\n            }\n            if (!(record[0x70] & 8) && record[0x4C] != 0 &&\n                      (record[0x4F] & 0x10) != 0x10 && !blocked &&\n                      (D_800C3658 != 0 || D_800C35EA != 1 || func_15022B08(index, 0) != 0) &&\n                      (record[0x4F] & 1)) {\n                enabled = 1;\n            } else {\n                enabled = 0;\n            }\n            if (enabled) {\n                if (*(struct102 **)(record + 0x94) == NULL) {\n                    *(struct102 **)(record + 0x94) = func_1510D970(1, record, 0, 1, 0);\n                }\n            } else if (*(struct102 **)(record + 0x94) != NULL) {\n                func_1516972C(*(struct102 **)(record + 0x94));\n                *(struct102 **)(record + 0x94) = NULL;\n            }\n            index++;\n            offset += 0xA0;\n        } while (index < D_800DBEF0);\n    }\n}'
