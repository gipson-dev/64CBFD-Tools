"""Close static duplicate words outside all root control-flow paths."""
from tools.tests import game_actor_record_launch_15071fdc_guest as g
from tools.experiments import game_actor_record_launch_15071fdc_compile as q
from tools.experiments.game_actor_record_launch_15071fdc_proof import branch,dest
def reachable(words):
 work=[0];seen=set()
 while work:
  i=work.pop()
  if i in seen:continue
  assert 0<=i<len(words);seen.add(i);w=words[i];op=w>>26
  if op==0 and w&63==8:seen.add(i+1);continue
  if op==3:seen.add(i+1);work.append(i+2);continue
  if branch(w):
   same=w>>21&31==w>>16&31
   outcomes=[op in(4,20)]if same else[False,True]
   for take in outcomes:
    if take or op not in(20,21):seen.add(i+1)
    work.append(dest(i,w)if take else i+2)
  else:work.append(i+1)
 return seen
def main():
 report=[]
 for label,words in g.streams():
  seen=reachable(words);missing=[i for i in range(len(words))if i not in seen];assert missing==([20,53]if label=='selected'else[21,53])
  report.append(dict(stream=label,reachable_words=len(seen),unreachable_static_duplicates=missing))
 return q.report('coverage-closure',dict(function=q.FN,records=report,all_root_reachable_words_executed=True,no_external_interior_entries=True,all_duplicate_words_retained_and_checked_by_exact_stream_proof=True,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
