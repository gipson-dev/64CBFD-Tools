from tools.experiments import game_actor_movement_reset_150235dc_packet as target_packet
"""Four-word closed tail register allocation; no frame or schedule changes."""
import csv,io,json,struct,hashlib
from tools.experiments import game_actor_movement_reset_150235dc_compile as m
O=m.O;R=m.R;B=m.B;FN=m.FN;OWNER='generated_49D30'
INDICES=(97,101,102,103)
def derive(words):
 w=words[:];assert len(w)==108 and w[0]==0x27BDFFE0
 for i,old in zip(INDICES,(0x80640287,0xA0640286,0xA0640285,0xA0640284)):
  assert w[i]==old,(i,hex(w[i]));w[i]=(w[i]&~0x1F0000)|(2<<16)
 assert w[104:]==[0x8FBF0014,0x27BD0020,0x03E00008,0]
 return w
def block(words):
 regs=[('G',i)for i in range(32)];regs[0]=0;events=[]
 for w in words[97:104]:
  op=w>>26;rs=w>>21&31;rt=w>>16&31;off=((w&65535)^32768)-32768;addr=(regs[rs],off)
  if op in (32,36):regs[rt]=('signed8'if op==32 else'unsigned8',('MEM',addr));events.append(('R',addr,1))
  elif op in (40,41):events.append(('W',addr,1 if op==40 else 2,('low8'if op==40 else'low16',regs[rt])))
  else:raise AssertionError(('unexpected tail opcode',hex(w)))
 return events
def main():
 target_packet.prepare()
 data,refs=m.payload(O/'qualified-owner.o',FN);raw=m.bound_blob(data,refs,m.symbol_table);truth=list(struct.unpack('>108I',(O/'original-function.bin').read_bytes()));assert derive(raw)==truth;assert block(raw)==block(truth)
 controls=[]
 for label,index,word in [('wrong-sign',97,0x90640287),('wrong-reload-byte',97,0x80640286),('wrong-output',101,0xA0640283)]:
  bad=raw[:];assert bad[index]!=word;bad[index]=word;assert block(bad)!=block(truth);controls.append(label)
 before=(B/'conker/retail_word_patches.us.csv').read_bytes();assert before.endswith(b'\n');rows=list(csv.DictReader(io.StringIO(before.decode())));assert not any(r['function']==FN for r in rows);fields=next(csv.reader(io.StringIO(before.decode())));guards=[]
 for i in INDICES:
  assert 4*i not in refs;row={k:''for k in fields};row.update(filename=OWNER,function=FN,offset=f'0x{4*i:03X}',expected=f'0x{raw[i]:08X}',replacement=f'0x{truth[i]:08X}',expected_relocations='-',replacement_relocations='-',note='Normalize closed actor-reset signed-byte temporary allocation',omit='false');guards.append(row)
 out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(guards);suffix=out.getvalue().encode();(O/'proposed-guards.csv').write_bytes(before+suffix);(O/'guard-rows.json').write_text(json.dumps(guards,indent=2)+'\n')
 report=dict(raw_words=108,retail_words=108,frame=32,direct_words=104,guards=4,guard_offsets=[4*i for i in INDICES],guard_prefix_preserved=True,old_guard_SHA256=hashlib.sha256(before).hexdigest(),guard_suffix_SHA256=hashlib.sha256(suffix).hexdigest(),relocations_unchanged=len(refs),insertions=0,omissions=0,symbolic_memory_effects_and_order_equal=True,symbolic_value_arbitrary_signed_byte=True,scratch_live_out_parity_not_claimed=True,caller_void_contract_required=True,effective_symbolic_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-normalization.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
