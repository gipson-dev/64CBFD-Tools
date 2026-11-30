from tools.experiments import game_triple_transform_emitter_15166b50_packet as target_packet
"""Closed 15-word scheduling permutation; no operation or memory-order changes."""
import csv,hashlib,io,itertools,json,struct
from tools.experiments import game_triple_transform_emitter_15166b50_compile as m
O=m.O;B=m.B;FN=m.FN;OWNER='generated_193E50';START=22
# For each retail position22..36, take this position from the raw block.
ORDER=(3,14,1,0,2,*range(4,14))
RAW=(0x8F180000,0x24190004,0x24080005,0x3C01457A,0xAFA00074,0xAFB90078,0xA7A0007C,0xA7A00086,0xA7A00088,0xA7A0008A,0xA3A8008F,0xA7A00090,0xA7A00092,0xAFB80070,0x44810000)
def derive(words):
 w=list(words);assert len(w)==134 and w[0]==0x27BDFF00
 assert w[START]>>16==RAW[0]>>16
 assert tuple(w[START+1:START+15])==RAW[1:]
 old=w[START:START+15];w[START:START+15]=[old[i]for i in ORDER];return w
def bindings(refs):
 result={}
 inverse={old:new for new,old in enumerate(ORDER)}
 for at,rows in refs.items():result[4*(START+inverse[at//4-START])if START*4<=at<(START+15)*4 else at]=rows
 return result
def effects(w):
 op,rs,rt=w>>26,w>>21&31,w>>16&31
 if op==15:return set(),{('G',rt)},False
 if op==9:return{('G',rs)},{('G',rt)},False
 if op==17:assert rs==4;return{('G',rt)},{('F',w>>11&31)},False
 if op==35:return{('G',rs)},{('G',rt)},True
 assert op in(40,41,43);return{('G',rs),('G',rt)},set(),True
def symbolic(block):
 regs=[('G',i)for i in range(32)];regs[0]=0;floats=[('F',i)for i in range(32)];trace=[]
 def add(a,b):return(a+b)&0xFFFFFFFF if isinstance(a,int)else('add',a,b)
 for w in block:
  op,rs,rt=w>>26,w>>21&31,w>>16&31;imm=((w&65535)^32768)-32768
  if op==15:regs[rt]=(w&65535)<<16
  elif op==9:regs[rt]=add(regs[rs],imm)
  elif op==17:assert rs==4;floats[w>>11&31]=regs[rt]
  elif op==35:
   address=add(regs[rs],imm);trace.append(('R',address,4));regs[rt]=('read',len(trace)-1,address)
  else:
   assert op in(40,41,43);trace.append(('W',add(regs[rs],imm),{40:1,41:2,43:4}[op],regs[rt]))
 return regs,floats,trace
def main():
 target_packet.prepare()
 from tools.experiments.game_triple_transform_emitter_15166b50_owner import assemble
 rawdata,refs=m.payload(O/'qualified-owner.o',FN);raw=list(struct.unpack('>134I',rawdata));assert tuple(raw[START:START+15])==RAW
 assert refs[4*START]==[('R_MIPS_LO16','D_8008CA4C')]
 assert all(at==4*START or not START*4<=at<(START+15)*4 for at in refs)
 target=O/'replay-independent-original-target.o';assemble((O/'original-function.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),target)
 truthdata,truthrefs=m.payload(target,FN);truth=list(struct.unpack('>134I',truthdata));assert derive(raw)==truth and bindings(refs)==truthrefs
 bound=m.bound_blob(rawdata,refs,m.symbol_table);assert derive(bound)==list(struct.unpack('>134I',(O/'original-function.bin').read_bytes()))
 before=raw[START:START+15];after=truth[START:START+15];assert symbolic(before)==symbolic(after)
 inversions=[];where={old:new for new,old in enumerate(ORDER)}
 for a,b in itertools.combinations(range(15),2):
  if where[a]<where[b]:continue
  ar,aw,am=effects(before[a]);br,bw,bm=effects(before[b]);assert not(aw&(br|bw)or bw&ar)and not(am and bm),(a,b);inversions.append([a,b])
 old=(B/'conker/retail_word_patches.us.csv').read_bytes();assert old.endswith(b'\n');rows=list(csv.DictReader(io.StringIO(old.decode())));fields=next(csv.reader(io.StringIO(old.decode())));assert not any(r['function']==FN for r in rows)
 spec=lambda rr:';'.join(k+':'+v for k,v in rr)if rr else'-';guards=[]
 for i in range(START,START+15):
  row={k:''for k in fields};row.update(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{raw[i]:08X}',replacement=f'0x{truth[i]:08X}',expected_relocations=spec(refs.get(4*i,[])),replacement_relocations=spec(truthrefs.get(4*i,[])),note='Normalize closed particle-emitter initialization schedule; retain memory access order',omit='false');guards.append(row)
 out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(guards);suffix=out.getvalue().encode();(O/'replay-proposed-guards.csv').write_bytes(old+suffix);(O/'replay-guard-rows.json').write_text(json.dumps(guards,indent=2)+'\n')
 controls=[]
 for label,index,word in [('dependent-MTC1-source',14,0x44980000),('dependent-immediate-destination',1,0x24180004)]:
  bad=before[:];bad[index]=word;assert symbolic(bad)!=symbolic(after)
  full=raw[:];full[START:START+15]=bad
  try:derive(full);raise RuntimeError('ineffective '+label)
  except AssertionError:controls.append(label)
 report=dict(raw_words=134,retail_words=134,frame=256,direct_words=119,guards=15,guard_offsets=[4*i for i in range(START,START+15)],closed_permutation=list(ORDER),dependency_free_inversions=inversions,arbitrary_symbolic_register_and_FPR_end_states_equal=True,memory_access_order_addresses_and_values_preserved=True,all_aliases_supported_by_identical_memory_trace=True,moved_LO16_binding=['D_8008CA4C',4*START,4*(START+3)],guard_prefix_preserved=True,old_guard_SHA256=hashlib.sha256(old).hexdigest(),guard_suffix_SHA256=hashlib.sha256(suffix).hexdigest(),insertions=0,omissions=0,exceptional_midblock_private_state_not_identical=True,valid_mapped_global_and_stack_contract=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-normalization.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
