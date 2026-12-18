#!/usr/bin/env python3
"""Fail closed before reusing the radial burst's seven retail float literals."""
import argparse,hashlib,json,struct
from pathlib import Path
if __package__:
    from .pad_generated_object import ELF_HEADER,SECTION_HEADER,parse_object,read_c_string
else:
    from pad_generated_object import ELF_HEADER,SECTION_HEADER,parse_object,read_c_string
NAME='func_1514AB5C'
def verify(path,manifest_path=None):
    path=Path(path);data=path.read_bytes();h=ELF_HEADER.unpack_from(data)
    if h[0][:6]!=b'\x7fELF\x01\x02'or h[1]!=1 or h[2]!=8:raise ValueError('Expected big-endian MIPS ELF32 relocatable object')
    hs=[SECTION_HEADER.unpack_from(data,h[6]+i*h[11])for i in range(h[12])];sh=hs[h[13]];strings=data[sh[4]:sh[4]+sh[5]]
    pools=[s for s in hs if read_c_string(strings,s[0])=='.rodata']
    if len(pools)!=1:raise ValueError('Expected one literal section')
    s=pools[0]
    if s[1]!=1 or s[2]&1 or not s[2]&2:raise ValueError('Literal section must be allocated and non-writable')
    manifest=json.loads((Path(manifest_path)if manifest_path else Path(__file__).parent/'experiments/game_radial_burst_1514ab5c_pool_manifest.json').read_bytes())
    pool=data[s[4]:s[4]+s[5]]
    if len(pool)!=112 or hashlib.sha256(pool).hexdigest()!=manifest['pool_sha256']:raise ValueError('Radial burst literal values/order/alignment changed')
    text,fns,rs=parse_object(path);identities={n:dict(body_sha256=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),size=f['size'],relocations={str(a-f['value']):[list(x)for x in v]for a,v in rs.items()if f['value']<=a<f['value']+f['size']})for n,f in fns.items()}
    if identities!=manifest['raw_identities']:raise ValueError('Complete radial burst owner body or bindings changed; requalify before binding')
    # Only the first seven floats use the radial burst anchor. The next nine spray floats and
    # ten payload floats bind individually through the effect payload ledger entries.
    owners = {NAME: 14, 'func_1514B034': 18, 'func_1514B8E4': 20}
    for symbol, count in owners.items():
        fn = fns[symbol]
        start = fn['value']
        for address, entries in rs.items():
            if start <= address < start + fn['size']:
                count -= sum(target == '.rodata' for _, target in entries)
        if count:
            raise ValueError(f'Unexpected literal references in {symbol}')
    if sum(target == '.rodata' for entries in rs.values() for _, target in entries) != 52:
        raise ValueError('Unexpected literal pool owner')
    return dict(verified=True, function=NAME, body_words=144, literal_bytes=28,
                effect_literal_bytes=40, spray_literal_bytes=36, checked_pool_bytes=112,
                unchanged_owner_functions=len(identities), neighbor_functions=len(identities)-1,
                pool_sha256=manifest['pool_sha256'])
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('object',type=Path);a=p.parse_args()
    try:report=verify(a.object)
    except(ValueError,OSError,KeyError,struct.error)as e:p.exit(1,'Radial burst literal binding rejected: '+str(e)+'\n')
    print(json.dumps(report))
if __name__=='__main__':main()
