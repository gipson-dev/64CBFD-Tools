"""Symbolic register-dataflow proof with ordered RAM effects and opaque helper."""
import hashlib,json,struct
from tools.experiments import game_view_coefficient_commands_1515d6d0_match as p
U=lambda x:x&0xffffffff
S=lambda x:((x&65535)^32768)-32768
SYMS=dict(D_800BE628=0x800be628,D_800BE9C0=0x800be9c0,D_800DCD10=0x800dcd10,func_1515EF74=0x1515ef74)
def expression(op,*a):
 if all(isinstance(x,int) for x in a):
  if op=='add':return U(a[0]+a[1])
  if op=='sub':return U(a[0]-a[1])
  if op=='or':return a[0]|a[1]
  if op=='and':return a[0]&a[1]
  if op=='sll':return U(a[0]<<a[1])
  if op=='sra':return U(((a[0]^0x80000000)-0x80000000)>>a[1])
 if op in ('add','sub','or') and a[1]==0:return a[0]
 if op in ('add','or') and a[0]==0:return a[1]
 return (op,*a)
def bound(raw,refs,symbols=None):
 syms=SYMS if symbols is None else symbols
 words=list(struct.unpack('>145I',raw))
 for at,rows in refs.items():
  assert len(rows)==1;kind,name=rows[0];value=syms[name];i=at//4
  if kind=='R_MIPS_HI16':words[i]=words[i]&0xffff0000|((value+0x8000)>>16&65535)
  elif kind=='R_MIPS_LO16':words[i]=words[i]&0xffff0000|value&65535
  elif kind=='R_MIPS_26':words[i]=words[i]&0xfc000000|(value>>2&0x3ffffff)
  else:raise AssertionError(kind)
 return words
class State:
 def __init__(self):
  self.r=[0]+[('input-register',i) for i in range(1,32)];self.events=[];self.epoch=0
 def step(self,w,index):
  op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;sa=w>>6&31;fn=w&63;imm=w&65535
  r=self.r;e=None
  if op==15:r[rt]=imm<<16
  elif op==9:r[rt]=expression('add',r[rs],S(imm))
  elif op==13:r[rt]=expression('or',r[rs],imm)
  elif op==12:r[rt]=expression('and',r[rs],imm)
  elif op in (35,36):
   n=4 if op==35 else 1;address=expression('add',r[rs],S(imm));e=('read',n,address)
   r[rt]=('load',n,address,self.epoch)
  elif op==43:
   e=('write',4,expression('add',r[rs],S(imm)),r[rt]);self.epoch+=1
  elif op==0:
   if fn==0:r[rd]=expression('sll',r[rt],sa)
   elif fn==3:r[rd]=expression('sra',r[rt],sa)
   elif fn==33:r[rd]=expression('add',r[rs],r[rt])
   elif fn==35:r[rd]=expression('sub',r[rs],r[rt])
   elif fn==37:r[rd]=expression('or',r[rs],r[rt])
   elif fn==8:e=('return',r[rs])
   else:raise AssertionError(('R instruction',index,hex(w)))
  elif op==3:
   # The actual delay slot saves the cursor first. Apply the opaque helper
   # after that next instruction, with all four home words freely writable.
   assert index==26 and (0x10000000|((w&0x3ffffff)<<2))==SYMS['func_1515EF74']
   r[31]=0x1515d6d0+4*(index+2);e=('call-pending',SYMS['func_1515EF74'],r[4],r[29])
  else:raise AssertionError(('instruction',index,hex(w)))
  r[0]=0
  if e:self.events.append((index,e))
  if index==27:
   self.epoch+=1
   for reg in (1,2,3,*range(4,16),24,25):r[reg]=('opaque-helper-clobber',reg)
  return e
def prove(words,retail):
 assert len(words)==len(retail)==145
 x,y=State(),State();differences=[]
 for i,(a,b) in enumerate(zip(words,retail)):
  if a!=b:
   assert a>>26==b>>26
   op=a>>26;mask=0x03fff800 if op==0 else 0x001f0000 if op==15 else 0x03ff0000
   assert (a&~mask)==(b&~mask),('Non-register change',i,hex(a),hex(b))
   differences.append(i)
  e,f=x.step(a,i),y.step(b,i)
  assert e==f,('Ordered memory/call/return expression changed',i,e,f)
  assert x.r[29]==y.r[29],('SP lifetime changed',i)
 assert x.events==y.events and x.epoch==y.epoch
 assert all(x.r[i]==y.r[i] for i in (0,2,16,17,18,19,20,21,22,23,28,29,30,31))
 return dict(words=145,differing_words=len(differences),first_difference_word=differences[0],only_register_fields_differ=True,ordered_RAM_accesses_equal=True,arbitrary_aliases_and_opaque_helper_memory_supported=True,return_cursor_SP_RA_and_callee_saved_expressions_equal=True,SP_lifetime_equal_at_every_word=True,RAM_fault_prefixes_equal_except_unobservable_temporary_registers=True,observable_events=len(x.events),helper_calls=1,offsets=[hex(4*i) for i in differences])
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN)
 assert refs==tr and len(refs)==7
 candidate,retail=bound(raw,refs),bound(truth,tr);report=prove(candidate,retail);assert report['differing_words']==45
 controls=[]
 for i in (6,12,41,52,66,84,95,108,133,138):
  changed=candidate.copy();changed[i]^=0x10000
  try:prove(changed,retail)
  except AssertionError:controls.append(i)
  else:raise AssertionError(('Ineffective dataflow control',i))
 report.update(function=p.FN,bindings_equal=True,raw_payload_sha256=hashlib.sha256(raw).hexdigest(),original_payload_sha256=hashlib.sha256(truth).hexdigest(),effective_register_or_data_mutations=controls,source_installed=False,matching_credit=0)
 (p.O/'register-dataflow-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
