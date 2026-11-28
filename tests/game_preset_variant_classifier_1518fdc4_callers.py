"""The complete original 45-word direct wrapper and its actual three-word ABI."""
from pathlib import Path
from tools.experiments import game_preset_variant_classifier_1518fdc4_packet as target_packet
from dataclasses import dataclass
import itertools,json,re,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.tests import game_preset_variant_classifier_1518fdc4_guest as child
from tools.tests import test_game_preset_payload_dispatch_match as old
from tools.tests.test_game_point_transform_match import put
WRAPPER=0x1518f51c;CALL=WRAPPER+40;AFTER=CALL+8;FACTORY=0x1518f5d0;TABLE=0x8008d630
@dataclass(frozen=True)
class Case:
 type:int=0;variant:int=0;phase:int=0;null:int=0
class Code(dict):
 def __init__(self,code,m,control):super().__init__(code);self.m=m;self.control=control
 def __getitem__(self,pc):
  if pc==AFTER:
   if self.control=='return':self.m.r[2]=0
   elif self.control=='output':self.m.memory[self.m.root_sp+0x33]=18
  return super().__getitem__(pc)
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.events,m.current_pc,m.delay_of
def main():
 target_packet.prepare()
 rom=(R/'conker/conker.us.bin').read_bytes();master=(B/'conker/asm/1BA1D0.s').read_text();body=master.split('glabel func_1518F51C\n',1)[1].split('endlabel func_1518F51C',1)[0];rows=re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',body);assert len(rows)==45
 original=struct.pack('>45I',*[int(w,16)for _,_,w in rows]);assert original==rom[0x1bc9cc:0x1bca80];(O/'original-wrapper.bin').write_bytes(original);wrapper=list(struct.unpack('>45I',original))
 token=struct.pack('>I',0x0c000000|((child.ENTRY>>2)&0x3ffffff));positions=[i for i in range(0,len(rom)-3,4)if rom[i:i+4]==token];assert positions==[0x1bc9f4],positions
 assert all(child.MAPPING[k]==old.KINDS.get(k)for k in range(256))
 elf=(B/'conker/build/conker.us.elf').read_bytes();table=struct.unpack_from('>19I',elf,child.objects.elf_slot_offset(elf,TABLE,76));data={}
 for base,words in zip((child.HIGH,child.LOW,child.objects.OLDHIGH,child.objects.OLDHIGH+488),child.objects.tables()):
  for i,w in enumerate(words):put(data,base+4*i,w)
 for i,w in enumerate(table):put(data,TABLE+4*i,w)
 routes=child.streams();cases=[Case(t,v,p)for t,v,p in itertools.product(range(256),(0,1,127,128,254,255),(0,8))]+[Case(0,v,p)for v,p in itertools.product(range(256),(0,8))]+[Case(0,0,p,1)for p in(0,8)];seen=set();provider=0
 def run(words,c,control=None):
  initial,args=old.fixture(data,c.type,c.variant,c.phase)
  if c.null:args=(0,*args[1:])
  returned=0x80040000 if c.phase else 0
  m=old.Oracle(wrapper,initial,args,c.phase,actual=True,helper=words,returned=returned)
  m.code=Code(m.code,m,control);before=m.r[:];m.run();want,factory_args=old.expected(args,initial,actual=True,returned=returned)
  assert m.r[2]==want and [a for t,a in m.calls if t==FACTORY]==factory_args,(c,m.r[2],want)
  calls=[a for t,a in m.calls if t==child.ENTRY];assert len(calls)==(0 if c.null else 1)
  if calls:assert calls[0]==(args[0],child.STACK+c.phase-5,c.variant)
  assert m.r[16:24]==before[16:24]and m.r[28:]==before[28:]
  return m
 for c in cases:
  models=[run(words,c)for _,words in routes];assert all(state(m)==state(models[0])for m in models[1:]),c;seen.update(models[0].visits);provider+=sum(t==FACTORY for t,_ in models[0].calls)
 controls=[]
 for mode in('return','output'):
  try:run(routes[0][1],Case(0,0,8),mode)
  except AssertionError:controls.append(mode)
  else:raise AssertionError(('ineffective wrapper control',mode))
 assert sum(WRAPPER+4*i in seen for i in range(45))==45 and sum(child.ENTRY+4*i in seen for i in range(158))==158
 q=dict(direct_JAL_ROMs=[hex(p)for p in positions],original_wrapper_words=45,original_wrapper_words_executed=45,complete_original_wrapper_execution=True,child_words_executed=158,wrapper_cases=len(cases),connected_executions=len(cases)*4,opaque_factory_paths=provider,ABI='s32(u8 *record, u8 *presetIndex, u8 variant)',output_byte_and_boolean_consumed=True,default_promoted_caller_byte_normalized=True,typed_forward_declaration_retains_wrapper_raw_body=True,effective_output_and_return_controls=controls,factory_is_opaque_boundary=True,complete_earlier_parents_qualified=False,source_installed=target_packet.installed(),matching_credit=0)
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
