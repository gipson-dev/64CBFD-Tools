"""Compositional all-path proof for the first slot and six four-record groups.

Every ordered public read is independent. Equality of public traces is checked
without a public nonaliasing assumption. All live loop registers, entry A0,
saved registers, SP and RA agree at each boundary, composing six groups.
All 32-bit input pointer bits use wrapped subtraction and signed division.
The four symbol placements preserve the measured actor-table alias offsets.
Scope: ordinary valid actor storage, no asynchronous memory/MMIO observer.
"""
import csv,io,json,struct,subprocess
from tools.experiments import game_actor_slot_link_clearer_15060d54_compile as r
from tools.experiments import game_actor_slot_link_clearer_15060d54_packet as target_packet
from tools.experiments.game_tapered_triangle_renderer_151564f8_block import Renderer
from tools.experiments.game_timed_point_effect_15156b54_block import add,eq,s32
class Clearer(Renderer):
 def __init__(self,words,choices,base,header=None,group=0):
  super().__init__(words,choices);self.r[4]=('ARG0',);self.initial=self.r[:];self.initial_f=self.f[:];self.header=header;self.started=header is not None;self.group=group
  if header is not None:
   self.pc=header;self.r[2]=base+25*812;self.r[3]=base+(1+4*group)*812;self.r[5]=base;self.r[6]=812;self.r[9]=('HEAD_READ',group)
 def instruction(self,w):
  op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
  if op==0 and fn==26:
   a,b=self.r[rs],self.r[rt];assert b!=0
   if isinstance(a,int)and isinstance(b,int):
    a,b=s32(a),s32(b);assert not(a==-0x80000000 and b==-1);self.lo=((abs(a)//abs(b))*(-1 if (a<0)!=(b<0)else 1))&0xFFFFFFFF;self.hi=(a-s32(self.lo)*b)&0xFFFFFFFF
   else:self.lo=('DIV_S32',a,b);self.hi=('REM_S32',a,b)
  elif op==0 and fn==18:self.r[rd]=self.lo
  elif op==0 and fn==13:raise AssertionError('Reached BREAK')
  else:super().instruction(w)
 def outcome(self,ended):
  assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30,31))and self.f==self.initial_f
  live=tuple(self.r[j]for j in(2,3,4,5,6))
  # T1 contains the next group's already-observed first occupancy read.
  return ended,tuple(self.path),tuple(self.events),live,None if ended else self.r[9]
 def run(self,header):
  steps=0
  while self.pc<len(self.words):
   if self.pc==header and (self.header is None or steps):return self.outcome(False)
   steps+=1;assert steps<180
   i=self.pc;w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
   if op==0 and w&63==8:
    assert self.r[rs]==self.initial[31];self.instruction(self.words[i+1]);return self.outcome(True)
   if op in(4,5,20,21):
    a,b=self.r[rs],self.r[rt]
    if a==b:equal=True
    elif isinstance(a,int)and isinstance(b,int):equal=a==b
    else:equal=next(self.choices);self.path.append((eq(a,b),equal))
    taken=equal if op in(4,20)else not equal
    if taken or op<20:self.instruction(self.words[i+1])
    self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
   else:self.instruction(w);self.pc=i+1
  raise AssertionError('Missing boundary')
def loop_header(words):
 back=[i+1+(((w&65535)^32768)-32768)for i,w in enumerate(words)if w>>26 in(4,5,20,21)and w&32768]
 assert len(back)==1;return back[0]
def compare_part(raw,truth,base,group=None):
 rh,th=loop_header(raw),loop_header(truth);queue=[()];paths=set()
 while queue:
  choices=queue.pop();models=[];results=[];unfinished=[]
  for words,header in((raw,rh),(truth,th)):
   model=Clearer(words,choices,base,None if group is None else header,0 if group is None else group);models.append(model)
   try:results.append(model.run(header));unfinished.append(False)
   except StopIteration:results.append((tuple(model.path),tuple(model.events)));unfinished.append(True)
  assert unfinished[0]==unfinished[1],('Depth',group,choices)
  if unfinished[0]:
   assert results[0]==results[1],('Prefix',group,choices,repr(results[0])[-900:],repr(results[1])[-900:]);queue.extend((choices+(False,),choices+(True,)))
  else:
   assert results[0]==results[1],('Result',group,choices,repr(results[0])[-1100:],repr(results[1])[-1100:])
   for model in models:
    assert model.r[2]==base+25*812 and model.r[5]==base and model.r[6]==812 and model.r[4]==('ARG0',)
    assert model.r[3]==base+(1 if group is None else 5+4*group)*812
   assert results[0][0]==(group==5)
   paths.add(repr(results[0][1]))
 return len(paths)
