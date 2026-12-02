"""Prove the sole normalization is one independent five-word scheduling cycle."""
import csv,hashlib,io,json,struct
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_compile as r
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_packet as target_packet
from tools import pad_generated_object as pg
def state(words):
 g=[('G',i)for i in range(32)];g[0]=0;f=[('F',i)for i in range(32)];flags=('FCSR',)
 for w in words:
  op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
  if op==15:g[rt]=(w&65535)<<16
  elif op==17 and rs==4:f[rd]=g[rt]
  elif op==17 and rs==16 and fn==1:
   a,b=f[rd],f[rt];f[sa]=('sub.s',a,b);flags=('sub.s.flags',flags,a,b)
  else:raise AssertionError(hex(w))
 return g,f,flags
def main():
 target_packet.prepare()
 b,refs=r.payload(r.O/'selected-owner.o',r.FN);raw=list(struct.unpack('>117I',b));syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};bound=list(r.bound_blob(b,refs,syms));truth=list(struct.unpack('>117I',(r.O/'original-func_150B0A60.bin').read_bytes()))
 assert[i for i,(a,b)in enumerate(zip(bound,truth))if a!=b]==list(range(61,66))
 expected=[0x460E1081,0x3C01427C,0x44818000,0x3C014274,0x44819000]
 replacement=[*expected[1:],expected[0]]
 assert bound[61:66]==expected and truth[61:66]==replacement
 assert state(expected)==state(replacement)
 assert all(at not in refs for at in range(244,264,4))
 controls=[]
 for name,i,x in(('wrong-63-constant',0,1),('wrong-61-constant',2,1),('wrong-subtraction-operand',4,1<<16)):
  bad=list(replacement);bad[i]^=x;assert state(bad)!=state(expected),name;controls.append(name)
 old=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));s=io.StringIO(newline='')
 writer=csv.DictWriter(s,fieldnames=fields,lineterminator='\n')
 for i,(a,b)in enumerate(zip(expected,replacement),61):
  row={n:''for n in fields};row.update(filename='generated_DDB60',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations='-',replacement_relocations='-',note='Normalize independent edge-sampler subtraction and constant-load schedule',omit='false');writer.writerow(row)
 (r.O/'replay-guard-additions.csv').write_text(s.getvalue());(r.O/'replay-proposed-guards.csv').write_bytes(old+s.getvalue().encode())
 q=dict(function=r.FN,normalization_proved=True,proof='Exact symbolic GPR/FPR/FCSR transfer equality for the sole five-word scheduling rotation; every other bound word is unchanged',raw_words=117,retail_words=117,frame=32,direct_words=112,guard_rows=5,insertions=0,omissions=0,relocations_changed=0,arbitrary_initial_register_values=True,no_memory_call_or_control_flow_in_changed_block=True,all_GPRs_FPRs_and_accumulated_nontrapping_FP_flags_equal=True,source_installed=target_packet.installed(),matching_credit=0,effective_controls=controls,scope='Ordinary execution with floating-point traps disabled; this is a scheduling proof, not an FCSR trap-handler or asynchronous observer model')
 (r.O/'replay-guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
