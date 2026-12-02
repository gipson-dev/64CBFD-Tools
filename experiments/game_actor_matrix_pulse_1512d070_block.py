"""Prove two operand-order-only finite binary32 products and freeze their guards."""
import csv,hashlib,io,json,struct
from tools.experiments import game_actor_matrix_pulse_1512d070_compile as r
from tools.experiments import game_actor_matrix_pulse_1512d070_packet as target_packet
def product(w):
 assert w>>26==17 and w>>21&31==16 and w&63==2,hex(w)
 return (w>>6&31,tuple(sorted((w>>11&31,w>>16&31))))
def main():
 target_packet.prepare()
 data,refs=r.payload(r.O/'selected-owner.o',r.FN);raw=list(struct.unpack('>114I',data));syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};bound=list(r.bound_blob(data,refs,syms));truth=list(struct.unpack('>114I',(r.O/'original-func_1512D070.bin').read_bytes()))
 differences=[i for i,(a,b)in enumerate(zip(bound,truth))if a!=b];assert differences==[79,90]
 assert [bound[i]for i in differences]==[0x46001382,0x46001282] and [truth[i]for i in differences]==[0x46020382,0x46020282]
 for i in differences:
  assert product(bound[i])==product(truth[i]) and i*4 not in refs
  assert (bound[i]^(truth[i]))==((2<<11)|(2<<16))
 # For finite binary32 operands, exact multiplication is determined solely by
 # XOR of signs, sum of exponents and the integer significand product. All three
 # are symmetric. Rounding and nontrapping status depend on those same values.
 # This includes signed zero, subnormals and overflow/underflow outcomes. NaN
 # propagation, trap handlers and asynchronous observations are outside scope.
 controls=[]
 for name,bad in (('wrong-destination',truth[79]^(1<<6)),('wrong-multiplicand',truth[79]^(1<<11)),('wrong-operation',truth[79]^3)):
  try:same=product(bad)==product(bound[79])
  except AssertionError:same=False
  assert not same,name;controls.append(name)
 old=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));s=io.StringIO(newline='');writer=csv.DictWriter(s,fieldnames=fields,lineterminator='\n')
 for i in differences:
  row={n:''for n in fields};row.update(filename='generated_159940',function=r.FN,offset=hex(i*4),expected=f'0x{raw[i]:08X}',replacement=f'0x{truth[i]:08X}',expected_relocations='-',replacement_relocations='-',note='Normalize finite binary32 matrix-pulse multiply operand order',omit='false');writer.writerow(row)
 (r.O/'replay-guard-additions.csv').write_text(s.getvalue());(r.O/'replay-proposed-guards.csv').write_bytes(old+s.getvalue().encode())
 q=dict(function=r.FN,normalization_proved=True,raw_words=114,retail_words=114,frame=184,direct_words=112,guard_rows=2,insertions=0,omissions=0,changed_indices=differences,relocations_changed=0,all_other_words_and_bindings_equal_original=True,only_commutative_multiplication_operand_order_changes=True,all_GPRs_FPRs_and_nontrapping_status_preserved_for_finite_multiplicands=True,proof='Finite binary32 multiplication depends on symmetric sign XOR, exponent sum and integer-significand product; therefore rounded results and nontrapping status are identical in either operand order. Both changes preserve destination, format, opcode and all other machine state.',effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,scope='Finite game-state amplitude and finite trig-provider return values, ordinary ABI and disabled FP traps. No NaN payload, trap-handler, asynchronous-observer or complete hardware-FCSR claim.')
 (r.O/'replay-guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
