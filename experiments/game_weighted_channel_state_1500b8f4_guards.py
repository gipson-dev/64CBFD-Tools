"""Guard only the complete proved positive-count weighted/state source/retail relation."""
import csv,hashlib,io,json,re,struct,subprocess
from tools.experiments import game_weighted_channel_state_1500b8f4_compile as r
from tools.experiments import game_weighted_channel_state_1500b8f4_block as proof
def original_object():
 body=(r.O/'original-owner.s').read_text();p=r.O/'original-target.s';p.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type func_1500B8F4,@function\n'+body+'\n.size func_1500B8F4,.-func_1500B8F4\n');obj=p.with_suffix('.o');q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
 obj=original_object();rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);assert len(rb)==456 and len(ob)==452
 raw,truth,syms=proof.streams();assert tuple(r.bound_blob(ob,orr,syms))==truth;placements=[]
 for group,(weight,state) in enumerate(((0x80095c64,0x800ddbd0),(0x80007ff0,0x80028010),(0x80008010,0x8003fff0),(0x8000fff0,0x80048010),(0x80010010,0x80057ff0))):
  moved=dict(syms,D_80095C64=weight,D_800DDBD0=state,func_1500AF08=0x1500af08+group*0x1000000);a=tuple(r.bound_blob(rb,rr,moved));b=tuple(r.bound_blob(ob,orr,moved));placements.append(proof.compare(a,b,moved))
 controls=[]
 def fail(label,words):
  try:proof.compare(tuple(words),truth,syms)
  except(AssertionError,KeyError,TypeError):controls.append(label);return
  raise AssertionError(('Ineffective control',label))
 find=lambda p:next(i for i,w in enumerate(raw)if p(w))
 cases=[('wrong-flags-mask',find(lambda w:w>>26==12 and w&65535==255),1),('wrong-blend-weight',find(lambda w:w>>26==49 and w&65535==4),4),('wrong-first-coordinate',find(lambda w:w>>26==33 and w&65535==0),2),('wrong-weight-stride',find(lambda w:w>>26==9 and w&65535==8),4),('wrong-channel-state',find(lambda w:w>>26==9 and w>>21&31==0 and w&65535==0x57),1),('wrong-channel-byte',find(lambda w:w>>26==40),1),('wrong-alpha',find(lambda w:w>>26==43 and w>>16&31==0 and w&65535==24),1<<16),('wrong-helper-result-carrier',find(lambda w:w>>26==0 and w&63==37 and w>>21&31==2 and w>>11&31==19),1<<21)]
 for label,i,bit in cases:bad=list(raw);bad[i]^=bit;fail(label,bad)
 omit=101;assert raw[omit]==0x8fa20060
 # On every qualified positive-count path the preceding store writes the live
 # final helper V0 to this home. No intervening instruction changes either.
 assert raw[97]==0xafa20060 and all((w>>16&31)!=2 for w in raw[98:101])
 without=raw[:omit]+raw[omit+1:];proof.compare(without,truth,syms)
 rw,ow=struct.unpack('>114I',rb),struct.unpack('>113I',ob);enc=lambda rows:';'.join(k+':'+n for k,n in rows)or'-';rows=[];direct=0
 for i,a in enumerate(rw):
  omitted=i==omit;j=i if i<omit else i-1;b=a if omitted else ow[j];ar=rr.get(i*4,[]);br=ar if omitted else orr.get(j*4,[])
  if not omitted and a==b and ar==br:direct+=1;continue
  rows.append(dict(filename='game_36680',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=enc(ar),replacement_relocations=enc(br),note='Restore proved weighted interpolation and final channel-state schedule; positive count contract',insert_after='',insert_after_relocations='',omit='true'if omitted else'false'))
 old=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));assert not[x for x in csv.DictReader(io.StringIO(old.decode()))if x['function']==r.FN];s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'guard-additions.csv').write_text(s.getvalue());(r.O/'proposed-guards.csv').write_bytes(old+s.getvalue().encode())
 report=dict(function=r.FN,raw_words=114,retail_words=113,slot_words=113,frame=80,guard_rows=len(rows),replacement_rows=len(rows)-1,aligned_equal_words=direct,insertions=0,omissions=1,omitted_raw_index=101,omitted_word='0x8FA20060',omission_positive_count_proved=True,zero_count_C_return_equivalence_claimed=False,proof_placements=5,placements=placements,effective_controls=controls,source_SHA256=hashlib.sha256((r.O/'selected-source.c').read_bytes()).hexdigest(),scope=proof.__doc__,source_installed=False,matching_credit=0);(r.O/'guard-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k not in('placements','scope')}),flush=True);return report
if __name__=='__main__':main()
