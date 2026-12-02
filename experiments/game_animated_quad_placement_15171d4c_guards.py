"""Prove the full source, then derive checked replacements plus one scheduling NOP."""
import csv,io,json,re,struct,subprocess
from tools.experiments import game_animated_quad_placement_15171d4c_compile as r
from tools.experiments import game_animated_quad_placement_15171d4c_block as proof
def original_object():
 text=(r.O/'original-owner.s').read_text();body=re.search(r'(glabel func_15171D4C\s+.*?endlabel func_15171D4C)',text,re.S)[1];p=r.O/'original-target.s';p.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type func_15171D4C,@function\n'+body+'\n.size func_15171D4C,.-func_15171D4C\n');obj=p.with_suffix('.o');q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
 obpath=original_object();rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obpath,r.FN);assert len(rb)==436 and len(ob)==440
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms));assert struct.pack('>110I',*truth)==(r.O/('original-'+r.FN+'.bin')).read_bytes()
 placements=[]
 for bias in(0,0x7ff0,0x10010,0x18010):
  names=('D_8008CA4C','func_15171CA0','func_15172B20','func_1516972C');p=dict(syms,**{n:(syms[n]+bias)&0xffffffff for n in names});q=proof.compare(tuple(r.bound_blob(rb,rr,p)),tuple(r.bound_blob(ob,orr,p)),p);assert q['paths']==4 and q['coverage_words']==[109,110]and not any(q['unreached']);placements.append(q)
 def fail(label,words):
  try:proof.compare(tuple(words),truth,syms)
  except(AssertionError,KeyError,TypeError,StopIteration):return label
  raise AssertionError(('Ineffective control',label))
 index=lambda pred:next(i for i,w in enumerate(raw)if pred(w));controls=[]
 for label,i,bit in [('wrong-lifetime-half',index(lambda w:w>>26==33 and w&65535==0x3e),2),('wrong-flag-mask',index(lambda w:w>>26==12 and w&65535==2),1),('wrong-texture-width',index(lambda w:w>>26==37 and w&65535==6),2),('wrong-texture-origin',index(lambda w:w>>26==9 and w&65535==0x2000),1),('wrong-vertex-y',index(lambda w:w>>26==41 and w&65535==0x42),2),('wrong-width-bias',index(lambda w:w>>26==9 and w&65535==0x100),1),('wrong-saved-RA-home',1,4),('wrong-projected-position',index(lambda w:w>>26==17 and w>>21&31==0 and w>>11&31==12),1<<11)]:
  bad=list(raw);bad[i]^=bit;controls.append(fail(label,bad))
 i=index(lambda w:w>>26==17 and w>>21&31==16 and w&63==0);w=raw[i];bad=list(raw);bad[i]=(w&~0x1ff800)|((w>>11&31)<<16)|((w>>16&31)<<11);controls.append(fail('reversed-FP-add-operands',bad))
 old,oldrefs=r.payload(r.O/'screened-snapshot/selected-owner.o',r.FN);controls.append(fail('old-T-origin-before-width-source',r.bound_blob(old,oldrefs,syms)))
 rw,ow=struct.unpack('>109I',rb),struct.unpack('>110I',ob);assert ow[59]==0 and ow[58]>>26==17 and ow[58]>>21&31==0
 encode=lambda x:';'.join(k+':'+n for k,n in x)or'-';rows=[];mapped_equal=0
 for i,a in enumerate(rw):
  j=i if i<=58 else i+1;b=ow[j];ar=rr.get(i*4,[]);br=orr.get(j*4,[]);insert=i==58
  if a==b and ar==br:mapped_equal+=1
  if a==b and ar==br and not insert:continue
  rows.append(dict(filename='generated_19F150',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Restore proved quad-placement registers and schedule with MFC1 latency NOP',insert_after='0x00000000'if insert else'',insert_after_relocations='-'if insert else'',omit='false'))
 old=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));assert not[x for x in csv.DictReader(io.StringIO(old.decode()))if x['function']==r.FN];stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'guard-additions.csv').write_text(stream.getvalue());(r.O/'proposed-guards.csv').write_bytes(old+stream.getvalue().encode())
 q=dict(function=r.FN,raw_words=109,retail_words=110,raw_frame=48,retail_frame=48,guard_rows=len(rows),same_index_equal_words=sum(a==b for a,b in zip(raw,truth)),aligned_equal_words=mapped_equal,insertions=1,omissions=0,inserted_word=0,insert_after_raw_word=58,retail_inserted_word_index=59,retail_preceding_instruction='MFC1 V1,F4',complete_four_path_symbolic_relation=True,record_byte_overlay_at_every_unknown_read_and_call=True,FP_operations_and_operand_graphs_equal=True,private_frame_and_saved_state_preserved=True,placements=placements,effective_controls=controls,old_width_capture_regression_rejected=True,source_installed=False,matching_credit=0,scope=proof.__doc__)
 (r.O/'guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('scope','placements')},indent=2),flush=True);return q
if __name__=='__main__':main()
