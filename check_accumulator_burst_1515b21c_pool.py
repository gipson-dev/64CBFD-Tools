"""Reject changed accumulator burst owner code or literals before discarding its pool."""
import argparse,hashlib,json
from pathlib import Path
try:
 from tools.check_rate_driven_emitter_150e9e34_pool import _sections
 from tools.pad_generated_object import parse_object
except ModuleNotFoundError:
 from check_rate_driven_emitter_150e9e34_pool import _sections
 from pad_generated_object import parse_object
NAME='func_1515B21C'
MANIFEST='game_accumulator_burst_1515b21c_manifest.json'
LITERALS=bytes.fromhex('3F99999A3F5555553D75C28F3D8F5C293E19999A3DCCCCCD447B40003A83126F44C560003C23D70A3A83126F43F4800043968000000000000000000000000000')
def verify(path,manifest=None):
 path=Path(path);data=path.read_bytes();ss,chunk=_sections(data)
 pools=[(i,s)for i,n,s in ss if n=='.rodata']
 if len(pools)!=1:raise ValueError('Expected exactly one literal pool')
 index,pool=pools[0]
 if pool[1:3]!=(1,2)or pool[5]!=64 or chunk(pool[4],pool[5])!=LITERALS:raise ValueError('Literal bits, order, flags or extent changed')
 if any(s[1]in(4,9)and s[7]==index and s[5]for _,_,s in ss):raise ValueError('Literal pool owns relocations')
 if any(s[2]&2 and s[5]and n not in('.text','.rodata','.reginfo')for _,n,s in ss):raise ValueError('Unexpected allocated owner data')
 m=json.loads(Path(manifest or Path(__file__).parent/'experiments'/MANIFEST).read_bytes())
 # The archived experiment pins the earlier descriptor store order. Production
 # moves field0C ahead of field04, leaving all offsets and relocations intact.
 if manifest is None:
  m['raw_text_sha256']='ef0da2266fee6587f1932c88df1d85b2cfd14861486a023e796677a468389120'
  m['raw_owner_functions'][NAME]['sha256']='309b74caf688fce2ed54ad7f8c7a6c1fb4ab19d43ce71287211d5736816160f5'
 text,functions,refs=parse_object(path)
 if set(functions)!=set(m['raw_owner_functions']):raise ValueError('Owner function set changed')
 if hashlib.sha256(text).hexdigest()!=m['raw_text_sha256']:raise ValueError('Complete owner text changed')
 for name,want in m['raw_owner_functions'].items():
  f=functions[name];start,size=f['value'],f['size']
  if(start,size)!=(want['value'],want['size'])or hashlib.sha256(text[start:start+size]).hexdigest()!=want['sha256']:raise ValueError('Owner extent or body changed: '+name)
 actual={str(at):[list(v)for v in rows]for at,rows in refs.items()}
 if actual!=m['raw_text_relocations']:raise ValueError('Owner relocations or addends changed')
 pool_refs={str(at):[list(v)for v in rows]for at,rows in refs.items()if any(n=='.rodata'for _,n in rows)}
 if pool_refs!=m['raw_literal_relocations']or len(pool_refs)!=26:raise ValueError('Literal reference ownership changed')
 return dict(function=NAME,verified=True,complete_owner_functions=len(functions),body_words=246,literal_bytes=52,discarded_alignment_bytes=12,literal_relocation_sites=26,retail_literal_begin='0x800A6438',retail_literal_end='0x800A646C')

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('object',type=Path);p.add_argument('--manifest',type=Path);a=p.parse_args()
 try:q=verify(a.object,a.manifest)
 except(ValueError,OSError)as e:p.exit(1,'Accumulator burst literal gate rejected: '+str(e)+'\n')
 print(json.dumps(q));return q
if __name__=='__main__':main()
