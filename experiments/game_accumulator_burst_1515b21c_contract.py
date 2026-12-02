"""Qualify callback ABI, exact retail literal bits and helper source boundaries."""
import hashlib,json,struct
from tools.experiments import game_accumulator_burst_1515b21c_compile as r
from tools.experiments import game_accumulator_burst_1515b21c_packet as target_packet
from tools.experiments import game_accumulator_burst_1515b21c_semantics as p
from tools.tests import game_accumulator_burst_1515b21c_guest as g
from tools.experiments.game_accumulator_burst_1515b21c_compile import DECL,BODY
from tools.experiments.game_actor_classifier_candidates import sections
sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
 target_packet.prepare()
 elf=r.B/'conker/build/conker.us.elf';syms={n:row[1]for _,n,row,_ in r.symbol_rows(elf.read_bytes())if n};sec=sections(elf)
 def span(at,n):
  base,b=next(v for v in sec.values()if v[0]<=at<at+n<=v[0]+len(v[1]));return b[at-base:at-base+n]
 constants=[]
 for at,v in p.CONSTANTS.items():
  name='D_'+format(at,'08X');assert syms[name]==at and span(at,4)==v.to_bytes(4,'big');constants.append(dict(symbol=name,address=hex(at),bits=hex(v)))
 assert span(0x8008A518,4)==struct.pack('>I',g.ENTRY)
 helpers=[]
 for name,at,n in(('func_150ADA20',g.RNG,18),('func_150ADA68',g.RF,25),('func_151303BC',g.FACTORY,12),('func_15130374',0x15130374,18),('func_15130280',0x15130280,61),('memcpy',g.COPY,11),('func_15149264',0x15149264,45)):
  b=(r.O/('original-'+name+'.bin')).read_bytes();assert len(b)==4*n and span(at,len(b))==b;helpers.append(dict(function=name,words=n,SHA256=sha(b),current_frozen_production_equals_original=True))
 assert struct.unpack('>11I',(r.O/'original-memcpy.bin').read_bytes())==(0x00801025,0x10C00007,0x00A01825,0x906E0000,0x24C6FFFF,0x24420001,0x24630001,0x14C0FFFB,0xA04EFFFF,0x03E00008,0x00801025)
 assert DECL+BODY.rstrip()in(r.O/'selected-source.c').read_text();assert len(g.DI)==96 and len(g.PI)==40
 q=dict(function=r.FN,ABI='void (struct260 *owner)',eight_exact_constant_values_and_bindings=constants,current_helper_bodies=helpers,callback_table='D_8008A4E8',callback_index=12,callback_entry='0x8008A518',same_pointer_and_ignored_return=True,descriptor_bytes=112,descriptor_initialized_bytes=96,descriptor_opaque_bytes=16,payload_bytes=40,payload_initialized_bytes=40,workspace_bytes=152,factory_receives_only_descriptor112=True,original_memcpy_only_destination_stores_and_no_calls_or_source_pointer_retention=True,no_caller_source_changes_required=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-burst-contract.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
