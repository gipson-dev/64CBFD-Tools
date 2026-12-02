"""Qualify exact literal/helper bindings, preserved callers and typed views."""
import hashlib,json,struct
from tools.experiments import game_ground_ring_spawner_1515af90_compile as r
from tools.experiments import game_ground_ring_spawner_1515af90_packet as target_packet
from tools.experiments import game_ground_ring_spawner_1515af90_semantics as proof
from tools.experiments.game_ground_ring_spawner_1515af90_compile import DECL,BODY
from tools.experiments.game_actor_classifier_candidates import sections
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 target_packet.prepare()
 elf=r.B/'conker/build/conker.us.elf';syms={n:row[1]for _,n,row,_ in r.symbol_rows(elf.read_bytes())if n};sec=sections(elf)
 constants=[]
 for p,value in proof.CONSTANTS.items():
  n='D_'+format(p,'08X');assert syms[n]==p
  base,blob=next(v for v in sec.values()if v[0]<=p<p+4<=v[0]+len(v[1]))
  assert struct.unpack_from('>I',blob,p-base)[0]==value
  constants.append(dict(symbol=n,address=hex(p),bits=hex(value)))
 helpers=[]
 for fn in('func_1504697C','func_151491F4','func_151423D8','memcpy'):
  p=syms[fn];truth=(r.O/('original-'+fn+'.bin')).read_bytes();base,blob=next(v for v in sec.values()if v[0]<=p<p+len(truth)<=v[0]+len(v[1]))
  assert blob[p-base:p-base+len(truth)]==truth
  helpers.append(dict(function=fn,words=len(truth)//4,SHA256=hashlib.sha256(truth).hexdigest(),current_frozen_production_equals_original=True))
 name='func_1515BA1C';b,refs=r.payload(r.O/'typed-selected-owner.o',name);va=syms[name];rom=(r.R/'conker/conker.us.bin').read_bytes();off=0x2D4B0+va-0x15000000
 assert len(b)==44 and struct.pack('>11I',*r.bound_blob(b,refs,syms))==rom[off:off+44]
 census=json.loads((r.O/'caller-census.json').read_bytes());assert len(census['direct_calls'])==1 and census['direct_calls'][0]['function']==name and not census['prepared_aligned_pointer_literal_offsets']
 assert (DECL+BODY.rstrip())in(r.O/'typed-selected-source.c').read_text()
 helper=(r.B/'conker/src/game/generated_71820.c').read_text();a=helper.index('typedef struct HeightResult71820');b=helper.index('} HeightResult71820;',a)+len('} HeightResult71820;');assert helper[a:b]in DECL
 assert 'extern struct108 *D_800DBFF0;'in DECL and 'struct260 *func_151491F4(s16, s8, s8, u8, u8, s32, u8, s32);'in DECL
 q=dict(function=r.FN,ABI='void (s16 slot)',six_exact_constant_values_and_bindings=constants,current_helper_bodies=helpers,original_direct_wrapper_words=11,wrapper_entire_body_byte_exact_and_return_ignored=True,typed_player_stride=0x9A0,typed_player_position=0x2F8,typed_player_heading=0x380,query_bytes=48,result_bytes=36,payload_bytes=24,native_query_initialized_input_bytes=26,native_opaque_query_input_bytes_not_observed=22,copied_height_structure_declaration_equals_helper=True,original_unused_float_RNG_call_preserved=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-ground-contract.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
