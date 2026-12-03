"""Independent scalar packet model and concrete raw/padded/original executions."""
from tools.experiments import game_composite_record_preset_150f0a24_match as p
from dataclasses import replace
from functools import lru_cache
from unittest.mock import patch
import itertools,json,struct,sys
from tools.tests import game_composite_preset_150b5a3c_guest as g
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
ENTRY=0x150f0a24;COEFF=(0x800a1854,0x800a1858,0x800a185c);SUBMIT=0x15152b38
@lru_cache(maxsize=1)
def coefficients():
 elf=(p.B/'conker/build/conker.us.elf').read_bytes();fp=json.loads((p.B/'fingerprints.json').read_text());assert p.sha(p.R/'conker/conker.us.bin')==fp['inputs']['conker/conker.us.bin'];rom=(p.R/'conker/conker.us.bin').read_bytes()
 from tools.patch_generated_slice_ld import load_game_data_layout
 start,base,end,_=load_game_data_layout(p.R/'conker');values=[]
 for a in COEFF:
  at=g.elf_slot_offset(elf,a,4);blob=elf[at:at+4];assert blob==rom[start+a-base:start+a-base+4];values.append(int.from_bytes(blob,'big'))
 return tuple(values)
def expected_packet(memory,c):
 result={i:memory[g.packet(c)+i] for i in range(116)}
 words={0:9,4:6,8:g.read(memory,c.point),12:g.read(memory,c.point+4),16:g.read(memory,c.point+8),20:g.read(memory,COEFF[0]),24:g.read(memory,COEFF[0]),28:g.read(memory,COEFF[1]),32:g.read(memory,COEFF[2]),36:g.bits(39.),40:g.bits(35.),52:3,56:4,92:0x200005,96:0x60600,108:g.bits(1.)}
 halves={44:0,46:255,48:-31,50:80,60:20,62:30,64:1,100:8,102:31,104:1}
 small={66:4,67:2,68:3,69:255,70:255,71:255,72:255,73:0,74:0,75:0,76:0,77:255,78:255,79:255,80:255,81:0,82:0,83:0,84:0,85:255,86:0,87:3,88:36,106:0,112:255,113:0,114:255,115:255}
 assert set(words)==set(g.FIELDS4) and set(halves)==set(g.FIELDS2)
 for at,v in words.items():g.put(result,at,v)
 for at,v in halves.items():g.put(result,at,v,2)
 result.update(small)
 assert len(set(g.HOLES)|set(small)|{i for at in words for i in range(at,at+4)}|{i for at in halves for i in range(at,at+2)})==116
 return bytes(result[i] for i in range(116))
def reference(initial,c):
 m=dict(initial)
 for i,v in enumerate(expected_packet(m,c)):m[g.packet(c)+i]=v
 args=(g.packet(c),255,1);calls=[(SUBMIT,args)];obs=[g.observation(m,c,SUBMIT,args,c.rm)];value=g.effect(m,c,SUBMIT,args)
 return m,calls,obs,c.rm|0x100,value
def cases():
 bits=(0,0x80000000,1,0x80000001,0x00800000,0x80800000,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345,0x7f812345)
 return [g.Case(seed=i%16,phase=phase,mutation=mutation,rm=rm,coords=(v,bits[(i+3)%len(bits)],bits[(i+7)%len(bits)])) for i,v in enumerate(bits) for phase,mutation,rm in itertools.product((0,8),range(8),range(4))]
def symbols():return dict(func_15152B38=SUBMIT,**dict(zip(('D_800A1854','D_800A1858','D_800A185C'),COEFF)))
def streams():return [g.bound_blob(*p.payload(p.O/f,p.FN),symbols()) for f in ('original-target.o','normalized-target.o','selected-generic.o','selected-generated.o','selected-owner.o')]
def state(m):return m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.calls,m.observations,m.trace,m.current_pc,m.delay_of,m.condition
def main():
 with patch.multiple(g,ENTRY=ENTRY,COEFF=COEFF,coefficient_words=coefficients,expected_packet=expected_packet,reference=reference):
  programs=streams();visits=set();count=0
  for c in cases():
   models=[g.check(words,c,entry=ENTRY) for words in programs];a=models[0]
   assert all((a.memory,a.r,a.f,a.calls,a.observations,a.fcsr,a.hi,a.lo)==(m.memory,m.r,m.f,m.calls,m.observations,m.fcsr,m.hi,m.lo) for m in models[1:]);visits.update(a.visits);count+=1
  prefixes=0
  for c in (g.Case(),g.Case(seed=15,phase=8,mutation=7,rm=3)):
   full=g.Machine(programs[0],c,entry=ENTRY).run()
   for cut in range(full.all_accesses):
    models=[]
    for words in programs[:-1]:
     m=g.Machine(words,c,entry=ENTRY);m.cut=cut
     try:m.run();raise AssertionError('Missing access boundary')
     except AccessBoundary:models.append(m)
    assert all(state(m)==state(models[0]) for m in models[1:]);prefixes+=1
  assert visits==set(range(ENTRY,ENTRY+456,4))
  q=dict(function=p.FN,cases_per_stream=count,streams=5,executions=count*5,all114_words_visited=True,retail_equal_streams=4,access_fault_quads=prefixes,raw_fault_order_equal_not_claimed=True,complete_packet_bytes=116,initialized_bytes=112,unspecified_bytes=4,raw_position_bitpatterns_include_NaNs_infinities_subnormals_and_signed_zero=True,rounding_modes=4,provider_input_and_coeff_and_packet_mutations=True,full_memory_and_registers_at_provider_and_return=True,source_installed=False,matching_credit=0)
  (p.O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
