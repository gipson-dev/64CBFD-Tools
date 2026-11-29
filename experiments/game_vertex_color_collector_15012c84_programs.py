"""Raw semantic C emits the complete original leaf, including the unrolled loops."""
from pathlib import Path
from tools.experiments import game_vertex_color_collector_15012c84_packet as target_packet
import hashlib,json,struct
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
O=target_packet.OUT;FN='func_15012C84';OWNER='generated_3FC60';ENTRY=0x15012c84
SYMBOLS=dict(D_800BE510=0x800be510,D_800BE528=0x800be528)
def streams():
    target_packet.prepare()
    q=json.loads((O/'selected.json').read_bytes());assert hashlib.sha256((O/'selected.c').read_bytes()).hexdigest()==q['source_SHA256']and hashlib.sha256((O/'selected-owner.o').read_bytes()).hexdigest()==q['raw_SHA256']
    original=list(struct.unpack('>149I',(O/'original-function.bin').read_bytes()));raw=bound_blob(*payload(O/'selected-owner.o',FN),SYMBOLS)
    assert original==raw and len(raw)==149
    return original,raw
