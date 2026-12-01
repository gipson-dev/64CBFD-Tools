"""Prove the complete semantic body before register/scheduling normalization.

The common96-word prefix preserves every low32 tick path by step induction.
The complete suffix has identical public stores, per-address memory events,
and binary32 expression trees/FP-operation multiset, under unchanged FCSR
control and ordinary disjoint heap/globals/private stack. One multiplication
by the finite exact constant0.5 has reversed operands; its single potentially
NaN operand has the same propagation/exception behavior in either order.
Raw code is qualified for nontrapping execution, not enabled-trap prefixes.
The guarded production stream separately equals every retail instruction.
"""
from collections import Counter,defaultdict
import csv,io,json,struct,subprocess
from tools.experiments import game_damped_motion_15158684_compile as r
from tools.experiments import game_damped_motion_15158684_packet as target_packet
OWNER=0x30000;SP=0x40000-48;TIME=0x800BE9A4;INV=0x800BE9A8
def suffix(words):
 regs={0:0,3:OWNER+0xF8,4:OWNER,5:TIME,29:SP,31:0xDEAD0000};fprs={}
 mem={OWNER+i:('word',i)for i in range(0,0x130,4)};mem.update({TIME:('time',),INV:('inverse',)})
 for i,off in enumerate((0x20,0x24,0x28)):mem[SP+off]=('previous',i)
 mem[OWNER+0x108]=('damped',0);mem[OWNER+0x110]=('damped',2);mem[OWNER+0x10C]=('previous',1)
 writes=[];events=defaultdict(list);ops=[];swaps=[]
 for i,w in enumerate(words[96:],96):
  if not w:continue
  op,rs,rt,rd=w>>26,w>>21&31,w>>16&31,w>>11&31;imm=((w&65535)^32768)-32768
  if op==15:
   assert rt not in(*range(16,24),29,30,31,4);regs[rt]=(w&65535)<<16
  elif op==9:
   assert rt not in(*range(16,24),30,31,4);regs[rt]=(regs[rs]+imm)&0xFFFFFFFF
  elif op==49:
   p=(regs[rs]+imm)&0xFFFFFFFF;assert p in mem and rt<20,('Invalid load/saved FPR',i);fprs[rt]=mem[p];events[p].append(('R',mem[p]))
  elif op==57:
   p=(regs[rs]+imm)&0xFFFFFFFF;assert p in mem and OWNER<=p<OWNER+0x130 and rt<20
   mem[p]=fprs[rt];writes.append((p,fprs[rt]));events[p].append(('W',fprs[rt]))
  elif op==17:
   if rs==4:
    assert rd<20 and regs[rt]==0x3F000000;fprs[rd]=('bits',regs[rt])
   else:
    assert rs==16 and w&63 in(0,1,2),('FP control/unsupported operation',i);fd=w>>6&31;assert max(fd,rd,rt)<20
    a,b=fprs[rd],fprs[rt]
    if w&63==2 and b==('bits',0x3F000000)and a!=b:a,b=b,a;swaps.append(i)
    v=({0:'add.s',1:'sub.s',2:'mul.s'}[w&63],a,b);fprs[fd]=v;ops.append(v)
  else:assert w==0x03E00008 and i==165,('Unexpected control opcode',i,hex(w))
 assert regs[29]==SP+48 and regs[31]==0xDEAD0000 and regs[4]==OWNER and regs[2]==1
 return mem,writes,dict(events),Counter(ops),swaps
def verify(raw,truth):
 assert len(raw)==len(truth)==167 and tuple(raw[:96])==tuple(truth[:96])
 a,b=suffix(raw),suffix(truth);assert a[:4]==b[:4],('Different memory or ordered FP expressions',a[1],b[1])
 assert len(a[1])==7 and len(a[3])==27 and len(a[4])==1 and not b[4]
 assert Counter(w>>26 for w in raw)==Counter(w>>26 for w in truth)
 return dict(common_prefix_words=96,public_stores=7,suffix_memory_events=sum(map(len,a[2].values())),FP_operations=sum(a[3].values()),half_constant_operand_swap_indices=a[4])
def main():
 target_packet.prepare()
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(r.O/'replay-original-target.o'),str(r.O/'original-func_15158684.s')],cwd=r.R,capture_output=True,text=True)
 assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 raw,refs=r.payload(r.O/'selected-owner.o',r.FN);old,oldrefs=r.payload(r.O/'replay-original-target.o',r.FN)
 syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
 a=r.bound_blob(raw,refs,syms);b=r.bound_blob(old,oldrefs,syms);proof=verify(a,b);controls=[]
 assert struct.pack('>167I',*b)==(r.O/'original-func_15158684.bin').read_bytes()
 tests=[('wrong-loop',20,a[20]^1),('wrong-gravity',96,a[96]^4)]
 tests += [('wrong-half',next(i for i,w in enumerate(a)if w==0x3C013F00),0x3C013E80)]
 store=next(i for i in range(96,167)if a[i]>>26==57);tests += [('wrong-store',store,a[store]^4)]
 fop=next(i for i in range(96,167)if a[i]>>26==17 and a[i]>>21&31==16);tests += [('saved-FPR-clobber',fop,(a[fop]&~(31<<6))|(20<<6))]
 ret=next(i for i in range(96,167)if a[i]==0x24020001);tests += [('wrong-return',ret,0x24020000)]
 for name,i,w in tests:
  bad=list(a);bad[i]=w
  try:verify(bad,b)
  except(AssertionError,KeyError):controls.append(name)
  else:raise AssertionError(('Ineffective proof control',name))
 prior=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())));s=io.StringIO(newline='');writer=csv.DictWriter(s,fieldnames=fields,lineterminator='\n')
 au,bu=struct.unpack('>167I',raw),struct.unpack('>167I',old);rows=[]
 def reloc(refs,i):return'|'.join(t+':'+n for t,n in refs.get(i*4,[]))or'-'
 for i,(x,y)in enumerate(zip(au,bu)):
  if x==y and refs.get(i*4,[])==oldrefs.get(i*4,[]):continue
  row=dict(filename='generated_185560',function=r.FN,offset=hex(i*4),expected=hex(x),replacement=hex(y),expected_relocations=reloc(refs,i),replacement_relocations=reloc(oldrefs,i),note='Normalize damped motion register allocation and independent scheduling',insert_after='',insert_after_relocations='',omit='false');writer.writerow(row);rows.append(row)
 assert len(rows)==62 and len(refs)==len(oldrefs)==6
 (r.O/'replay-proposed-guards.csv').write_bytes(prior+s.getvalue().encode())
 proof.update(function=r.FN,changed_words=62,guard_rows=62,direct_words=105,raw_frame=48,retail_frame=48,insertions=0,omissions=0,all_six_bindings_preserved_and_one_LO16_relocated=True,all_low32_tick_paths_by_identical_loop_step_induction=True,all_suffix_values_by_symbolic_binary32_expression_trees=True,all_per_address_memory_events_and_public_store_order_equal=True,all_saved_GPRs_FPRs_and_SP_RA_preserved=True,FCSR_control_writes=0,raw_enabled_FP_trap_prefix_equivalence=False,raw_scope='ordinary disjoint state, nontrapping FP execution',guarded_stream_all167_retail_words_and_bindings_identical=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-guard-proof.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof),flush=True);return proof
