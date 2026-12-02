"""Qualify constant bits, callback table, original helpers, caller and typed ABI."""
import csv,hashlib,json,struct
from tools.experiments import game_ten_effect_burst_1515b674_compile as r
from tools.experiments import game_ten_effect_burst_1515b674_packet as target_packet
from tools.experiments import game_ten_effect_burst_1515b674_semantics as proof
from tools.tests import game_ten_effect_burst_1515b674_guest as g
from tools.tests import game_ten_effect_burst_1515b674_connected as connected
from tools.experiments.game_ten_effect_burst_1515b674_compile import DECL,BODY
from tools.experiments.game_actor_classifier_candidates import sections
sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
 target_packet.prepare()
 elf=r.B/'conker/build/conker.us.elf';syms={n:row[1]for _,n,row,_ in r.symbol_rows(elf.read_bytes())if n};sec=sections(elf)
 def span(p,n):
  base,blob=next(v for v in sec.values()if v[0]<=p<p+n<=v[0]+len(v[1]));return blob[p-base:p-base+n]
 constants=[]
 for p,v in proof.CONSTANTS.items():
  name='D_'+format(p,'08X');assert syms[name]==p and span(p,4)==v.to_bytes(4,'big');constants.append(dict(symbol=name,address=hex(p),bits=hex(v)))
 table=span(g.TABLE,52);assert struct.unpack('>13I',table)==g.CALLBACKS
 helpers=[]
 for entry in(g.RNG,g.RF,g.SELECT,g.FACTORY,g.COPY,*sorted(set(g.CALLBACKS))):
  code=connected.helpers();words=[];p=entry
  while p in code:words.append(code[p]);p+=4
  # Adjacent helper ranges may touch; use their actual frozen layout or exact known ABI extent.
  known={g.RNG:18,g.RF:25,g.SELECT:19,g.FACTORY:54,g.COPY:11}
  if entry in known:n=known[entry]
  else:
   row=next(x for x in csv.DictReader((r.B/'conker/retail_layout.us.txt').read_text().splitlines())if int(x['address'],0)==entry);n=(int(row['end'],0)-entry)//4
  truth=struct.pack('>%dI'%n,*connected.original(entry,n));assert span(entry,len(truth))==truth,('Helper production differs',hex(entry))
  helpers.append(dict(address=hex(entry),words=n,SHA256=sha(truth),current_frozen_production_equals_original=True))
 name='func_1515BA54';b,refs=r.payload(r.O/'selected-owner.o',name);assert len(b)==44 and struct.pack('>11I',*r.bound_blob(b,refs,syms))==struct.pack('>11I',*connected.original(syms[name],11))
 census=json.loads((r.O/'caller-census.json').read_bytes());assert len(census['direct_calls'])==1 and census['direct_calls'][0]['function']==name and not census['prepared_aligned_pointer_literal_offsets']
 assert DECL+BODY.rstrip()in(r.O/'selected-source.c').read_text()
 assert 'void func_1515BA54(s16);'in(r.O/'caller-proposed-source.c').read_text()
 assert len(g.DI)==66 and len(g.PI)==18
 q=dict(function=r.FN,ABI='void (s16 slot)',five_exact_constant_values_and_bindings=constants,callback_pointer_table_bytes=52,callback_pointer_table_entries=13,unique_callbacks=12,callback_pointer_table_SHA256=sha(table),callback_values_SHA256=sha(span(0x800AB350,0x98)),current_helper_bodies=helpers,original_direct_wrapper_words=11,wrapper_entire_body_byte_exact_and_return_ignored=True,descriptor_bytes=88,payload_bytes=24,workspace_bytes=116,descriptor_initialized_bytes=66,descriptor_opaque_bytes=22,payload_initialized_bytes=18,payload_opaque_bytes=6,unused_opening_RNG_and_sticky_flags_preserved=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-burst-contract.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
