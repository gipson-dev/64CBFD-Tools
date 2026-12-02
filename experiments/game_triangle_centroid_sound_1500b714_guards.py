"""Derive exact guards only after the complete centroid/sound relation passes."""
import csv,hashlib,io,json,struct,subprocess
from tools.experiments import game_triangle_centroid_sound_1500b714_compile as r
from tools.experiments import game_triangle_centroid_sound_1500b714_block as proof
INSERT=71
def original_object():
 p=r.O/'original-target.s';p.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type func_1500B714,@function\n'+(r.O/'original-owner.s').read_text()+'\n.size func_1500B714,.-func_1500B714\n');obj=p.with_suffix('.o');q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
 obj=original_object();rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);assert len(rb)==476 and len(ob)==480
 raw,truth,syms=proof.streams();assert tuple(r.bound_blob(ob,orr,syms))==truth and truth[INSERT]==0x01c03825;placements=[]
 for group in range(5):
  moved=dict(syms,func_1500AF08=0x1500af08+group*0x1000000,func_1000FA64=0x1000fa64+group*0x1000000);placements.append(proof.compare(tuple(r.bound_blob(rb,rr,moved)),tuple(r.bound_blob(ob,orr,moved)),moved))
 controls=[]
 def fail(label,words):
  try:proof.compare(tuple(words),truth,syms)
  except(AssertionError,KeyError,TypeError):controls.append(label);return
  raise AssertionError(('Ineffective control',label))
 find=lambda p:next(i for i,w in enumerate(raw)if p(w))
 tests=[('wrong-centroid-divisor',find(lambda w:w>>26==9 and w>>21&31==0 and w&65535==3),1),('wrong-first-coordinate',find(lambda w:w>>26==33 and w&65535==0),2),('wrong-publisher-alpha',find(lambda w:w>>26==9 and w>>21&31==0 and w&65535==128),1),('wrong-intensity-cap',find(lambda w:w>>26==9 and w>>21&31==0 and w&65535==62),1),('wrong-intensity-shift',find(lambda w:w>>26==0 and w&63==3 and w>>6&31==3),1<<6),('wrong-intensity-unsigned-mask',find(lambda w:w>>26==12 and w&65535==65535),0xff00)]
 for label,i,bit in tests:bad=list(raw);bad[i]^=bit;fail(label,bad)
 i=next(i for i,w in enumerate(raw)if i>100 and w>>26==35 and w>>16&31==2);bad=list(raw);bad[i]=0;fail('lost-first-provider-return',bad)
 rw,ow=struct.unpack('>119I',rb),struct.unpack('>120I',ob);enc=lambda rows:';'.join(k+':'+n for k,n in rows)or'-';rows=[];direct=0
 for i,a in enumerate(rw):
  j=i if i<INSERT else i+1;b=ow[j];ar,br=rr.get(i*4,[]),orr.get(j*4,[]);insert=i==INSERT-1
  if a==b and ar==br:direct+=1
  if a==b and ar==br and not insert:continue
  rows.append(dict(filename='game_36680',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=enc(ar),replacement_relocations=enc(br),note='Restore proved centroid private homes and integer schedule with redundant x-argument move',insert_after=f'0x{ow[INSERT]:08X}'if insert else'',insert_after_relocations='-'if insert else'',omit='false'))
 old=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));assert not[x for x in csv.DictReader(io.StringIO(old.decode()))if x['function']==r.FN];s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'guard-additions.csv').write_text(s.getvalue());(r.O/'proposed-guards.csv').write_bytes(old+s.getvalue().encode())
 q=dict(function=r.FN,raw_words=119,retail_words=120,slot_words=120,frame=88,guard_rows=len(rows),aligned_equal_words=direct,insertions=1,omissions=0,inserted_original_index=INSERT,inserted_original_word='0x01C03825',inserted_role='Redundant x argument register copy',private_halfword_vs_fullword_homes_proved=True,proof_placements=5,placements=placements,effective_controls=controls,source_SHA256=hashlib.sha256((r.O/'selected-source.c').read_bytes()).hexdigest(),scope=proof.__doc__,source_installed=False,matching_credit=0);(r.O/'guard-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('placements','scope')}),flush=True);return q
if __name__=='__main__':main()
