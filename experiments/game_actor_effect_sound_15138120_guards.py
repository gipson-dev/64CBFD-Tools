"""Prove the sole independent constant-load swap and derive exact guards."""
import csv,io,json,re,struct,subprocess
from tools.experiments import game_actor_effect_sound_15138120_compile as r
def main():
 text=(r.O/'original-owner.s').read_text();body=re.search(r'(glabel func_15138120\s+.*?endlabel func_15138120)',text,re.S)[1]
 p=r.O/'original-target.s';p.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type func_15138120,@function\n'+body+'\n.size func_15138120,.-func_15138120\n')
 obj=p.with_suffix('.o');q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN)
 rw,ow=struct.unpack('>112I',rb),struct.unpack('>112I',ob);assert rr==orr and len(rb)==len(ob)==448
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
 assert struct.pack('>112I',*r.bound_blob(ob,orr,syms))==(r.O/'original-func_15138120.bin').read_bytes()
 assert [i for i,(a,b)in enumerate(zip(rw,ow))if a!=b]==[46,47]
 assert rw[46:48]==ow[46:48][::-1]==(0x24190078,0x240800F0)
 # Both instructions read only immutable zero, write different nonspecial GPRs,
 # cannot trap, and are outside every branch delay slot. No edge enters word47.
 for words in (rw,ow):
  assert words[45]>>26==35
  for i,w in enumerate(words):
   op=w>>26
   if op in (1,4,5,6,7,20,21,22,23):assert i+1+(((w&65535)^32768)-32768)!=47
   if op in (2,3):assert ((w&0x3ffffff)<<2)&0xfffffff!=((0x15138120+47*4)&0xfffffff)
 for bias in(0,0x7ff0,0x10010,0x18010):
  places={n:(v+bias)&0xffffffff for n,v in syms.items()};a=list(r.bound_blob(rb,rr,places));b=tuple(r.bound_blob(ob,orr,places));a[46:48]=a[46:48][::-1];assert tuple(a)==b
 rows=[]
 for i in (46,47):
  assert i*4 not in rr
  rows.append(dict(filename='game_161520',function=r.FN,offset=hex(i*4),expected=f'0x{rw[i]:08X}',replacement=f'0x{ow[i]:08X}',expected_relocations='-',replacement_relocations='-',note='Restore independent actor-effect lifetime constant-load schedule',insert_after='',insert_after_relocations='',omit='false'))
 old=(r.B/'conker/retail_word_patches.us.csv').read_bytes();assert not[row for row in csv.DictReader(io.StringIO(old.decode()))if row['function']==r.FN]
 out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=next(csv.reader(io.StringIO(old.decode()))),lineterminator='\n').writerows(rows)
 (r.O/'guard-additions.csv').write_text(out.getvalue());(r.O/'proposed-guards.csv').write_bytes(old+out.getvalue().encode())
 report=dict(function=r.FN,raw_words=112,retail_words=112,frame=136,direct_words=110,guard_rows=2,insertions=0,omissions=0,bindings_identical=True,alias_preserving_rebases=4,normalization_proved=True,proof='All words and bindings identical except adjacent nontrapping zero-source ADDIU instructions writing T0 and T9. No branch edge enters second word. Independent swap preserves every state outside the interior cut.',source_installed=False,matching_credit=0)
 (r.O/'guard-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
