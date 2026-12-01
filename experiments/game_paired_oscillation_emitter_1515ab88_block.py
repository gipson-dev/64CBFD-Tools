"""Prove seven caller-saved register substitutions and literal-value bindings."""
import csv,hashlib,io,json,struct,subprocess
from tools.experiments import game_paired_oscillation_emitter_1515ab88_compile as r
from tools.experiments import game_paired_oscillation_emitter_1515ab88_packet as target_packet
from tools.experiments.game_actor_classifier_candidates import sections
SP=0x40000-272;PARENT=0x30000;REQUEST=SP+0x9C;PAYLOAD=SP+0x74
PREFIX=bytes.fromhex('40C90FDB3A83126F3C23D70A45CE2000451620003DCCCCCD3E19999A3E19999A')
EXTRA=bytes.fromhex('3DA3D70A3DCCCCCD3E19999A');POOL=PREFIX+EXTRA+bytes(4)
NAMES={0x3DA3D70A:'D_800A6414',0x3DCCCCCD:'D_800A6418',0x3E19999A:'D_800A641C'}
def bind_literals(data,refs,pool):
 assert pool==POOL
 data=bytearray(data);refs={k:list(v)for k,v in refs.items()};changed=set();bindings=[]
 for at,rows in list(refs.items()):
  if rows!=[('R_MIPS_LO16','.rodata')]:continue
  w=struct.unpack_from('>I',data,at)[0];assert w>>26==49;reg=w>>21&31
  hi=max(p for p,v in refs.items()if p<at and v==[('R_MIPS_HI16','.rodata')]and struct.unpack_from('>I',data,p)[0]>>16&31==reg)
  hw=struct.unpack_from('>I',data,hi)[0];off=((hw&65535)<<16)+((w&65535)^32768)-32768
  bits=int.from_bytes(pool[off:off+4],'big');name=NAMES[bits];assert off in(32,36,40)
  for p,word,kind in((hi,hw,'R_MIPS_HI16'),(at,w,'R_MIPS_LO16')):
   assert p not in changed;changed.add(p);refs[p]=[(kind,name)];struct.pack_into('>I',data,p,word&0xFFFF0000)
  bindings.append(dict(HI=hi,LO=at,pool_offset=off,bits=hex(bits),retail_symbol=name))
 assert len(changed)==6 and len(bindings)==3
 return bytes(data),refs,bindings
