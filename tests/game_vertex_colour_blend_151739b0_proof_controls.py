"""Actual instruction/binding attacks and HI/LO/annulment dependency controls."""
import json,struct
from tools.experiments import game_vertex_colour_blend_151739b0_match as p
from tools.experiments.game_vertex_colour_blend_151739b0_relation import prove,commute,schedule,blocks
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);a=list(struct.unpack('>172I',raw));b=list(struct.unpack('>172I',truth));positive=prove(raw,refs,truth,tr);controls=[]
 mul=next(i for i,w in enumerate(a) if w>>26==0 and w&63==25);mflo=next(i for i,w in enumerate(a) if w>>26==0 and w&63==18);branch=next(i for i,w in enumerate(a) if w>>26==21);shift=next(i for i,w in enumerate(a) if w>>26==0 and w&63==3 and w>>6&31==8);store=next(i for i,w in enumerate(a) if w>>26==40 and w&65535==12)
 for label,i,value in [('saved_register',2,a[2]^(1<<16)),('multiply_operand',mul,a[mul]^(1<<21)),('multiply_signedness',mul,a[mul]^1),('MFLO_destination',mflo,a[mflo]^(1<<11)),('MFLO_reserved_field',mflo,a[mflo]^(1<<21)),('branch_likely_annulment',branch,a[branch]^(16<<26)),('channel_shift',shift,a[shift]^(1<<6)),('vertex_RGB_offset',store,a[store]^1),('unreachable_load_immediate',114,a[114]^4),('SP_restore',171,a[171]^8)]:
  bad=bytearray(raw);struct.pack_into('>I',bad,4*i,value)
  try:prove(bytes(bad),refs,truth,tr)
  except AssertionError:controls.append(dict(label=label,index=i,rejected=True))
  else:raise AssertionError(('Unsound proof control accepted',label))
 changed={k:list(v) for k,v in refs.items()};at=min(changed);kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')]
 try:prove(raw,changed,truth,tr)
 except AssertionError:controls.append(dict(label='dimension_binding',index=at//4,rejected=True))
 else:raise AssertionError('Wrong binding accepted')
 dependency=[]
 for label,x,y in [('product_read_after_write',a[mul],a[mflo]),('product_write_after_write',a[mul],a[mul]),('overlapping_byte_store_load',0xa088000c,0x9089000c),('unknown_distinct_base_alias',0xa088000c,0x90a9000d),('branch_barrier',a[branch],0x24080001)]:
  assert not commute(x,y)[0];dependency.append(label)
 assert commute(0xa088000c,0x9089000d)[0]
 # A synthetic branch has different delay destinations in each stream.
 # Their cross-register equality must exist only on the taken edge.
 ra=[0x54800008,0x24080001];rb=[0x54a00008,0x24090001];entry={(i,i) for i in range(34)}|{(4,5)}
 row=dict(ids=[0,1],term=0,kind='branch',next=[dict(dest=10,delay=True),dict(dest=2,delay=False)])
 out,edges,_,_,_=schedule(row,ra,rb,{}, {},entry)
 assert (8,9) in edges[10] and (8,9) not in edges[2] and edges[2]==entry
 cfg,reachable=blocks(a,b);assert cfg[29]['ids']==[29,30] and cfg[30]['ids']==[30] and cfg[33]['ids']==[33,34] and cfg[34]['ids']==[34]
 # This register-only change is correctly equivalent because index114 has
 # no incoming control path. Its exact padder preimage still must reject.
 dead=bytearray(raw);struct.pack_into('>I',dead,114*4,a[114]^(1<<21));prove(bytes(dead),refs,truth,tr)
 report=dict(function=p.FN,actual_word_and_binding_controls=controls,dependency_controls=dependency,annulled_false_edge_keeps_pre_delay_relation=True,taken_edge_gets_delay_register_copy_equality=True,ordinary_and_pending_delay_entries_at30_and34_separate=True,unreachable_operand_equivalent_index=114,literal_unreachable_preimage_gate_still_required=True,source_installed=False,matching_credit=0)
 (p.O/'proof-controls.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
