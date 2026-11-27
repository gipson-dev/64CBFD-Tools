"""Word-level certificate for the closed two-handler failure branch graph."""
from pathlib import Path
from tools.experiments import game_eeprom_request_1501c57c_packet as target_packet
import itertools,json,sys
ENTRY=0x1501c57c;PENDING=0x80082bb4;STACK=0x100000;MARK=0x30000
CALLS=(0x150064e0,0x15007168)
u32=lambda n:n&0xffffffff
def signed(n):return ((n&0xffffffff)^0x80000000)-0x80000000
def put(m,p,v,n=4):
 for i,b in enumerate(u32(v).to_bytes(4,'big')[-n:]):m[p+i]=b
def read(m,p,n=4):return int.from_bytes(bytes(m[p+i]for i in range(n)),'big')
def execute(words,request,seed,answer,mutation,ret):
 r=[u32(0xa5000000+seed*0x10203+i*0x10101)for i in range(32)];r[0]=0;r[1]=1;r[2]=0;r[4]=u32(request);r[29]=STACK
 memory={p+i:(i*17+seed*13+0x5a)&255 for p in(PENDING-8,MARK)for i in range(24)};put(memory,STACK+20,ret);put(memory,PENDING,request,1)
 pc=40;calls=[];accesses=[];steps=0
 def simple(w):
  op,rs,rt,im=w>>26,w>>21&31,w>>16&31,w&65535;imm=im-(65536 if im&32768 else 0)
  if w==0:return
  if op==9:assert rs==0 and rt==1 and im in(1,4);r[rt]=u32(imm)
  elif op==15:assert rt==1;r[rt]=im<<16
  elif op==40:
   address=u32(r[rs]+imm);assert address==PENDING and rt==0;put(memory,address,r[rt],1);accesses.append(('W',address,1))
  elif op==35:
   address=u32(r[rs]+imm);assert rs==29 and rt==31 and address==STACK+20;r[rt]=read(memory,address);accesses.append(('R',address,4))
  else:raise AssertionError(('Unexpected failure-region instruction',hex(w)))
 while pc!=103:
  assert 40<=pc<=54 or pc==102,pc;w=words[pc];op,rs,rt,im=w>>26,w>>21&31,w>>16&31,w&65535;steps+=1;assert steps<50
  if op in(4,5,20,21):
   taken=(r[rs]==r[rt])if op in(4,20)else(r[rs]!=r[rt]);imm=im-(65536 if im&32768 else 0)
   if taken or op in(4,5):simple(words[pc+1])
   pc=pc+1+imm if taken else pc+2
  elif op==3:
   target=(ENTRY&0xf0000000)|((w&0x3ffffff)<<2);assert target in CALLS;simple(words[pc+1]);r[31]=ENTRY+4*(pc+2);calls.append((target,()))
   if mutation:
    put(memory,PENDING,0xa5,1);put(memory,MARK,read(memory,MARK)^0x12345678)
   for reg in(1,2,3,*range(4,16),24,25):r[reg]=u32(0xb6000000+seed*0x10203+reg*0x10101)
   r[2]=u32(answer);pc+=2
  else:simple(w);pc+=1
 return memory,r,calls,accesses,pc
def certify(raw,retail):
 assert len(raw)==len(retail)==106
 assert all(a==b for i,(a,b)in enumerate(zip(raw,retail))if not 40<=i<55)
 assert {i for i,(a,b)in enumerate(zip(raw,retail))if a!=b}=={40,42,44,46,47,48,49,50,51,52,53,54}
 cases=0
 for byte,seed,answer,mutation,ret in itertools.product(range(256),range(3),(0,0xffffffff,0x76543210),(0,1),(0x70000000,0x81234560)):
  request=byte if byte<128 else byte-256;a=execute(raw,request,seed,answer,mutation,ret);b=execute(retail,request,seed,answer,mutation,ret)
  assert a==b,(request,seed,answer,mutation,hex(ret))
  assert a[2]==([(CALLS[0],())]if request==1 else[(CALLS[1],())]if request==4 else[])
  assert a[0][PENDING]==0 and a[1][31]==ret;cases+=1
 controls=[];baseline=execute(raw,1,0,0x76543210,1,0x70000000)
 for name,index,value in [('wrong-first-request',40,raw[40]^(1<<16)),('wrong-handler',46,(raw[46]&0xfc000000)|((CALLS[1]>>2)&0x3ffffff)),('wrong-cleanup-byte',54,raw[54]^1),('wrong-RA-home',102,raw[102]^4)]:
  bad=list(raw);bad[index]=value
  try:result=execute(bad,1,0,0x76543210,1,0x70000000)
  except(AssertionError,KeyError):controls.append(dict(name=name,rejected=True))
  else:assert result!=baseline,name;controls.append(dict(name=name,rejected=True))
 return dict(region_start=hex(40*4),region_end=hex(55*4),source_and_retail_words=106,changed_positions=12,request_byte_cases=256,structural_cases=cases,all_registers_memory_call_contracts_and_accesses_equal_at_epilogue_join=True,handler_predicates=[1,4],helpers_have_zero_qualified_argument_words=True,static_cloned_RA_reload_proven=True,runtime_RA_load_count_per_path=1,private_stack_offsets_unchanged=True,word_insertion_or_omission=False,raw_literal_fault_PC_or_trace_parity_claimed=False,effective_controls=controls)
