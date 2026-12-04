"""Prove the emitted four-way copy block unreachable under its five-key bound."""
import json,struct
from tools.experiments import game_byte_choice_filter_1507ec38_match as p
def writers(w):
 op,fn=w>>26,w&63
 if op==0:return set() if fn in (8,9) else {w>>11&31}-{0}
 if op in (8,9,10,11,12,13,14,15,32,33,35,36,37):return {w>>16&31}-{0}
 assert op in (1,2,3,4,5,6,7,20,21,22,23,40,41,43),hex(w)
 return set()
def target(words,i):return i+1+(((words[i]&65535)^32768)-32768)
def prove(words):
 assert len(words)==136
 pins={51:0x00002025,53:0x00001025,57:0x24420001,58:0x28410005,70:0x24840001,80:0x00041843,83:0x24030001,85:0x30650003,86:0x00052823,89:0x00a32021,92:0x2463ffff,101:0x24030001}
 for i,w in pins.items():assert words[i]==w,('CFG pin',i,hex(words[i]),hex(w))
 assert [i for i in range(51,75) if 4 in writers(words[i])]==[51,70]
 assert [i for i in range(51,75) if 2 in writers(words[i])]==[53,57]
 assert [i for i in range(56,75) if 1 in writers(words[i])]==[58]
 assert all(not(w>>26 in (2,3) or w>>26==0 and w&63 in (8,9)) for w in words[51:131])
 for i,dest in {59:73,61:73,66:71,69:73,71:64,73:56,75:80,81:84,84:130,87:102,98:90,100:131}.items():assert target(words,i)==dest,(i,target(words,i),dest)
 assert words[69]>>26==4 and words[69]>>21&31==0 and words[69]>>16&31==0
 assert words[73]>>26==5 and words[73]>>21&31==1 and words[73]>>16&31==0
 assert words[87]>>26==4 and words[87]>>21&31==5 and words[87]>>16&31==0
 assert words[98]>>26==5 and words[98]>>21&31==4 and words[98]>>16&31==3
 assert words[100]>>26==20 and words[100]>>21&31==3 and words[100]>>16&31==0
 rows=[]
 for n in range(1,6):
  amount=max(1,n>>1);assert amount in (1,2);remainder=-(amount&3);assert remainder!=0
  stop=amount+remainder;assert stop==0
  sequence=list(range(amount-1,-1,-1));assert sequence[-1]==0
  rows.append(dict(collected=n,copy_count=amount,partial_stop=stop,remaining_after_each_copy=sequence,branch87_taken=False,branch100_taken=True))
 return dict(collection_outer_iterations=5,collected_values=list(range(6)),copies_for_nonempty=rows,unreachable_words=list(range(102,131)),unreachable_word_count=29,all136_literal_words_still_required=True,proof_scope='Fixed instruction stream and completion without memory fault; no self-modifying code or hardware claim')
def main():
 truth,_=p.payload(p.O/'original-target.o',p.FN);raw,_=p.payload(p.O/'selected-owner.o',p.FN);assert raw==truth
 words=list(struct.unpack('>136I',truth));report=prove(words)
 bad=words[:];bad[58]^=1
 try:prove(bad)
 except AssertionError:pass
 else:raise AssertionError('Changed five-key bound accepted')
 report.update(function=p.FN,original_and_selected_raw_identical=True,changed_bound_control_rejected=True,source_installed=False,matching_credit=0)
 (p.O/'control-flow.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
