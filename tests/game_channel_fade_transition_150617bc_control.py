"""Closed clamp CFG certificate: finite byte domains and symbolic live state."""
MASK=0xffffffff
u32=lambda n:n&MASK
s32=lambda n:((n&MASK)^0x80000000)-0x80000000
imm=lambda w:((w&65535)^32768)-32768

def expr(op,*args):
 if all(isinstance(v,int)for v in args):
  if op=='add':return u32(args[0]+args[1])
  if op=='slt':return int(s32(args[0])<s32(args[1]))
 if op=='add':
  if args[0]==0:return args[1]
  if args[1]==0:return args[0]
 return(op,*args)

def execute(words,level,flag,descending):
 r=[0]+[('incoming',i)for i in range(1,32)]
 r[3]=level;r[9 if descending else 11]=flag
 pc=25 if descending else 43;events=[];steps=0
 def simple(w):
  op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
  if w==0:return
  if op==0:
   if fn==37:
    assert rs==0 or rt==0; r[rd]=r[rt]if rs==0 else r[rs]
   elif fn==42:r[rd]=expr('slt',r[rs],r[rt])
   else:raise AssertionError(('Unqualified simple R',hex(w)))
  elif op==9:r[rt]=expr('add',r[rs],imm(w))
  elif op==10:r[rt]=expr('slt',r[rs],imm(w))
  elif op==15:r[rt]=(w&65535)<<16
  elif op==40:
   assert isinstance(r[rt],int);events.append(('W',expr('add',r[rs],imm(w)),1,r[rt]&255))
  elif op==35:
   events.append(('R',expr('add',r[rs],imm(w)),4));r[rt]=('shared-load',len(events),tuple(events))
  else:raise AssertionError(('Unqualified simple operation',hex(w)))
  r[0]=0
 while pc!=57:
  assert(25<=pc<=37 if descending else 43<=pc<=54)or pc in(55,56),pc
  steps+=1;assert steps<32
  w=words[pc];op,rs,rt=w>>26,w>>21&31,w>>16&31
  if op in(1,4,5,20,21):
   if op==1:
    assert rt==3 and isinstance(r[rs],int);taken=s32(r[rs])>=0;likely=True
   else:
    if op in(4,20):taken=r[rs]==r[rt]
    else:taken=r[rs]!=r[rt]
    assert isinstance(taken,bool);likely=op in(20,21)
   if taken or not likely:simple(words[pc+1])
   pc=pc+1+imm(w)if taken else pc+2
  else:simple(w);pc+=1
 return r,events,pc

def equivalent(raw,retail):
 assert len(raw)==len(retail)==108
 assert all(a==b for i,(a,b)in enumerate(zip(raw,retail))if not(25<=i<=34 or 43<=i<=52))
 count=0
 for descending in(False,True):
  for level in(range(1,256)if descending else range(255)):
   for flag in range(256):
    a=execute(raw,level,flag,descending);b=execute(retail,level,flag,descending)
    assert a==b,(descending,level,flag,a,b)
    expected=(0 if flag else max(level-50,0))if descending else(255 if flag else min(level+50,255))
    assert a[1][0]==('W',('add',('incoming',5),11),1,expected)
    assert a[1][1]==('R',0x80082fa0,4) and len(a[1])==2
    count+=1
 return count

def certify(raw,retail):
 expected={27,29,30,31,32,45,47,48,49,50,51}
 assert {i for i,(a,b)in enumerate(zip(raw,retail))if a!=b}==expected
 count=equivalent(raw,retail);controls=[]
 for name,index,value in(('wrong-decrease-branch',27,raw[27]^1),('wrong-increase-step',48,raw[48]^1),('wrong-store-byte',32,raw[32]^1),('wrong-saturation',25,raw[25]^1)):
  bad=raw[:];bad[index]=value
  try:equivalent(bad,retail)
  except(AssertionError,TypeError):controls.append(dict(name=name,rejected=True))
  else:raise AssertionError(('Ineffective control',name))
 return dict(closed_CFG_guard_words=11,source_and_retail_words=108,structural_cases=count,all_channel_bytes_and_all_gate_bytes=True,all_other_incoming_GPRs_symbolic=True,global_bound_load_unconstrained=True,ordered_store_and_reload_traces_equal=True,arbitrary_memory_aliases_supported_by_equal_trace_induction=True,all32GPRs_equal_at_loop_join=True,frontier_index=57,changed_regions=[[25,34],[43,52]],insertions=0,omissions=0,raw_literal_fault_PC_and_full_scratch_state_parity_claimed=False,effective_controls=controls)
