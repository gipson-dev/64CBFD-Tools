"""Single-entry boundary, defined inputs and original saved-S0/stack lifetime."""
import csv,json,struct
from tools.experiments import game_framebuffer_marker_15040d9c_compile as q
from tools.experiments.game_framebuffer_marker_15040d9c_registers import effects
S=lambda n:((n&65535)^32768)-32768
def defined(words):
 work=[(0,frozenset((0,4,16,29,31)),False,0,False,True)];seen=set();visited=set();returns=0
 def step(i,g,lo,sp,saved,restored):
  w=words[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;fn=w&63;gr,gw,fr,fw,cr,cw=effects(w);assert gr<=g,(i,'undefined GPR',gr-g);assert not(fr or fw or cr or cw);assert not(gw&set((*range(17,24),28,30,31))) and op!=3
  if op==0 and fn==18:assert lo,(i,'undefined LO')
  if op==0 and fn in (24,25):lo=True
  if 29 in gw:assert op==9 and rs==rt==29;sp+=S(w)
  if op==43:assert rs==29 and rt==16 and sp+S(w)==-4 and not saved;saved=True
  if 16 in gw:
   if op==35:assert rs==29 and rt==16 and sp+S(w)==-4 and saved;restored=True
   else:assert saved and op==9 and rs==0 and rt==16 and (w&65535)==8;restored=False
  assert op not in (40,42,46) # all non-stack writes are aligned pixel SH
  if op==41:assert rt in (0,12)
  visited.add(i);return g|gw,lo,sp,saved,restored
 while work:
  row=work.pop()
  if row in seen:continue
  seen.add(row);i,*state=row;assert 0<=i<140;state=step(i,*state);w=words[i];op=w>>26
  if op==0 and w&63==8:
   assert w>>21&31==31;final=step(i+1,*state);assert final[2]==0 and final[3] and final[4];returns+=1;continue
  if op in (4,5,20,21):
   delayed=step(i+1,*state);work.append((i+1+S(w),*delayed));work.append((i+2,*(state if op in (20,21) else delayed)))
  else:work.append((i+1,*state))
  assert len(seen)<10000
 assert len(visited)==140 and returns==1
 return dict(CFG_states=len(seen),all140_words_visited=True,return_contexts=returns,incoming_GPRs=['zero','column_A0','saved_S0','SP','RA'],incoming_FPR_arguments=0,S0_saved_before_overwrite_and_restored=True,SP_delta_zero_on_return=True,no_calls_or_other_saved_register_writes=True)
def main():
 data,refs=q.payload(q.O/'original-target.o',q.FN);assert q.payload(q.O/'actual-selected-owner.o',q.FN)==(data,refs);words=struct.unpack('>140I',data);proof=defined(words);rom=(q.R/'conker/conker.us.bin').read_bytes();end=q.ENTRY+560;external=[];scanned=0
 for row in csv.DictReader((q.B/'conker/retail_layout.us.txt').open()):
  if row['section']!='game':continue
  start=int(row['address'],16);stop=int(row['end'],16)
  for pc in range(start,stop,4):
   at=pc-0x15000000+0x2d4b0;w=struct.unpack_from('>I',rom,at)[0];op=w>>26;scanned+=1
   if q.ENTRY<=pc<end:continue
   target=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2) if op in (2,3) else pc+4+S(w)*4 if op in (1,4,5,6,7,20,21,22,23) or op==17 and w>>21&31==8 else None
   if target is not None and q.ENTRY<=target<end:external.append((hex(pc),hex(target)))
 assert not external;literal=[hex(i*4) for i,(w,) in enumerate(struct.iter_unpack('>I',rom[:len(rom)//4*4])) if q.ENTRY<=w<end and not w&3];assert not literal
 prior=struct.unpack_from('>3I',rom,q.ROM-12);assert prior[-2:]==(0x03e00008,0),prior
 assert not json.loads((q.O/'original-callers.json').read_bytes());controls=[]
 for label,index,value in [('unexpected-A1',0,0x00a03025),('undefined-LO',0,0x00001812),('wrong-stack-lifetime',139,0x27bd000c),('missing-S0-save',5,0)]:
  changed=list(words);changed[index]=value
  try:defined(tuple(changed))
  except AssertionError:controls.append(label)
  else:raise AssertionError(('Ineffective ABI control',label))
 return q.report('actual-ABI-screen',dict(function=q.FN,source_interface='void(u32 column)',original_machine_V0='final inner counter 8; preserved by literal C code, no explicit source return contract inferred',no_known_prepared_direct_callers_or_pointer_entries=True,no_external_Game_branch_to_entry_or_interior=True,Game_words_scanned=scanned,prior_function_returns_before_entry=True,unknown_runtime_computed_calls_not_invented=True,**proof,effective_controls=controls,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
