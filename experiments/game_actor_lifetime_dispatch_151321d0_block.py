"""Derive only the word/binding changes after complete symbolic equivalence."""
import csv,hashlib,io,json,re,struct,subprocess
from tools.experiments import game_actor_lifetime_dispatch_151321d0_compile as r
from tools.experiments import game_actor_lifetime_dispatch_151321d0_packet as target_packet
from tools.experiments.game_actor_lifetime_dispatch_151321d0_symbolic import compare
def inputs():
 source=(r.O/'original-owner.s').read_text();body=re.search(r'(glabel func_151321D0\s+.*?endlabel func_151321D0)',source,re.S)[1];p=r.O/'replay-original-target.s';p.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type func_151321D0,@function\n'+body+'\n.size func_151321D0,.-func_151321D0\n');obj=p.with_suffix('.o');q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);assert len(rb)==len(ob)==476;syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};assert struct.pack('>119I',*r.bound_blob(ob,orr,syms))==(r.O/'original-func_151321D0.bin').read_bytes();return rb,rr,ob,orr,syms
def main():
 target_packet.prepare()
 rb,rr,ob,orr,syms=inputs();counts=[];family=('D_800898B0','D_80089914','D_8008997C','D_80089988');clock=('D_800BE9E4',);helpers=('func_1514672C','func_1516972C')
 for bias in (0,0x7ff0,0x10010,0x18010):
  places=dict(syms,**{n:(syms[n]+bias)&0xffffffff for n in family+clock+helpers});counts.append(compare(tuple(r.bound_blob(rb,rr,places)),tuple(r.bound_blob(ob,orr,places))))
 raw,truth=tuple(r.bound_blob(rb,rr,syms)),tuple(r.bound_blob(ob,orr,syms));controls=[]
 timer=raw.index(0x86180064);call=next(i for i,w in enumerate(raw)if w>>26==3 and 0x10000000|((w&0x3ffffff)<<2)==syms['func_1514672C'])
 variants=[('wrong-clear-mask',6,raw[6]^1),('wrong-callback-index',17,raw[17]^1),('wrong-callback-result-branch',25,raw[25]^(1<<26)),('wrong-private-expiry-home',16,raw[16]^4),('lost-early-expiry-copy',58,0x00001825),('wrong-timer-store',timer+3,raw[timer+3]^2),('wrong-position-helper',call,raw[call]^1)]
 for name,i,w in variants:
  bad=list(raw);bad[i]=w
  try:compare(tuple(bad),truth)
  except (AssertionError,KeyError,TypeError,StopIteration):controls.append(name)
  else:raise AssertionError(('Ineffective proof control',name,i,hex(raw[i])))
 bad=list(raw);bad[timer],bad[timer+1]=bad[timer+1],bad[timer]
 try:compare(tuple(bad),truth)
 except (AssertionError,KeyError,TypeError,StopIteration):controls.append('reordered-independent-public-reads')
 else:raise AssertionError('Ineffective access-order control')
 rw,ow=struct.unpack('>119I',rb),struct.unpack('>119I',ob);encode=lambda a:';'.join(k+':'+n for k,n in a)or'-';rows=[]
 for i,(a,b)in enumerate(zip(rw,ow)):
  ar,br=rr.get(i*4,[]),orr.get(i*4,[])
  if a==b and ar==br:continue
  rows.append(dict(filename='generated_15F680',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize proved actor expiry register lifetime and independent copy schedule',insert_after='',insert_after_relocations='',omit='false'))
 old=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'replay-guard-additions.csv').write_text(out.getvalue());(r.O/'replay-proposed-guards.csv').write_bytes(old+out.getvalue().encode());assert len(rows)==44
 q=dict(function=r.FN,normalization_proved=True,partition='Complete loop-free routine, all branch paths',placements=counts,alias_preserving_rebases=4,raw_words=119,retail_words=119,frame=40,direct_words=75,guard_rows=len(rows),insertions=0,omissions=0,ordered_public_reads_writes_calls_and_branch_predicates_equal=True,arbitrary_callback_results_and_public_mutations=True,no_public_nonaliasing_assumption=True,exact_private_stack_bytes_equal=True,all_callee_saved_GPRs_FPRs_SP_and_entry_RA_restored=True,bindings_derived_from_independent_original_ASM=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,scope='Ordinary valid object storage and one-argument callback ABI; every ordered public read is independent. No MMIO, asynchronous observer, private-stack introspection or portable-C fault claim.')
 (r.O/'replay-guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
