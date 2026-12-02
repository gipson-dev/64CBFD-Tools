"""Derive exact word/binding guards only after the complete loop relation."""
import csv,io,json,re,struct,subprocess
from tools.experiments import game_record_actor_mask_dispatch_15114188_compile as r
from tools.experiments import game_record_actor_mask_dispatch_15114188_block as proof
def original_object():
 text=(r.O/'original-owner.s').read_text();body=re.search(r'(glabel func_15114188\s+.*?endlabel func_15114188)',text,re.S)[1]
 p=r.O/'original-target.s';p.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type func_15114188,@function\n'+body+'\n.size func_15114188,.-func_15114188\n');obj=p.with_suffix('.o')
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
 original=original_object();rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(original,r.FN);assert len(rb)==len(ob)==448
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms));assert struct.pack('>112I',*truth)==(r.O/'original-func_15114188.bin').read_bytes()
 placements=[]
 for bias in(0,0x7ff0,0x10010,0x18010):
  places=dict(syms,**{n:(syms[n]+bias)&0xffffffff for n in('D_800DBEF0','D_800DBEF4','D_800DBF94','D_800CC2D0','func_1511473C')});p=proof.compare(tuple(r.bound_blob(rb,rr,places)),tuple(r.bound_blob(ob,orr,places)),places);assert p['coverage']==[112,112];placements.append(p)
 def expect_failure(label,bad):
  try:proof.compare(tuple(bad),truth,syms)
  except(AssertionError,KeyError,TypeError,StopIteration):return label
  raise AssertionError(('Ineffective control',label))
 controls=[]
 # Select sites by actual decoded instructions, not by the former two-word
 # callback screen's register assumptions.
 index=lambda cond:next(i for i,w in enumerate(raw)if cond(w))
 mutations=[('wrong-pending-store',index(lambda w:w==0xacb90000),2),('wrong-actor-bound',index(lambda w:w>>26==10 and w&65535==25),1),('wrong-dispatch-byte',index(lambda w:w>>26==36 and w&65535==0x92),1),('wrong-final-flag-clear',index(lambda w:w>>26==12 and w&65535==0xff73),1),('wrong-actor-gate-byte',index(lambda w:w>>26==36 and w&65535==0x127),1),('wrong-record-callback-slot',index(lambda w:w>>26==35 and w&65535==0x78),4),('wrong-direct-helper',index(lambda w:w>>26==3),1),('wrong-saved-home',1,4)]
 for label,i,bit in mutations:bad=list(raw);bad[i]^=bit;controls.append(expect_failure(label,bad))
 # A provider observing only A0/A1 would miss this error. Alter only the
 # indirect call's A2 observation to prove the stronger ABI gate is active.
 original_call=proof.Block.call
 def wrong_third(self,target):
  if self.side=='raw'and target!=self.syms['func_1511473C']:self.r[6]=('WRONG_RECORD_BASE_CONTEXT',)
  return original_call(self,target)
 try:proof.Block.call=wrong_third;controls.append(expect_failure('wrong-third-callback-word',raw))
 finally:proof.Block.call=original_call
 rw,ow=struct.unpack('>112I',rb),struct.unpack('>112I',ob);encode=lambda refs:';'.join(k+':'+n for k,n in refs)or'-';rows=[]
 for i,(a,b)in enumerate(zip(rw,ow)):
  ar,br=rr.get(i*4,[]),orr.get(i*4,[])
  if a==b and ar==br:continue
  rows.append(dict(filename='generated_13D350',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Restore proved effect-record actor-loop register roles and branch-delay schedule',insert_after='',insert_after_relocations='',omit='false'))
 old=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));assert not[row for row in csv.DictReader(io.StringIO(old.decode()))if row['function']==r.FN]
 output=io.StringIO(newline='');csv.DictWriter(output,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'guard-additions.csv').write_text(output.getvalue());(r.O/'proposed-guards.csv').write_bytes(old+output.getvalue().encode())
 q=dict(function=r.FN,raw_words=112,retail_words=112,frame=64,direct_bound_words=sum(a==b for a,b in zip(raw,truth)),guard_rows=len(rows),insertions=0,omissions=0,placements=placements,ordinary_ABI_loop_relation_proved=True,all_four_indirect_argument_registers_equal=True,direct_helper_two_argument_ABI=True,exact_private_frame_and_all_saved_registers=True,ordered_public_reads_writes_and_calls_equal=True,bindings_derived_from_independent_original_ASM=True,effective_controls=controls,source_installed=False,matching_credit=0,scope=proof.__doc__)
 (r.O/'guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
