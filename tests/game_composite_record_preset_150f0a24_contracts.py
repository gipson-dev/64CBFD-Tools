"""Full control-edge/void ABI census, original caller and composite helper."""
from tools.experiments import game_composite_record_preset_150f0a24_match as p
from tools.tests import game_composite_record_preset_150f0a24_guest as g
from dataclasses import replace
from unittest.mock import patch
import csv,itertools,json,struct
from tools.tests import game_attachment_effect_150eee00_oracle as caller
from tools.tests import game_composite_effect_factory_oracle as composite
from tools.experiments.game_framebuffer_outline_15040fcc_registers import effects
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
ENTRY=g.ENTRY
def abi(rom):
 rows=list(csv.DictReader((p.B/'conker/retail_layout.us.txt').open()));seen=set();edges=[]
 for row in rows:
  if row['section']!='game':continue
  for va in range(int(row['address'],16),int(row['end'],16),4):
   if va in seen:continue
   seen.add(va);w=struct.unpack_from('>I',rom,va-0x15000000+0x2d4b0)[0];op=w>>26;target=None
   if op in(2,3):target=((va+4)&0xf0000000)|((w&0x3ffffff)<<2)
   elif op in(1,4,5,6,7,20,21,22,23) or op==17 and w>>21&31==8:target=va+4+4*(((w&65535)^32768)-32768)
   if target is not None and ENTRY<=target<ENTRY+456 and row['function']!=p.FN:edges.append(dict(function=row['function'],source=hex(va),target=hex(target),opcode=op))
 assert edges==[dict(function='func_150EEE00',source='0x150eef28',target=hex(ENTRY),opcode=3)],edges
 ws=list(struct.unpack('>114I',(p.O/'original-target.bin').read_bytes()));gr={0,4,29,31};fr=set()
 for i,w in enumerate(ws):
  reads,writes,freads,fwrites,_,_=effects(w);assert reads<=gr and freads<=fr,(i,reads-gr,freads-fr);gr|=writes;fr|=fwrites
  if w>>26==3:
   assert i==108 and (((ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2))==g.SUBMIT
   reads,writes,freads,fwrites,_,_=effects(ws[i+1]);assert reads<=gr and freads<=fr;gr|={1,2,3,*range(4,16),24,25,31};fr|=set(range(20))
 # The caller ignores the callback result throughout its delay and epilogue.
 cw=list(struct.unpack('>80I',(p.O/'original-caller-func_150EEE00.bin').read_bytes()));at=(0x150eef28-0x150eee00)//4
 assert cw[at]>>26==3
 for w in cw[at+1:]:assert 2 not in effects(w)[0]
 return dict(complete_Game_instruction_addresses_scanned=len(seen),external_edges=edges,external_interior_edges=0,only_A0_SP_RA_entry_inputs=True,incoming_argument_homes_unused=True,helper_three_register_arguments=True,caller_return_value_unused=True,signature='void(CompositePositionStorage150F0A24 *)')
class Capture(g.g.Machine):
 def hook(self,t):self.input=(dict(self.memory),self.calls[-1][1]);super().hook(t)
def helpers(rom):
 elf=(p.B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,g.SUBMIT,1080);blob=rom[g.SUBMIT-0x15000000+0x2d4b0:g.SUBMIT-0x15000000+0x2d4b0+1080];assert elf[at:at+1080]==blob;words=list(struct.unpack('>270I',blob));visited=set();count=emits=0
 with patch.multiple(g.g,ENTRY=ENTRY,COEFF=g.COEFF,coefficient_words=g.coefficients):
  for seed,phase in itertools.product(range(8),(0,8)):
   case=g.g.Case(seed=seed,phase=phase);capture=Capture(g.streams()[0],case,entry=ENTRY).run();memory,args=capture.input;assert args[1:]==(255,1)
   memory.update({g.g.MARK+i:memory.get(g.g.MARK+i,0xa5) for i in range(64)})
   hc=composite.Case(seed=seed,mode=255,extra=1,mutation=0,phase=phase-144)
   with patch.multiple(composite,INPUT=args[0],MARK=g.g.MARK):
    expected,calls,payloads,ni,nf=composite.reference(memory,hc);m=composite.Machine(words,memory,replace(hc,phase=phase));m.case=hc;m.home=m.r[29]=m.before[29]=g.g.home(case)-144;m.before_f=m.f[:];m.run()
    assert m.calls==calls and m.payloads==payloads and m.rng_i==ni and m.rng_f==nf and g.g.public(m.memory,case)==g.g.public(expected,case)
    assert g.g.data(m.memory,args[0],116)==g.g.data(memory,args[0],116) and m.r[29]==g.g.home(case)-144 and m.r[16:24]==m.before[16:24] and m.r[28:]==m.before[28:] and m.f[20:]==m.before_f[20:]
    visited.update(pc for pc in m.visits if g.SUBMIT<=pc<g.SUBMIT+1080);emits+=m.submits;count+=1
 traps={g.SUBMIT+4*i for i,w in enumerate(words) if w&0xfc00003f==13};assert len(traps)==14 and visited==set(range(g.SUBMIT,g.SUBMIT+1080,4))-traps
 return dict(original_helper_SHA256=__import__('hashlib').sha256(blob).hexdigest(),helper_matches_frozen_ELF=True,original_words=270,visited_nontrap_words=256,unreachable_divisor_traps=14,cases=count,child_emissions=emits,full_packet_and_child_payloads=True,original_helper_FCSR_claim=False,RNG_vector_allocation_providers_contracted=True)
def callers(rom):
 words=list(struct.unpack('>80I',(p.O/'original-caller-func_150EEE00.bin').read_bytes()));programs=g.streams();count=inner=0
 class Nested(g.g.Machine):
  def hook(self,t):
   assert t==g.SUBMIT
   for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
   for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
   self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0x87654321;self.fcsr=self.c.rm|0x100
 class Oracle(caller.Oracle):
  def hook(self,t):
   if t==ENTRY:
    nonlocal inner
    args=self.calls[-1][1];case=g.g.Case(seed=self.case.seed,point=args[0],phase=self.r[29]-g.g.STACK,rm=0)
    m=Nested(self.target,replace(case,phase=self.case.phase),entry=ENTRY,memory=self.memory,args=(args[0],0xa5000005,0xa5000006));m.c=m.case=case;m.memory=dict(self.memory);m.r[29]=m.before[29]=g.g.home(case);m.initial=dict(m.memory);m.run();self.memory=dict(m.memory);self.inner_observation=(m.calls,m.observations,m.r,m.f,m.fcsr,m.hi,m.lo)
    for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=m.r[reg]
    self.f[:20]=m.f[:20];self.hi,self.lo=m.hi,m.lo;inner+=1
   else:super().hook(t)
 with patch.multiple(g.g,ENTRY=ENTRY,COEFF=g.COEFF,coefficient_words=g.coefficients):
  for selector,phase,base,flags,mutation in itertools.product(range(4),(0,8),(0,caller.MATRICES),(0,0xffffffff),(0,1,8,16,32)):
   c=caller.Case(selector=selector,phase=phase,base=base,flags=flags,mutation=mutation,seed=selector%3);memory=caller.fixture(c,rom)
   for a,v in zip(g.COEFF,g.coefficients()):g.g.put(memory,a,v)
   models=[]
   for target in (programs[0],programs[4]):
    m=Oracle(words,memory,c);m.target=target;m.inner_observation=None;m.run();expected,calls,snapshots=caller.reference(memory,c);assert m.calls==calls and m.snapshots==snapshots and caller.public(m.memory)==caller.public(expected);models.append(m)
   a,b=models;assert (a.memory,a.calls,a.snapshots,a.r,a.f,a.hi,a.lo,a.inner_observation)==(b.memory,b.calls,b.snapshots,b.r,b.f,b.hi,b.lo,b.inner_observation);count+=1
 return dict(original_caller_words=80,cases=count,raw_and_original_parent_executions=count*2,nested_target_executions=inner,all_four_valid_C_selectors=True,null_owner_matrix_and_global_mask_paths=True,earlier_provider_position_mutations=True,retail_unchecked_out_of_range_selectors_not_new_C_domain=True)
def main():
 rom=(p.R/'conker/conker.us.bin').read_bytes();assert p.sha(p.R/'conker/conker.us.bin')==json.loads((p.B/'fingerprints.json').read_text())['inputs']['conker/conker.us.bin'];report=dict(function=p.FN,ABI=abi(rom),helpers=helpers(rom),callers=callers(rom),source_installed=False,matching_credit=0)
 (p.O/'contracts.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
