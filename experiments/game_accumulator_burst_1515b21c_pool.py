"""Verify the exact new pool, its complete owner, and effective drift rejection."""
import hashlib,json
from tools.experiments import game_accumulator_burst_1515b21c_compile as r
from tools.experiments import game_accumulator_burst_1515b21c_packet as target_packet
from tools import check_accumulator_burst_1515b21c_pool as checker
from tools.pad_generated_object import parse_object
sha=lambda b:hashlib.sha256(b).hexdigest()
def neighbor_audit():
 from tools.experiments.game_actor_classifier_candidates import sections
 before=r.O/'baseline-recipe-owner.o';raw=r.O/'selected-owner.o'
 assert r.same_functions(before,raw,{r.FN,'func_1515B674'})==10
 a,ar=r.payload(before,'func_1515B674');b,br=r.payload(raw,'func_1515B674');assert ar==br
 aa=bytearray(a);changes=[];old=sections(before)['.rodata'][1];new=sections(raw)['.rodata'][1]
 assert new[32:]==old and len(new)==64
 for i in range(0,len(a),4):
  x,y=int.from_bytes(a[i:i+4],'big'),int.from_bytes(b[i:i+4],'big')
  if x!=y:
   assert ar[i]==[('R_MIPS_LO16','.rodata')] and x>>16==y>>16 and (y&65535)==(x&65535)+32
   assert old[x&65535:(x&65535)+4]==new[y&65535:(y&65535)+4]
   aa[i:i+4]=b[i:i+4];changes.append(i//4)
 assert bytes(aa)==b and changes==[21,27,36,93,101]
 return changes

def main():
 target_packet.prepare()
 raw=r.O/'selected-owner.o';text,functions,refs=parse_object(raw)
 assert len(functions)==12; neighbor_audit()
 manifest=dict(raw_text_sha256=sha(text),raw_owner_functions={n:dict(value=s['value'],size=s['size'],sha256=sha(text[s['value']:s['value']+s['size']]))for n,s in functions.items()},raw_text_relocations={str(at):[list(v)for v in rows]for at,rows in refs.items()})
 base=functions[r.FN]['value'];manifest['raw_literal_relocations']={str(at):[list(v)for v in rows]for at,rows in refs.items()if any(n=='.rodata'for _,n in rows)}
 assert all(any(s['value']<=int(at)<s['value']+s['size']for n,s in functions.items()if n in(r.FN,'func_1515B674'))for at in manifest['raw_literal_relocations'])
 mf=r.O/'replay-pool-manifest.json';mf.write_text(json.dumps(manifest,indent=2)+'\n');q=checker.verify(raw,mf);controls=[]
 data=raw.read_bytes();sections,chunk=checker._sections(data);ro=next(s for _,n,s in sections if n=='.rodata');code=next(s for _,n,s in sections if n=='.text');rel=next(s for _,n,s in sections if n=='.rel.text')
 for name,offset in [('literal-or-padding-'+str(i),ro[4]+4*i+3)for i in range(16)]+[('target-code',code[4]+base+3),('neighbor-code',code[4]+3),('relocation-binding',rel[4]+7)]:
  bad=bytearray(data);bad[offset]^=1;p=r.O/('replay-bad-pool-'+name+'.o');p.write_bytes(bad)
  try:checker.verify(p,mf)
  except(ValueError,KeyError):controls.append(name)
  else:raise AssertionError(('Ineffective literal gate control',name))
 assert r.normalized_pools(r.O/'baseline-recipe-owner.o')['.rodata'] is not None
 q.update(effective_controls=controls,new_literal_prefix_bytes=32,all10_unaffected_raw_functions_and_bindings_unchanged=True,prior_burst_five_LO_addends_rebased_with_equal_literal_values=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-pool-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
