"""Verify the exact new pool, its complete owner, and effective drift rejection."""
import hashlib,json
from tools.experiments import game_ten_effect_burst_1515b674_compile as r
from tools.experiments import game_ten_effect_burst_1515b674_packet as target_packet
from tools import check_ten_effect_burst_1515b674_pool as checker
from tools.pad_generated_object import parse_object
sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
 target_packet.prepare()
 raw=r.O/'selected-owner.o';text,functions,refs=parse_object(raw)
 assert len(functions)==12 and r.same_functions(r.O/'baseline-recipe-owner.o',raw,{r.FN})==11
 manifest=dict(raw_text_sha256=sha(text),raw_owner_functions={n:dict(value=s['value'],size=s['size'],sha256=sha(text[s['value']:s['value']+s['size']]))for n,s in functions.items()},raw_text_relocations={str(at):[list(v)for v in rows]for at,rows in refs.items()})
 base=functions[r.FN]['value'];manifest['raw_literal_relocations']={str(at):[list(v)for v in rows]for at,rows in refs.items()if any(n=='.rodata'for _,n in rows)}
 assert all(base<=int(at)<base+784 for at in manifest['raw_literal_relocations'])
 mf=r.O/'replay-pool-manifest.json';mf.write_text(json.dumps(manifest,indent=2)+'\n');q=checker.verify(raw,mf);controls=[]
 data=raw.read_bytes();sections,chunk=checker._sections(data);ro=next(s for _,n,s in sections if n=='.rodata');code=next(s for _,n,s in sections if n=='.text');rel=next(s for _,n,s in sections if n=='.rel.text')
 for name,offset in [('literal-or-padding-'+str(i),ro[4]+4*i+3)for i in range(8)]+[('target-code',code[4]+base+3),('neighbor-code',code[4]+3),('relocation-binding',rel[4]+7)]:
  bad=bytearray(data);bad[offset]^=1;p=r.O/('replay-bad-pool-'+name+'.o');p.write_bytes(bad)
  try:checker.verify(p,mf)
  except(ValueError,KeyError):controls.append(name)
  else:raise AssertionError(('Ineffective literal gate control',name))
 assert r.normalized_pools(r.O/'baseline-recipe-owner.o')=={'.rodata':None,'.data':None},r.normalized_pools(r.O/'baseline-recipe-owner.o')
 q.update(effective_controls=controls,first_new_owner_literal_payload=True,all11_prior_raw_functions_and_bindings_unchanged=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-pool-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
