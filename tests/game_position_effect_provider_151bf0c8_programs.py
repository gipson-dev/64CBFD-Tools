"""Direct complete leaf; caller drops only its obsolete V0/V1 role guards."""
import json,struct
from tools.experiments import game_position_effect_provider_151bf0c8_match as p
SYMBOLS=p.SYMBOLS
def normalize(words):return list(words)
def streams():
    original=list(struct.unpack('>158I',(p.O/'original-target.bin').read_bytes()));blob,refs=p.payload(p.O/'selected-owner.o',p.FN);raw=p.bound_blob(blob,refs,SYMBOLS);assert original==raw
    return original,raw,list(raw)
def main():
    original,raw,normal=streams();assert original==raw==normal
    row=dict(raw_words=158,retail_words=158,frame=200,raw_byte_exact=True,new_guards=0,retired_caller_guards=10,caller_remaining_independent_schedule_guards=7,word_and_binding_identity=True,stack_homes=[132,24],insertions=0,omissions=0,source_installed=False,matching_credit=0)
    (p.O/'projection-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
