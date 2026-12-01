from tools.experiments import game_owner_segment_query_151c87e0_packet as target_packet
from pathlib import Path
import hashlib,json,struct
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
FN='func_151C87E0';SOURCE='src/game/generated_1F4650.c'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.pad_generated_object import parse_object
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
symbol_table={name:row[1]for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if name}
