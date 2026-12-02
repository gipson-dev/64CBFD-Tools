"""Prove the complete C relation before restoring register/CSE scheduling words."""
import csv,io,json,re,struct,subprocess
from tools.experiments import game_viewport_dimension_tables_15015fbc_compile as r
from tools.experiments import game_viewport_dimension_tables_15015fbc_block as proof
INSERTED=(7,21,28,42)
def original_object():
 text=(r.O/'original-owner.s').read_text();body=re.search(r'(glabel func_15015FBC\s+.*?endlabel func_15015FBC)',text,re.S)[1];p=r.O/'original-target.s';p.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type func_15015FBC,@function\n'+body+'\n.size func_15015FBC,.-func_15015FBC\n');obj=p.with_suffix('.o');q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
 obj=original_object();rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);assert(len(rb),len(ob))==(408,424)
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms));assert struct.pack('>106I',*truth)==(r.O/'original-func_15015FBC.bin').read_bytes();placements=[]
 for base in(0x800be638,0x80007ff0,0x80008010,0x8000fff0,0x80010010):
  moved={n:(v+base-0x800be638)&0xffffffff if n.startswith('D_800BE6')and 0x800be638<=v<0x800be6b8 else v for n,v in syms.items()};q=proof.compare(tuple(r.bound_blob(rb,rr,moved)),tuple(r.bound_blob(ob,orr,moved)),base);placements.append(q)
 def fail(label,words):
  try:proof.compare(tuple(words),truth,0x800be638)
  except(AssertionError,KeyError,TypeError):return label
  raise AssertionError(('Ineffective control',label))
 index=lambda pred:next(i for i,w in enumerate(raw)if pred(w));controls=[]
 shift=index(lambda w:w>>26==0 and w&63==3 and w>>6&31==1 and w>>16&31==4)
 for label,i,bit in [('wrong-width-half-shift',shift,1<<6),('logical-width-half-shift',shift,1),('wrong-viewport-coordinate',index(lambda w:w>>26==41 and w&65535==0),2),('wrong-three-quarter-factor',index(lambda w:w>>26==9 and w>>21&31==0 and w&65535==3),1),('wrong-four-row-extent',index(lambda w:w>>26==9 and w&65535==16),4),('wrong-height-reload',index(lambda w:w>>26==35),4)]:
  bad=list(raw);bad[i]^=bit;controls.append(fail(label,bad))
 at=next(off//4 for off,rows in rr.items()if rows==[('R_MIPS_LO16','D_800BE658')]);bad=list(raw);bad[at]=(bad[at]&0xffff0000)|((bad[at]+8)&65535);controls.append(fail('wrong-middle-row-bound',bad))
 i=index(lambda w:w>>26==0 and w&63==37 and w>>11&31==2);bad=list(raw);bad[i]=(bad[i]&~(31<<11))|(16<<11);controls.append(fail('clobbered-saved-S0',bad))
 rw,ow=struct.unpack('>102I',rb),struct.unpack('>106I',ob);assert [ow[i]for i in INSERTED]==[0x3c05800c,0x01005025,0x0004c043,0x00047843]or [truth[i]for i in INSERTED]==[0x3c05800c,0x01005025,0x0004c043,0x00047843]
 mapping=[];insert_after={};i=0
 for j in range(106):
  if j in INSERTED:assert i>0 and i-1 not in insert_after;insert_after[i-1]=j
  else:mapping.append((i,j));i+=1
 assert i==102
 enc=lambda rows:';'.join(k+':'+n for k,n in rows)or'-';rows=[];direct=0
 for i,j in mapping:
  a,b=rw[i],ow[j];ar,br=rr.get(i*4,[]),orr.get(j*4,[]);insert=insert_after.get(i)
  if a==b and ar==br:direct+=1
  if a==b and ar==br and insert is None:continue
  rows.append(dict(filename='game_433F0',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=enc(ar),replacement_relocations=enc(br),note='Restore proved viewport register/store schedule and four redundant address/half-width setup words',insert_after=f'0x{ow[insert]:08X}'if insert is not None else'',insert_after_relocations=enc(orr.get(insert*4,[]))if insert is not None else'',omit='false'))
 old=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));assert not[x for x in csv.DictReader(io.StringIO(old.decode()))if x['function']==r.FN];s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'guard-additions.csv').write_text(s.getvalue());(r.O/'proposed-guards.csv').write_bytes(old+s.getvalue().encode())
 q=dict(function=r.FN,raw_words=102,retail_words=106,slot_words=109,frame=0,guard_rows=len(rows),aligned_equal_words=direct,insertions=4,omissions=0,inserted_original_words=list(INSERTED),inserted_roles=['duplicate height-table HI16','duplicate lower-bound register copy','recompute half-width for first row','recompute half-width for second row'],all32bit_dimensions_symbolically_equal=True,coherent_global_cluster_placements=5,placements=placements,source_only_references_fixed_cluster=True,effective_controls=controls,source_installed=False,matching_credit=0,scope=proof.__doc__)
 (r.O/'guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('scope','placements')}),flush=True);return q
if __name__=='__main__':main()
