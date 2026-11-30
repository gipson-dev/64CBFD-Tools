from tools.experiments import game_triple_transform_constructor_151669a0_packet as target_packet
"""No normalization: verify direct raw words and retain the complete guard prefix."""
import json,shutil,struct
from tools.experiments import game_triple_transform_constructor_151669a0_compile as m
def main():
 target_packet.prepare()
 words=m.bound_blob(*m.payload(m.O/'qualified-owner.o',m.FN),m.symbol_table)
 assert tuple(words)==struct.unpack('>108I',(m.O/'original-function.bin').read_bytes())
 shutil.copyfile(m.B/'conker/retail_word_patches.us.csv',m.O/'replay-proposed-guards.csv')
 q=dict(raw_words=108,direct_words=108,frame=120,guard_words=0,new_guards=0,insertions=0,omissions=0,original_guard_prefix_unchanged=True,source_installed=target_packet.installed(),matching_credit=0)
 (m.O/'replay-normalization.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
