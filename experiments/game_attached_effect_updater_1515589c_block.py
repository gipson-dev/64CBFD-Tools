"""Exhaustive ordinary-storage proof of private homes and return scheduling.

Each public read is a fresh independent value; no public nonaliasing is
assumed. Helpers may change all public bytes and volatile registers. The
registered callback is void. Valid storage and nontrapping FP only; this is
not a portable C fault-prefix, asynchronous-memory or MMIO claim.
"""
import csv,io,json,struct,subprocess
from tools.experiments import game_attached_effect_updater_1515589c_compile as r
from tools.experiments import game_attached_effect_updater_1515589c_packet as target_packet
from tools.experiments.game_tapered_triangle_renderer_151564f8_block import Renderer
from tools.experiments.game_timed_point_effect_15156b54_block import add,eq
SOUND,COS,CREATE,REMOVE=0x10010F30,0x15048A40,0x1515D5F8,0x1515F10C
class Updater(Renderer):
 def __init__(self,words,choices):
  super().__init__(words,choices);self.r[4]=('OWNER',);self.initial=self.r[:];self.initial_f=self.f[:]
 def call(self,t):
  n={SOUND:5,COS:1,CREATE:10,REMOVE:1}[t]
  args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4,False)for i in range(n))
  self.events.append(('CALL',t,args));self.calls+=1;self.epoch+=1
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=('CLOBBER',self.calls,j)
  self.f[:20]=[('CLOBBER_F',self.calls,j)for j in range(20)];self.hi=self.lo=('CLOBBER_HILO',self.calls);self.r[2]=('RETURN',self.calls)
  if t==COS:self.f[0]=('RESULT_F',COS,self.calls)
  for j in range(4):self.put(add(self.r[29],4*j),('HOME',self.calls,j),4,False)
 def run(self):
  steps=0
  while self.pc<len(self.words):
   steps+=1;assert steps<600
   i=self.pc;w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
   if op==3:
    self.r[31]=('LINK',i+2);self.instruction(self.words[i+1]);self.call(0x10000000|((w&0x3FFFFFF)<<2));self.pc=i+2
   elif op==0 and w&63==8:
    target=self.r[rs];self.instruction(self.words[i+1]);assert target==self.initial[31]
    assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30))and self.f[20:]==self.initial_f[20:]
    return tuple(self.path),tuple(self.events),tuple(self.fp_events)
   elif op==4 and rs==rt:
    self.instruction(self.words[i+1]);self.pc=i+1+(((w&65535)^32768)-32768)
   elif op in(4,5,6,7,20,21,22,23):
    answer=next(self.choices)
    pred=eq(self.r[rs],self.r[rt])if op in(4,5,20,21)else('GT_S32',self.r[rs])
    self.path.append((pred,answer));taken=answer if op in(4,20,7,23)else not answer
    if taken or op<20:self.instruction(self.words[i+1])
    self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
   else:self.instruction(w);self.pc=i+1
  raise AssertionError('No return')

def compare(raw,truth):
 queue=[()];paths=set()
 while queue:
  choices=queue.pop();results=[];unfinished=[]
  for words in(raw,truth):
   model=Updater(words,choices)
   try:results.append(model.run());unfinished.append(False)
   except StopIteration:results.append((tuple(model.path),tuple(model.events),tuple(model.fp_events)));unfinished.append(True)
  assert unfinished[0]==unfinished[1],('Branch depth',choices)
  if unfinished[0]:
   # Compare the complete prefixes too; a later path cannot conceal a mismatch.
   assert results[0]==results[1],('Prefix mismatch',choices,repr(results[0])[-1700:],repr(results[1])[-1700:])
   queue.extend((choices+(False,),choices+(True,)))
  else:
   assert results[0]==results[1],('Path mismatch',choices,repr(results[0])[-1700:],repr(results[1])[-1700:])
   paths.add(repr(results[0][0]))
 return len(paths)

def inputs():
 obj=r.O/'replay-original-target.o';q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(r.O/'original-func_1515589C.s')],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
 raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms));assert struct.pack('>280I',*truth)==(r.O/'original-func_1515589C.bin').read_bytes();return raw,truth,rb,rr,ob,orr

def main():
 target_packet.prepare()
 raw,truth,rb,rr,ob,orr=inputs();assert len(raw)==278 and len(truth)==280
 paths=compare(raw,truth);controls=[]
 for name,i,xor in(('wrong-timer-field',91,2),('wrong-phase-byte',115,1),('wrong-height-field',153,4),('wrong-child-field',154,4),('wrong-private-pointer-reload',148,4),('wrong-state-byte',7,1)):
  bad=list(raw);bad[i]^=xor
  try:compare(tuple(bad),truth)
  except(AssertionError,KeyError,TypeError,StopIteration):controls.append(name)
  else:raise AssertionError(('Ineffective control',name,i))
 rw,ow=struct.unpack('>278I',rb),struct.unpack('>280I',ob);fields=next(csv.reader(io.StringIO((r.B/'conker/retail_word_patches.us.csv').read_text())));rows=[]
 enc=lambda refs:';'.join(k+':'+n for k,n in refs)or'-'
 for i,a in enumerate(rw):
  j=i if i<=170 else i+2
  if i==170:j=170
  if i==171:j=172
  b=ow[j];ins=ow[j+1]if i in(170,171)else None
  if a!=b or rr.get(i*4,[])!=orr.get(j*4,[])or ins is not None:
   rows.append(dict(filename='generated_182C30',function=r.FN,offset=hex(i*4),expected=hex(a),replacement=hex(b),expected_relocations=enc(rr.get(i*4,[])),replacement_relocations=enc(orr.get(j*4,[])),note='Normalize proved private actor spill and independent return scheduling',insert_after=hex(ins)if ins is not None else'',insert_after_relocations=enc(orr.get((j+1)*4,[]))if ins is not None else'',omit='false'))
 out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'replay-proposed-guards.csv').write_bytes((r.B/'conker/retail_word_patches.us.csv').read_bytes()+out.getvalue().encode())
 q=dict(function=r.FN,normalization_proved=True,paths=paths,raw_words=len(raw),retail_words=len(truth),frame=80,guard_rows=len(rows),direct_words=len(raw)-len(rows),insertions=2,omissions=0,ordered_public_reads_writes_calls_branch_predicates_and_return_equal=True,ordered_FP_operations_and_operands_equal=True,void_callback_return_unobserved=True,arbitrary_helper_public_mutations=True,no_public_nonaliasing_assumption=True,no_private_pointer_escapes=True,all_saved_GPRs_FPRs_SP_and_entry_RA_preserved=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,scope=__doc__)
 (r.O/'replay-guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
