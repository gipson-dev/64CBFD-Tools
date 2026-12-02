"""Check both whole-owner padders against an independent original ASM body."""
import csv,hashlib,io,json,re,subprocess
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_compile as r
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_packet as target_packet
from tools import pad_generated_object as pg
from tools import pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
 label="replay-"+label
 p=r.O/(label+'.s');obj=p.with_suffix('.o');p.write_text(text)
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
 target_packet.prepare()
 assembly=r.O/'replay-original-owner.s';assembly.write_bytes((r.O/'extra-inputs/conker/asm/DDB60.s').read_bytes())
 original=re.search(r'(glabel func_150B0A60\s+.*?endlabel func_150B0A60)',assembly.read_text(),re.S)[1]
 originalobj=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type func_150B0A60,@function\n'+original+'\n.size func_150B0A60,.-func_150B0A60\n','original-target')
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};a,b=r.payload(originalobj,r.FN);assert structpack(r.bound_blob(a,b,syms))==(r.O/'original-func_150B0A60.bin').read_bytes()
 raw=r.O/'selected-owner.o';assert r.same_functions(r.O/'baseline-recipe-owner.o',raw,{r.FN})==5 and r.normalized_pools(r.O/'baseline-recipe-owner.o')==r.normalized_pools(raw)
 proof=json.loads((r.O/'replay-guard-proof.json').read_bytes());assert proof['normalization_proved']and proof['guard_rows']==5
 old=r.B/'conker/retail_word_patches.us.csv';guards=r.O/'replay-proposed-guards.csv'
 def emit(kind,manifest=guards,override=None):
  if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,r.B/'conker/retail_layout.us.txt','generated_DDB60',word_patches_path=manifest,function_objects=override),assembly)
  return pg.emit_padded_assembly(raw,assembly,filename='generated_DDB60',word_patches_path=manifest,function_objects=override)
 outputs=[]
 for kind in('generic','generated'):
  obj=assemble(emit(kind),'selected-'+kind+'-owner');independent=assemble(emit(kind,old,{r.FN:originalobj}),'independent-original-'+kind+'-owner')
  assert obj.read_bytes()==independent.read_bytes()and r.payload(obj,r.FN)==r.payload(originalobj,r.FN)
  assert r.same_functions(r.O/'before-owner.o',obj,{r.FN})==5 and r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(obj)
  outputs.append(obj)
 assert outputs[0].read_bytes()==outputs[1].read_bytes()
 prior=old.read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())));rows=list(csv.DictReader(io.StringIO(guards.read_bytes()[len(prior):].decode()),fieldnames=fields));assert len(rows)==5 and all(not x['insert_after']and x['omit']=='false'for x in rows)
 rows[0]['expected']=hex(int(rows[0]['expected'],0)^1);s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(rows);stale=r.O/'stale-expected-guards.csv';stale.write_bytes(prior+s.getvalue().encode());controls=[]
 for kind in('generic','generated'):
  try:emit(kind,stale)
  except ValueError:controls.append(kind+'-stale-expected-word')
  else:raise AssertionError(kind)
 q=dict(function=r.FN,raw_body_words=117,retail_body_words=117,retail_slot_words=117,alignment_words=0,raw_frame=32,retail_frame=32,direct_words=112,guard_rows=5,insertions=0,omissions=0,both_complete_padders_equal=True,independent_original_substitution_whole_owner_every_byte_equal=True,raw_and_padded_neighbors=5,literal_pools_unchanged=True,negative_controls=controls,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(outputs[0]),proposed_guard_SHA256=sha(guards),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
def structpack(words):
 import struct
 return struct.pack('>%dI'%len(words),*words)
