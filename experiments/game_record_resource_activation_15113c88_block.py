"""Compositional proof of both dynamic loops and the resource decision.

Every public read is independently symbolic and every helper can mutate public
storage and volatile registers. No public nonaliasing assumption is used.
Private argument homes are clobbered by providers; saved registers/entry RA are
restored. Scope is ordinary valid storage and ABI, without MMIO, asynchronous
observers or private-stack/return-address introspection by providers.
"""
import csv,io,json,re,struct,subprocess
from tools.experiments import game_record_resource_activation_15113c88_compile as r
from tools.experiments import game_record_resource_activation_15113c88_packet as target_packet
from tools.experiments.game_tapered_triangle_renderer_151564f8_block import Renderer
from tools.experiments.game_timed_point_effect_15156b54_block import add,eq,s32
PLAYER,GATE,CREATE,REMOVE=0x150859AC,0x15022B08,0x1510D970,0x1516972C
BOUNDARIES={'outer':24,'inner':30,'body':46}
class Activation(Renderer):
 def __init__(self,words,choices,syms,phase):
  super().__init__(words,choices)
  for i in(4,5,6):self.r[i]=('G',i)
  self.initial=self.r[:];self.initial_f=self.f[:];self.phase=phase;self.visits=set()
  if phase!='prefix':
   for w in words[:11]:self.instruction(w)
   self.r[16]=('PLAYER',);self.r[17]=('RECORD',);self.r[18]=syms['D_80082FA0'];self.r[19]=('BLOCKED',);self.r[20]=('INDEX',);self.r[21]=('OFFSET',);self.r[22]=syms['D_800DBEF4'];self.r[23]=16;self.r[24]=('COUNT_PRELOAD',);self.r[30]=syms['D_800C3658'];self.r[4]=('SLL',16,('PLAYER',));self.pc=BOUNDARIES[phase]
 def instruction(self,w):
  if w>>26==0 and w&63==42:
   a,b=self.r[w>>21&31],self.r[w>>16&31];self.r[w>>11&31]=int(s32(a)<s32(b))if isinstance(a,int)and isinstance(b,int)else('SLT_S32',a,b)
  else:super().instruction(w)
 def call(self,t):
  count={PLAYER:2,GATE:2,CREATE:5,REMOVE:1}[t]
  args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4,False)for i in range(count));self.events.append(('CALL',t,args));self.calls+=1;self.epoch+=1
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=('CLOBBER',self.calls,j)
  self.f[:20]=[('CLOBBER_F',self.calls,j)for j in range(20)];self.hi=self.lo=('CLOBBER_HILO',self.calls);self.r[2]=('RETURN',self.calls)
  for j in range(max(4,count)):self.put(add(self.r[29],4*j),('HOME',self.calls,j),4,False)
 def outcome(self,kind):
  assert self.r[28]==self.initial[28]and self.f[20:]==self.initial_f[20:]
  if kind=='return':
   assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30,31));live=()
  else:
   indices={'outer':(18,20,21,22,23,24,29,30),'inner':(4,16,17,18,19,20,21,22,23,29,30),'body':(17,18,19,20,21,22,23,29,30)}[kind];live=tuple(self.r[j]for j in indices)
  return kind,tuple(self.path),tuple(self.events),live,tuple(sorted(self.stack.items(),key=repr))
 def run(self):
  stops={'prefix':{'outer'},'outer':{'inner','body'},'inner':{'inner','body'},'body':{'outer'}}[self.phase];steps=0
  while self.pc<len(self.words):
   for kind in stops:
    if self.pc==BOUNDARIES[kind]and steps:return self.outcome(kind)
   steps+=1;assert steps<220
   i=self.pc;self.visits.add(i);w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
   if op==3:
    self.r[31]=('LINK',i+2);self.instruction(self.words[i+1]);self.call(0x10000000|((w&0x3FFFFFF)<<2));self.pc=i+2
   elif op==0 and w&63==8:
    target=self.r[rs];self.instruction(self.words[i+1]);assert target==self.initial[31];return self.outcome('return')
   elif op in(4,5,6,7,20,21,22,23):
    if op in(4,5,20,21):
     a,b=self.r[rs],self.r[rt];pred=eq(a,b)
     if a==b:answer=True
     elif isinstance(a,int)and isinstance(b,int):answer=a==b
     else:answer=next(self.choices);self.path.append((pred,answer))
     taken=answer if op in(4,20)else not answer
    else:
     a=self.r[rs];pred=('GT_S32',a)
     if isinstance(a,int):answer=s32(a)>0
     else:answer=next(self.choices);self.path.append((pred,answer))
     taken=answer if op in(7,23)else not answer
    if taken or op<20:self.instruction(self.words[i+1])
    self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
   else:self.instruction(w);self.pc=i+1
  raise AssertionError('Missing symbolic boundary')
