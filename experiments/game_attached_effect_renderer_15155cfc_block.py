"""All-path proof of one private heading home and an independent instruction pair.

Every ordered public read has an independent value, so the proof does not
assume different public addresses are disjoint. Providers may change public
memory and volatile registers. No private pointer escapes. Ordinary valid
storage and nontrapping FP; no asynchronous, MMIO or fault-prefix claim.
"""
import csv,io,itertools,json,struct,subprocess
from tools.experiments import game_attached_effect_renderer_15155cfc_compile as r
from tools.experiments import game_attached_effect_renderer_15155cfc_packet as target_packet
from tools.experiments.game_tapered_triangle_renderer_151564f8_block import Renderer
from tools.experiments.game_timed_point_effect_15156b54_block import add,eq
SETUP,COS,MATRIX=0x15096934,0x15048A40,0x15043D90
class Attached(Renderer):
 def call(self,t):
  n={SETUP:1,COS:1,MATRIX:10}[t];args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4,False)for i in range(n))
  self.events.append(('CALL',t,args));self.calls+=1;self.epoch+=1
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=('CLOBBER',self.calls,j)
  self.f[:20]=[('CLOBBER_F',self.calls,j)for j in range(20)];self.hi=self.lo=('CLOBBER_HILO',self.calls);self.r[2]=('RETURN',self.calls)
  if t==COS:self.f[0]=('RESULT_F',COS,self.calls)
  for j in range(4):self.put(add(self.r[29],4*j),('HOME',self.calls,j),4,False)
 def run(self):
  while self.pc<len(self.words):
   i=self.pc;w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
   if op==3:
    self.r[31]=('LINK',i+2);self.instruction(self.words[i+1]);self.call(0x10000000|((w&0x3FFFFFF)<<2));self.pc=i+2
   elif op==0 and w&63==8:
    target=self.r[rs];self.instruction(self.words[i+1]);assert target==self.initial[31]
    assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30))and self.f[20:]==self.initial_f[20:]
    return tuple(self.path),tuple(self.events),tuple(self.fp_events),self.r[2]
   elif op==4 and rs==rt:
    self.instruction(self.words[i+1]);self.pc=i+1+(((w&65535)^32768)-32768)
   elif op in(4,5,20,21):
    equal=next(self.choices);self.path.append((eq(self.r[rs],self.r[rt]),equal));taken=equal if op in(4,20)else not equal
    if taken or op not in(20,21):self.instruction(self.words[i+1])
    self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
   else:self.instruction(w);self.pc=i+1
  raise AssertionError('No return')
 def __init__(self,words,choices):
  super().__init__(words,choices);self.initial_f=self.f[:]
def compare(raw,truth):
 assert len(raw)==len(truth)==127;paths=set()
 for choices in itertools.product((False,True),repeat=3):
  a=Attached(raw,choices).run();b=Attached(truth,choices).run()
  for label,x,y in zip(('branches','public/calls','FP operations','return'),a,b):
   assert x==y,(label,choices,repr(x)[:1300],repr(y)[:1300])
  paths.add(repr(a[0]))
 return len(paths)
def inputs():
 obj=r.O/'replay-original-target.o';q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(r.O/'original-func_15155CFC.s')],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
 raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms));assert struct.pack('>127I',*truth)==(r.O/'original-func_15155CFC.bin').read_bytes();return raw,truth,rb,rr,ob,orr
def main():
 target_packet.prepare()
 raw,truth,rb,rr,ob,orr=inputs();paths=compare(raw,truth);assert rr.keys()-orr.keys()=={76*4}and orr.keys()-rr.keys()=={75*4}
 controls=[]
 for name,i,xor in(('wrong-private-heading-reload',86,4),('wrong-phase-byte',55,1),('wrong-height-field',73,4),('wrong-frame-pointer',84,4),('wrong-geometry-bit',102,1),('wrong-view-sign-extension',5,1<<6)):
  bad=list(raw);bad[i]^=xor
  try:compare(tuple(bad),truth)
  except(AssertionError,KeyError,TypeError,StopIteration):controls.append(name)
  else:raise AssertionError(('Ineffective control',name,i))
 rw,ow=struct.unpack('>127I',rb),struct.unpack('>127I',ob);fields=next(csv.reader(io.StringIO((r.B/'conker/retail_word_patches.us.csv').read_text())));rows=[]
 enc=lambda a:';'.join(k+':'+n for k,n in a)or'-'
 for i,(a,b)in enumerate(zip(rw,ow)):
  if a!=b or rr.get(i*4,[])!=orr.get(i*4,[]):rows.append(dict(filename='generated_182C30',function=r.FN,offset=hex(i*4),expected=hex(a),replacement=hex(b),expected_relocations=enc(rr.get(i*4,[])),replacement_relocations=enc(orr.get(i*4,[])),note='Normalize proved private heading spill and independent frame-load/zero-register schedule',insert_after='',insert_after_relocations='',omit='false'))
 assert len(rows)==4;out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'replay-proposed-guards.csv').write_bytes((r.B/'conker/retail_word_patches.us.csv').read_bytes()+out.getvalue().encode())
 q=dict(function=r.FN,normalization_proved=True,paths=paths,raw_words=127,retail_words=127,frame=104,guard_rows=4,direct_words=123,insertions=0,omissions=0,private_heading_raw_SP=88,private_heading_retail_SP=92,ordered_public_reads_writes_calls_branch_predicates_and_return_equal=True,ordered_FP_operations_and_operands_equal=True,arbitrary_helper_public_mutations=True,no_public_nonaliasing_assumption=True,no_private_pointer_escapes=True,all_saved_GPRs_FPRs_SP_and_entry_RA_preserved=True,relocation_sites=len(rr),effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,scope=__doc__)
 (r.O/'replay-guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