def fragment(words):
 regs=[('incoming',i)for i in range(32)];regs[0]=0;regs[29]=SP;regs[19]=PARENT;regs[20]=REQUEST;regs[21]=PAYLOAD;regs[4]=REQUEST;regs[17]=('first-option',);regs[14]=('second-option-or-six',)
 memory=[]
 def ori(a,b):
  return ('OR',tuple(sorted((a,b),key=repr)))
 for i in range(219,230):
  w=words[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;imm=((w&65535)^32768)-32768
  if op==0 and w&63==37:regs[rd]=ori(regs[rs],regs[rt])if rs and rt else regs[rs or rt]
  elif op==13:regs[rt]=ori(regs[rs],w&65535)
  elif op==9:assert rs==0;regs[rt]=imm
  elif op==36:regs[rt]=('byte',regs[rs]+imm)
  elif op==43:memory.append((regs[rs]+imm,regs[rt]))
  elif op==3:assert i==228 and w==0x0D44C0A0
  else:raise AssertionError((i,hex(w)))
 scratch={8,9,10,11,15,24,25}
 return {i:v for i,v in enumerate(regs)if i not in scratch},memory
def prove(a,b):
 assert len(a)==len(b)==257
 different=[i for i,(x,y)in enumerate(zip(a,b))if x!=y]
 assert different==[219,220,221,222,225,226,229],different
 assert fragment(a)==fragment(b)
 live,stores=fragment(a)
 assert [p for p,v in stores]==[REQUEST+0x58,SP+0x10,SP+0x14]
 assert stores[1:]==[(SP+0x10,('byte',PARENT+0xC)),(SP+0x14,('byte',PARENT+1))]
 assert live[4]==REQUEST and live[5]==2 and live[6]==0 and live[7]==40
 assert a[54]==b[54]==0x27B50074 and a[90]==b[90]==0x27B4009C
 return dict(changed_words=7,indices=different,same_per_address_store_events=True,all_nonrenamed_registers_equal=True,
  same_six_factory_arguments_including_both_stack_words=True,request_and_payload_original_physical_addresses=True,
  raw_scope='Ordinary disjoint state and private stack; providers do not observe unrelated caller-saved registers; no raw timing/fault-prefix or volatile-register-return claim')
def main():
 target_packet.prepare()
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(r.O/'replay-original-target.o'),str(r.O/'original-func_1515AB88.s')],cwd=r.R,capture_output=True,text=True);assert q.returncode==0,q.stderr
 data,refs=r.payload(r.O/'selected-owner.o',r.FN);original,original_refs=r.payload(r.O/'replay-original-target.o',r.FN)
 assert len(data)==len(original)==1028
 syms={n:s[1]for _,n,s,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
 pool=sections(r.O/'selected-owner.o')['.rodata'][1]
 assert sections(r.O/'baseline-recipe-owner.o')['.rodata'][1]==PREFIX
 assert (r.R/'conker/conker.us.bin').read_bytes()[0x24AED4:0x24AEE0]==EXTRA
 rebound,newrefs,bindings=bind_literals(data,refs,pool)
 a=r.bound_blob(rebound,newrefs,syms);b=r.bound_blob(original,original_refs,syms)
 assert struct.pack('>257I',*b)==(r.O/'original-func_1515AB88.bin').read_bytes()[:1028]
 assert (r.O/'original-func_1515AB88.bin').read_bytes()[1028:]==bytes(4)
 proof=prove(a,b);controls=[]
 for name,index in(('changed-option',220),('wrong-parent-byte',222),('wrong-delay-argument',229),('changed-loop',236)):
  bad=list(a);bad[index]^=1
  try:prove(bad,b)
  except(AssertionError,TypeError):controls.append(name)
  else:raise AssertionError(name)
 bad=bytearray(pool);bad[32]^=1
 try:bind_literals(data,refs,bytes(bad))
 except AssertionError:controls.append('changed-new-literal')
 else:raise AssertionError('Ineffective literal control')
 prior=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())));stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n');rows=[]
 ow=struct.unpack('>257I',original);rw=struct.unpack('>257I',data);rel=lambda rows:';'.join(k+':'+n for k,n in rows)or'-'
 for i,w in enumerate(rw):
  ar=refs.get(i*4,[]);br=original_refs.get(i*4,[])
  if w==ow[i]and ar==br:continue
  row=dict(filename='generated_185560',function=r.FN,offset=hex(i*4),expected=hex(w),replacement=hex(ow[i]),expected_relocations=rel(ar),replacement_relocations=rel(br),note='Bind verified paired-emitter literals and normalize one proved caller-saved register cycle',insert_after='',insert_after_relocations='',omit='false');writer.writerow(row);rows.append(row)
 assert len(rows)==13
 normalized=bytearray(data);normalized_refs={p:list(v)for p,v in refs.items()}
 for row in rows:
  at=int(row['offset'],0);assert struct.unpack_from('>I',normalized,at)[0]==int(row['expected'],0)
  assert rel(normalized_refs.get(at,[]))==row['expected_relocations']
  struct.pack_into('>I',normalized,at,int(row['replacement'],0))
  rr=original_refs.get(at,[])
  if rr:normalized_refs[at]=list(rr)
  else:normalized_refs.pop(at,None)
 assert bytes(normalized)==original and normalized_refs==original_refs and len(original_refs)==24
 (r.O/'replay-proposed-guards.csv').write_bytes(prior+stream.getvalue().encode())
 proof.update(function=r.FN,raw_words=257,retail_body_words=257,slot_words=258,alignment_words=1,frame=272,
  guard_rows=13,insertions=0,omissions=0,previous32_literal_bytes_unchanged=True,new_literal_bytes=12,new_zero_alignment_bytes=4,
  literal_bindings=bindings,all257_words_and24_relocations_equal_after_proposed_normalization=True,normalization_proved=True,
  effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-guard-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof),flush=True);return proof