def compare_part(raw,truth,syms,phase):
 queue=[()];paths=set()
 while queue:
  choices=queue.pop();out=[];unfinished=[]
  for stream,words in(('raw',raw),('original',truth)):
   model=Activation(words,choices,syms,phase)
   try:out.append(model.run());unfinished.append(False)
   except StopIteration:out.append((tuple(model.path),tuple(model.events)));unfinished.append(True)
   if stream=='raw':assert 78 not in model.visits,('Dead-word proof',phase,choices)
  assert unfinished[0]==unfinished[1],('Depth',phase,choices)
  assert out[0]==out[1],('Mismatch',phase,choices,repr(out[0])[-1800:],repr(out[1])[-1800:])
  if unfinished[0]:queue.extend((choices+(False,),choices+(True,)))
  else:paths.add(repr(out[0][1]))
 return len(paths)
def compare(raw,truth,syms):return {phase:compare_part(raw,truth,syms,phase)for phase in('prefix','outer','inner','body')}
def inputs():
 source=(r.O/'original-owner.s').read_text();body=re.search(r'(glabel func_15113C88\s+.*?endlabel func_15113C88)',source,re.S)[1]
 p=r.O/'replay-original-target.s';p.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n'+body+'\n.size func_15113C88,.-func_15113C88\n');obj=p.with_suffix('.o')
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);assert len(rb)==464 and len(ob)==460
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};assert struct.pack('>115I',*r.bound_blob(ob,orr,syms))==(r.O/'original-func_15113C88.bin').read_bytes();return rb,rr,ob,orr,syms
def guards(rb,rr,ob,orr):
 raw,truth=struct.unpack('>116I',rb),struct.unpack('>115I',ob);assert raw[78]==0x00001025;rows=[];encode=lambda a:';'.join(k+':'+n for k,n in a)or'-'
 for i,a in enumerate(raw):
  j=i-(i>78);omit=i==78;b=a if omit else truth[j];ar=rr.get(i*4,[]);br=[]if omit else orr.get(j*4,[])
  if omit or a!=b or ar!=br:rows.append(dict(filename='generated_13D350',function=r.FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize proved resource-activation branch layout and operand order; omit one unreachable Boolean clear',insert_after='',insert_after_relocations='',omit='true'if omit else'false'))
 fields=next(csv.reader(io.StringIO((r.B/'conker/retail_word_patches.us.csv').read_text())));out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'replay-guard-additions.csv').write_text(out.getvalue());(r.O/'replay-proposed-guards.csv').write_bytes((r.B/'conker/retail_word_patches.us.csv').read_bytes()+out.getvalue().encode());return rows
def main():
 target_packet.prepare()
 rb,rr,ob,orr,syms=inputs();counts=[];globals=('D_800DBEF0','D_800DBEF4','D_80082FA0','D_800C3658','D_800C35EA')
 for bias in(0,0x10010,0x7FF0,0x18010):
  places=dict(syms,**{n:(syms[n]+bias)&0xFFFFFFFF for n in globals});counts.append(compare(tuple(r.bound_blob(rb,rr,places)),tuple(r.bound_blob(ob,orr,places)),places))
 raw,truth=tuple(r.bound_blob(rb,rr,syms)),tuple(r.bound_blob(ob,orr,syms));controls=[]
 for label,i,x in(('wrong-record-gate-byte',46,1),('wrong-player-mask-byte',36,1),('wrong-create-helper',87,1),('wrong-resource-slot',80,4),('wrong-record-stride',100,4),('wrong-eligibility-branch',74,1<<26)):
  bad=list(raw);bad[i]^=x
  try:compare(tuple(bad),truth,syms)
  except(AssertionError,KeyError,TypeError,StopIteration):controls.append(label)
  else:raise AssertionError(('Ineffective proof control',label,i,hex(raw[i])))
 rows=guards(rb,rr,ob,orr);q=dict(function=r.FN,normalization_proved=True,proof='Prefix, per-record setup, inner-player-loop iteration and post-player-loop resource decision compose both live-count loops',partition_paths=counts,alias_preserving_placements=4,raw_words=116,retail_words=115,frame=72,guard_rows=len(rows),direct_aligned_words=116-len(rows),insertions=0,omissions=1,omitted_raw_index=78,omitted_word_unreachable=True,ordered_public_reads_writes_calls_and_branch_predicates_equal=True,no_public_nonaliasing_assumption=True,arbitrary_helper_mutations_and_returns=True,exact_stack_argument_addresses_and_values=True,all_live_loop_registers_and_next_count_preload_equal=True,all_saved_GPRs_FPRs_SP_and_entry_RA_restored=True,scope=__doc__,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
