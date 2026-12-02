"""Pin all compact owner code/bindings and exercise the literal gate controls."""
import hashlib,json,sys
from tools.experiments import game_record_display_list_renderer_151582c8_compile as r
from tools.experiments import game_record_display_list_renderer_151582c8_packet as target_packet
from tools import check_record_display_list_renderer_151582c8_pool as checker
from tools.pad_generated_object import parse_object
sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
 target_packet.prepare()
 raw=r.O/'selected-owner.o';text,functions,refs=parse_object(raw)
 manifest=dict(raw_text_sha256=sha(text),raw_owner_functions={n:dict(value=s['value'],size=s['size'],sha256=sha(text[s['value']:s['value']+s['size']]))for n,s in functions.items()},raw_text_relocations={str(at):[list(v)for v in rows]for at,rows in refs.items()})
 base=functions[r.FN]['value'];manifest['raw_literal_relocations']={str(at):[list(v)for v in rows]for at,rows in refs.items()if any(n=='.rodata'for _,n in rows)}
 mf=r.O/'replay-pool-manifest.json';mf.write_text(json.dumps(manifest,indent=2)+'\n');q=checker.verify(raw,mf);controls=[]
 data=raw.read_bytes();sections,chunk=checker._sections(data);ro=next(s for _,n,s in sections if n=='.rodata');code=next(s for _,n,s in sections if n=='.text');rel=next(s for _,n,s in sections if n=='.rel.text')
 for name,offset in [('literal-'+str(i),ro[4]+4*i+3)for i in range(12)]+[('target-code',code[4]+base+3),('neighbor-code',code[4]+3),('relocation-binding',rel[4]+7)]:
  bad=bytearray(data);bad[offset]^=1;p=r.O/('bad-pool-'+name+'.o');p.write_bytes(bad)
  try:checker.verify(p,mf)
  except(ValueError,KeyError):controls.append(name)
  else:raise AssertionError(('Ineffective literal control',name))
 q.update(effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0);(r.O/'replay-pool-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