def compare(raw,truth,base):
 n=compare_part(raw,truth,base);assert n==3,n
 groups=[compare_part(raw,truth,base,g)for g in range(6)];assert groups==[81]*6,groups
 return n+sum(groups)
def inputs():
 obj=r.O/'replay-original-target.o';q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(r.O/'original-func_15060D54.s')],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);assert len(rb)==114*4 and len(ob)==117*4
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};truth=tuple(r.bound_blob(ob,orr,syms));assert struct.pack('>117I',*truth)==(r.O/'original-func_15060D54.bin').read_bytes()
 return rb,rr,ob,orr,syms
def guard_rows(rb,rr,ob,orr):
 rw,ow=struct.unpack('>114I',rb),struct.unpack('>117I',ob)
 # Checked replacements plus exactly three single insertions; preserve the
 # greatest possible number of unmodified word/binding pairs in order.
 dp={(0,0):(0,[])}
 for i in range(len(rw)):
  for delta in range(4):
   j=i+delta
   if(i,j)not in dp:continue
   score,path=dp[i,j]
   for count in(1,2):
    if j+count>len(ow)or delta+count-1>3:continue
    same=count==1 and rw[i]==ow[j]and rr.get(i*4,[])==orr.get(j*4,[])
    item=(score+int(same),path+[(i,j,count)])
    if(i+1,j+count)not in dp or dp[i+1,j+count][0]<item[0]:dp[i+1,j+count]=item
 _,mapping=dp[len(rw),len(ow)];rows=[];enc=lambda refs:';'.join(k+':'+n for k,n in refs)or'-'
 for i,j,count in mapping:
  if count==2 or rw[i]!=ow[j]or rr.get(i*4,[])!=orr.get(j*4,[]):
   rows.append(dict(filename='game_83300',function=r.FN,offset=hex(i*4),expected=hex(rw[i]),replacement=hex(ow[j]),expected_relocations=enc(rr.get(i*4,[])),replacement_relocations=enc(orr.get(j*4,[])),note='Normalize proved actor-table aliases and closed loop register/scheduling differences',insert_after=hex(ow[j+1])if count==2 else'',insert_after_relocations=enc(orr.get((j+1)*4,[]))if count==2 else'',omit='false'))
 fields=next(csv.reader(io.StringIO((r.B/'conker/retail_word_patches.us.csv').read_text())));out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'replay-proposed-guards.csv').write_bytes((r.B/'conker/retail_word_patches.us.csv').read_bytes()+out.getvalue().encode());return rows
def main():
 target_packet.prepare()
 rb,rr,ob,orr,syms=inputs();checks=0
 for base in(0x800CC2D0,0x80007FF0,0x80008010,0x8000FFF0):
  places=dict(syms,D_800CC2D0=base,D_800CC335=base+101,D_800CC5FC=base+812,D_800D121C=base+25*812)
  raw,truth=tuple(r.bound_blob(rb,rr,places)),tuple(r.bound_blob(ob,orr,places));checks+=compare(raw,truth,base)
 raw,truth=tuple(r.bound_blob(rb,rr,syms)),tuple(r.bound_blob(ob,orr,syms));controls=[]
 for label,index,xor in(('wrong-link-byte',12,1),('wrong-divisor',7,4),('wrong-loop-occupancy',29,4),('wrong-loop-store',48,1),('wrong-loop-backedge',110,4),('wrong-cursor-step',109,4)):
  bad=list(raw);bad[index]^=xor
  try:compare(tuple(bad),truth,0x800CC2D0)
  except(AssertionError,KeyError,TypeError,StopIteration):controls.append(label)
  else:raise AssertionError(('Ineffective control',label,index))
 rows=guard_rows(rb,rr,ob,orr);q=dict(function=r.FN,normalization_proved=True,proof='first-slot plus six group induction',prefix_paths=3,group_paths=81,groups=6,alias_preserving_placements=4,composed_partition_path_checks=checks,raw_words=114,retail_words=117,frame=0,guard_rows=len(rows),direct_words=114-len(rows),insertions=3,omissions=0,ordered_public_reads_writes_and_branch_predicates_equal=True,no_public_nonaliasing_assumption=True,all_live_loop_registers_and_next_preload_equal=True,all_saved_GPRs_FPRs_SP_and_entry_RA_preserved=True,all_32bit_argument_differences_wrapped_and_signed_divided=True,constant_division_breaks_unreachable=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,scope=__doc__)
 (r.O/'replay-guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
