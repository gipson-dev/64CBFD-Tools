"""Closed opcode symbolic observations across all optional-surface branch paths.

FP operators are ordered bit-expression events, not host arithmetic. Calls have
arbitrary public effects and volatile results. Unexposed private bytes survive
calls; the two providers write only their qualified private output extents.
This is an ABI-scoped relation, not literal scratch-register/EPC fault parity.
"""
from pathlib import Path
from tools.experiments import game_effect_surface_dispatcher_150f695c_packet as target_packet
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;from tools.experiments import game_effect_surface_dispatcher_150f695c_objects as objects
U=lambda n:n&0xffffffff
SP=0x1000000
def add(a,b):
 if isinstance(a,int)and isinstance(b,int):return U(a+b)
 if b==0:return a
 if isinstance(a,tuple)and a[0]=='add32'and isinstance(b,int):return('add32',a[1],U(a[2]+b))
 return('add32',a,b)
def mask(a,n):return a&n if isinstance(a,int)else('and32',a,n)
class Model:
 def __init__(self,ws,choices,symbols,home=SP):
  self.ws=ws;self.choices=iter(choices);self.syms=symbols;self.home=home;self.r=[('initial_gpr',i)for i in range(32)];self.r[0]=0;self.r[29]=home;self.r[31]=0x14000000
  self.f=[('initial_fpr',i)for i in range(32)];self.private={};self.events=[];self.visits=[];self.epoch=0;self.condition=None;self.calls=[];self.compares=0
 def read(self,a,n,signed=False,record=True):
  private=isinstance(a,int)and self.home-1024<=a<self.home+24
  if private:
   bs=[self.private.get(a+i,('initial_private_byte',a+i))for i in range(n)]
   if all(isinstance(x,int)for x in bs):v=int.from_bytes(bytes(bs),'big')
   elif all(isinstance(x,tuple)and x[0]=='byte'for x in bs)and all(x[1]==bs[0][1]for x in bs)and [x[2]for x in bs]==list(range(n-1,-1,-1)):v=bs[0][1]
   else:v=('bytes_be',tuple(bs))
  else:v=('public_read',self.epoch,a,n)
  if signed:v=U(((v^(1<<(n*8-1)))-(1<<(n*8-1))))if isinstance(v,int)else('sign_extend',n*8,v)
  if record:self.events.append(('R',a,n,v))
  return v
 def write(self,a,v,n,record=True):
  v=mask(v,(1<<(n*8))-1)
  if isinstance(a,int)and self.home-1024<=a<self.home+24:
   for j in range(n):self.private[a+j]=(v>>(8*(n-1-j)))&255 if isinstance(v,int)else('byte',v,n-1-j)
  else:raise AssertionError(('Unexpected nonprivate instruction store',a))
  if record:self.events.append(('W',a,n,v))
 def ordinary(self,i):
  self.visits.append(i);w=self.ws[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;fn=w&63;imm=((w&65535)^32768)-32768
  if w==0:return
  if op==9:self.r[rt]=add(self.r[rs],imm)
  elif op==15:self.r[rt]=(w&65535)<<16
  elif op==12:self.r[rt]=mask(self.r[rs],w&65535)
  elif op==0 and fn==37:
   a,b=self.r[rs],self.r[rt];self.r[rd]=a if b==0 else b if a==0 else U(a|b)if isinstance(a,int)and isinstance(b,int)else('or32',a,b)
  elif op in(35,36,33):self.r[rt]=self.read(add(self.r[rs],imm),4 if op==35 else 1 if op==36 else 2,signed=op==33)
  elif op in(43,40):self.write(add(self.r[rs],imm),self.r[rt],4 if op==43 else 1)
  elif op==49:self.f[rt]=self.read(add(self.r[rs],imm),4)
  elif op==57:self.write(add(self.r[rs],imm),self.f[rt],4)
  elif op==17 and rs==4:self.f[rd]=self.r[rt]
  elif op==17 and rs==16:
   ft,fs,fd=rt,rd,w>>6&31
   if fn in(0,2):
    a,b=self.f[fs],self.f[ft];v=('FP_ADD_S'if fn==0 else'FP_MUL_S',a,b);self.events.append(v);self.f[fd]=v
   elif fn==60:
    self.events.append(('FP_C_LT_S',self.f[fs],self.f[ft]));self.condition=next(self.choices);self.compares+=1
   else:raise AssertionError(('Unqualified FP opcode',i,hex(w)))
  else:raise AssertionError(('Unqualified ordinary opcode',i,hex(w)))
  self.r[0]=0
 def call(self,target):
  interpolate=self.syms['func_15137F30'];random=self.syms['func_150ADA68'];query=self.syms['func_1504715C'];emit=self.syms['func_151D9014'];counts={interpolate:13,random:0,query:2,emit:16};assert target in counts
  n=counts[target];args=tuple(self.r[4+i]if i<4 else self.read(self.r[29]+i*4,4,record=False)for i in range(n));self.events.append(('CALL',target,args));self.calls.append((target,args));self.epoch+=1
  # Fresh public values allow any legal global/emitter mutations at each call.
  # The known original providers never receive the unexposed flag's address.
  if target==interpolate:
   for k,p in enumerate(args[6:9]):
    for j in range(3):self.write(p+j*4,('interpolated_vector',k,j),4,False)
   for k,width in((9,4),(10,2),(11,1),(12,4)):self.write(args[k],('interpolation_scalar',k),width,False)
  elif target==query:
   p=args[0]
   for at,width in[(0,4),*[(4+j*2,2)for j in range(9)],(24,4),(28,1),(29,1),(32,4)]:self.write(p+at,('height_result',at),width,False)
  elif target==emit:
   p,v,surface=args[0],args[1],args[11]
   self.events.append(('EMISSION_VECTORS',tuple(self.read(p+j*4,4,record=False)for j in range(3)),tuple(self.read(v+j*4,4,record=False)for j in range(3))))
   # Snapshot only the default path's defined fields when surface is disabled.
   active=args[7];assert active in(0,1)
   fields=[(0,4),(24,4),(28,1),(29,1),(32,4)]if not active else[(0,4),*[(4+j*2,2)for j in range(9)],(24,4),(28,1),(29,1),(32,4)]
   self.events.append(('EMISSION_SURFACE',tuple((at,self.read(surface+at,n,record=False))for at,n in fields)))
  for i in range(4):self.write(self.r[29]+i*4,('callee_home',self.epoch,i),4,False)
  for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=('volatile_gpr',self.epoch,reg)
  self.f[:20]=[('volatile_fpr',self.epoch,i)for i in range(20)]
 def run(self):
  i=0;steps=0
  while True:
   steps+=1;assert steps<200;i0=i;w=self.ws[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;off=((w&65535)^32768)-32768
   if op==3:
    self.visits.append(i);self.r[31]=objects.ENTRY+(i+2)*4;self.ordinary(i+1);self.call(((objects.ENTRY+(i+1)*4)&0xf0000000)|((w&0x3ffffff)<<2));i+=2
   elif op==0 and w&63==8:
    target=self.r[rs];self.visits.append(i);self.ordinary(i+1);assert target==0x14000000;break
   elif op in(4,5):
    a,b=self.r[rs],self.r[rt];assert isinstance(a,int)and isinstance(b,int),(i,a,b)
    take=(a==b)if op==4 else(a!=b);self.visits.append(i);self.ordinary(i+1);i=i+1+off if take else i+2
   elif op==17 and rs==8:
    assert self.condition in(0,1);take=self.condition==bool(rt&1);self.visits.append(i)
    if take or not(rt&2):self.ordinary(i+1)
    i=i+1+off if take else i+2
   else:self.ordinary(i);i+=1
   assert 0<=i<len(self.ws),(i0,i)
  assert self.r[29]==self.home and self.r[31]==0x14000000
  return self
def relation(retail,raw,choices,symbols,home=SP):
 a,b=[Model(ws,choices,symbols,home).run()for ws in(retail,raw)]
 assert a.events==b.events,('Ordered symbolic observation mismatch',choices,next((i,x,y)for i,(x,y)in enumerate(zip(a.events,b.events))if x!=y))
 assert a.private==b.private and a.r==b.r and a.f==b.f,'Complete terminal abstract states differ'
 return a,b
def main():
 target_packet.prepare()
 objects.original();retail=objects.bound(O/'original-function.o');raw=objects.bound(O/'selected-owner.o');reports=[]
 for home in(SP,SP+8):
  for p,q in((0,0),(1,0),(1,1)):
   a,b=relation(retail,raw,(p,q),objects.SYMS,home);reports.append(dict(home=home,surface=p,alternate=q,events=len(a.events),retail_steps=len(a.visits),raw_steps=len(b.visits),calls=len(a.calls)))
 controls={}
 for label,index,word in(('wrong-default-metadata-offset',next(i for i,w in enumerate(raw)if w==0xafa00074),0xafa00070),('wrong-alternate-result',next(i for i,w in enumerate(raw)if w==0x24020001),0x24020000),('wrong-live-surface-mask',40,raw[40]^1)):
  bad=raw[:];bad[index]=word;rejected=False
  for p,q in((0,0),(1,0),(1,1)):
   try:relation(retail,bad,(p,q),objects.SYMS)
   except(AssertionError,StopIteration):rejected=True;break
  assert rejected,label;controls[label]=index
 row=dict(all_optional_branch_paths=3,stack_phases=2,structural_cases=len(reports),closed_decoded_opcode_whitelist=True,ordered_FP_operations_and_operands_identical=True,ordered_memory_and_call_arguments_identical=True,complete_terminal_abstract_states_equal=True,public_values_and_call_results_symbolic=True,private_provider_output_extents_scoped=True,unexposed_private_bytes_preserved_by_ABI=True,default_surface_indeterminate_fields_not_read=True,raw_literal_scratch_GPR_EPC_fault_parity_claimed=False,body_words=103,frame=176,different_words=12,effective_controls=controls,paths=reports,proof_sha256=hashlib.sha256(json.dumps(reports,sort_keys=True).encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'boolean-proof.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
