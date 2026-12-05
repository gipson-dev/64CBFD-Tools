"""Every raw word and relocation is direct retail; no normalization mapping."""
import json,struct
from tools.experiments import game_number_popup_update_151bf81c_match as p
SYMBOLS=p.SYMBOLS
def normalize(words):return list(words)
def streams():
    original=list(struct.unpack('>196I',(p.O/'original-target.bin').read_bytes()));blob,refs=p.payload(p.O/'selected-owner.o',p.FN);raw=p.bound_blob(blob,refs,SYMBOLS);assert original==raw
    return original,raw,list(raw)
def reachable_indices(words):
    pending=[0];seen=set()
    while pending:
        i=pending.pop()
        if i in seen:continue
        assert 0<=i<len(words);seen.add(i);w=words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
        if op in(2,3)or op==0 and w&63 in(8,9):
            seen.add(i+1)
            if op==3 or op==0 and w&63==9:pending.append(i+2)
            elif op==2:pending.append((((p.ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2))-p.ENTRY>>2)
        elif op in(1,4,5,6,7,20,21,22,23)or op==17 and rs==8:
            take=True if op in(4,20)and rs==rt else False if op in(5,21)and rs==rt else None
            likely=op in(20,21,22,23)or op==17 and bool(rt&2)
            if take is not False:pending.append(i+1+(((w&65535)^32768)-32768))
            if take is not True:pending.append(i+2)
            if not likely or take is not False:seen.add(i+1)
        else:pending.append(i+1)
    return seen
def main():
    original,raw,normal=streams();assert raw==normal==original
    report=dict(raw_words=196,retail_words=196,frame=40,raw_byte_exact=True,guards=0,word_and_binding_identity=True,normalization_mapping=False,unit_divisor_emits_original_single_precision_multiply=True,source_installed=False,matching_credit=0)
    (p.O/'projection-screen.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
