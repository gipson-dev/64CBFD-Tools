"""Derive word/binding rows only after closed entry and loop relations."""
import csv,io,json,re,struct,subprocess
from tools.experiments import game_actor_matrix_history_draw_151895f4_compile as r
from tools.experiments import game_actor_matrix_history_draw_151895f4_block as proof
def original_object():
 text=(r.O/'original-owner.s').read_text();body=re.search(r'(glabel func_151895F4\s+.*?endlabel func_151895F4)',text,re.S)[1];p=r.O/'original-target.s';p.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type func_151895F4,@function\n'+body+'\n.size func_151895F4,.-func_151895F4\n');obj=p.with_suffix('.o')
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
 obpath=original_object();rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obpath,r.FN);assert len(rb)==len(ob)==432
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms));assert struct.pack('>108I',*truth)==(r.O/('original-'+r.FN+'.bin')).read_bytes()
 names=('D_800BE9C0','D_800CC2D0','D_800DF7C0','D_800DF7C4','func_150849CC','func_1503DA9C','func_1502DB20','func_1502C974');placements=[]
 for bias in(0,0x7ff0,0x10010,0x18010):
  places=dict(syms,**{n:(syms[n]+bias)&0xffffffff for n in names});p=proof.compare(tuple(r.bound_blob(rb,rr,places)),tuple(r.bound_blob(ob,orr,places)),places);assert p['coverage']==[108,107]and p['unreached']==[[],[58]];placements.append(p)
 def fail(label,bad):
  try:proof.compare(tuple(bad),truth,syms)
  except(AssertionError,KeyError,TypeError,StopIteration):return label
  raise AssertionError(('Ineffective control',label))
 index=lambda predicate:next(i for i,w in enumerate(raw)if predicate(w))
 mutations=[('wrong-matrix-stride',index(lambda w:w>>26==0 and w&63==0 and w>>6&31==6),1<<6),('wrong-actor-bound',index(lambda w:w>>26==10 and w&65535==25),1),('wrong-actor-flags-read',index(lambda w:w>>26==35 and w&65535==0x94),4),('wrong-replacement-flags',index(lambda w:w>>26==35 and w&65535==0x14),4),('wrong-opacity-byte',index(lambda w:w>>26==40),1),('wrong-step-increment',index(lambda w:w>>26==0 and w&63==0 and w>>6&31==5),1<<6),('wrong-view-halfword',index(lambda w:w>>26==33 and w&65535==0x9a),2),('wrong-escaped-output-pointer',index(lambda w:w>>26==9 and w>>21&31==29 and w&65535==0x64),4),('wrong-saved-home',1,4),('wrong-private-flags-home',index(lambda w:w>>26==43 and w>>21&31==29 and w&65535==0x68),4),('wrong-matrix-buffer-field',index(lambda w:w>>26==35 and w>>21&31==20 and w&65535==8),4),('wrong-render-helper',index(lambda w:w>>26==3 and(0x10000000|((w&0x3ffffff)<<2))==syms['func_1502C974']),1)]
 controls=[]
 for label,i,bit in mutations:bad=list(raw);bad[i]^=bit;controls.append(fail(label,bad))
 encode=lambda refs:';'.join(k+':'+n for k,n in refs)or'-';rows=[]
 for i,(a,b)in enumerate(zip(struct.unpack('>108I',rb),struct.unpack('>108I',ob))):
  ar,br=rr.get(i*4,[]),orr.get(i*4,[])
  if a==b and ar==br:continue
  rows.append(dict(filename='generated_1B5CC0',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Restore proved actor-history draw register roles private homes and schedule',insert_after='',insert_after_relocations='',omit='false'))
 old=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));assert not[x for x in csv.DictReader(io.StringIO(old.decode()))if x['function']==r.FN]
 output=io.StringIO(newline='');csv.DictWriter(output,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'guard-additions.csv').write_text(output.getvalue());(r.O/'proposed-guards.csv').write_bytes(old+output.getvalue().encode())
 q=dict(function=r.FN,raw_words=108,retail_words=108,frame=144,direct_bound_words=sum(a==b for a,b in zip(raw,truth)),guard_rows=len(rows),insertions=0,omissions=0,placements=placements,ordinary_ABI_loop_relation_proved=True,escaped_four_byte_output_address_and_call_observations_equal=True,exact_frame_size_and_saved_caller_homes=True,public_writes_calls_and_return_equal_in_order=True,ordinary_reads_stable_only_between_writes_or_calls=True,original_unreachable_duplicate_load_word=58,bindings_derived_from_independent_original_ASM=True,effective_controls=controls,source_installed=False,matching_credit=0,scope=proof.__doc__)
 (r.O/'guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('placements','scope')},indent=2),flush=True);return q
if __name__=='__main__':main()
