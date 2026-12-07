from tools.tests.game_linked_actor_position_150b17dc_match_interfaces import *
from tools.tests.game_mesh_centroid_rotation_151196d4_match_fp_support import fp_rw
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import SAVED
def main():
    p=O/'static-v6.json';assert not p.exists();rows={int(r['address'],0):r['function']for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())}
    words=struct.unpack('>424I',(O/'entry-packet-v4/func_1504A730.bin').read_bytes());cfg=CFG(words,0x1504a730)
    calls=[dict(index=i,site=hex(cfg.entry+4*i),target=hex(v['target'])if v['target']is not None else None,name=rows.get(v['target']))for i,v in sorted(cfg.calls.items())]
    source=(B/'conker/include/functions.h').read_text();protos={n:[line.strip()for line in source.splitlines()if n+'('in line or n+' ('in line]for n in{row['name']for row in calls if row['name']}}
    result=dict(passed=True,inventory_only=True,original_parent_words=len(words),parent_calls=calls,header_prototypes=protos,post_callback=('i',(0x1504ab2c-cfg.entry)//4+2),source_installed=False,matching_credit=0)
    p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
