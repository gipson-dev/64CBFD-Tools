"""Guard only the complete proved 111-word source/retail relation."""
import csv,hashlib,io,json,re,struct,subprocess
from tools.experiments import game_interpolated_vertex_emitter_1500b1f4_compile as r
from tools.experiments import game_interpolated_vertex_emitter_1500b1f4_block as proof
def original_object():
 body=(r.O/'original-owner.s').read_text();p=r.O/'original-target.s';p.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type func_1500B1F4,@function\n'+body+'\n.size func_1500B1F4,.-func_1500B1F4\n');obj=p.with_suffix('.o');q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
 obj=original_object();rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);assert len(rb)==len(ob)==444
 raw,truth,syms=proof.streams();assert tuple(r.bound_blob(ob,orr,syms))==truth;placements=[]
 for address in(0x80095c64,0x80007ff0,0x80008010,0x8000fff0,0x80010010):
  moved=dict(syms,D_80095C64=address);a=tuple(r.bound_blob(rb,rr,moved));b=tuple(r.bound_blob(ob,orr,moved));placements.append(proof.compare(a,b,moved))
 controls=[]
 def fail(label,words):
  try:proof.compare(tuple(words),truth,syms)
  except(AssertionError,KeyError,TypeError):controls.append(label);return
  raise AssertionError(('Ineffective control',label))
 find=lambda p:next(i for i,w in enumerate(raw)if p(w))
 cases=[('wrong-flags-mask',find(lambda w:w>>26==12 and w&65535==255),1),('wrong-blend-weight',find(lambda w:w>>26==49 and w&65535==4),4),('wrong-first-coordinate',find(lambda w:w>>26==33 and w&65535==0),2),('wrong-alpha',find(lambda w:w>>26==9 and w>>21&31==0 and w&65535==128),1),('wrong-weight-stride',find(lambda w:w>>26==9 and w&65535==8),4),('wrong-x-sign-extension',find(lambda w:w>>26==0 and w&63==3 and w>>11&31==7),1),('wrong-helper-result-carrier',find(lambda w:w>>26==0 and w&63==37 and w>>21&31==2 and w>>11&31==19),1<<21)]
 for label,i,bit in cases:bad=list(raw);bad[i]^=bit;fail(label,bad)
 rw,ow=struct.unpack('>111I',rb),struct.unpack('>111I',ob);enc=lambda rows:';'.join(k+':'+n for k,n in rows)or'-';rows=[]
 for i,(a,b)in enumerate(zip(rw,ow)):
  ar,br=rr.get(i*4,[]),orr.get(i*4,[])
  if a==b and ar==br:continue
  rows.append(dict(filename='game_36680',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=enc(ar),replacement_relocations=enc(br),note='Restore proved weighted-vertex integer/FP roles and finite interpolation schedule',insert_after='',insert_after_relocations='',omit='false'))
 old=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));assert not[x for x in csv.DictReader(io.StringIO(old.decode()))if x['function']==r.FN];s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'guard-additions.csv').write_text(s.getvalue());(r.O/'proposed-guards.csv').write_bytes(old+s.getvalue().encode())
 report=dict(function=r.FN,raw_words=111,retail_words=111,slot_words=111,frame=80,guard_rows=len(rows),aligned_equal_words=111-len(rows),insertions=0,omissions=0,proof_placements=5,placements=placements,effective_controls=controls,source_SHA256=hashlib.sha256((r.O/'selected-source.c').read_bytes()).hexdigest(),scope=proof.__doc__,source_installed=False,matching_credit=0);(r.O/'guard-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k not in('placements','scope')}),flush=True);return report
if __name__=='__main__':main()
