#!/usr/bin/env python3
"""Reject changed interpreter bodies or switch targets before retail binding."""
import argparse,hashlib,json,struct
from pathlib import Path
if __package__:
    from .pad_generated_object import ELF_HEADER,SECTION_HEADER,SYMBOL,RELOCATION,parse_object,read_c_string
else:
    from pad_generated_object import ELF_HEADER,SECTION_HEADER,SYMBOL,RELOCATION,parse_object,read_c_string
NAME='func_15040A78'

def verify(path,manifest_path=None):
    path=Path(path);data=path.read_bytes();h=ELF_HEADER.unpack_from(data)
    if h[0][:6]!=b'\x7fELF\x01\x02'or h[1]!=1 or h[2]!=8:raise ValueError('Expected big-endian MIPS ELF32 relocatable object')
    hs=[SECTION_HEADER.unpack_from(data,h[6]+i*h[11])for i in range(h[12])];sh=hs[h[13]];strings=data[sh[4]:sh[4]+sh[5]]
    named={read_c_string(strings,s[0]):(i,s)for i,s in enumerate(hs)}
    if '.rodata'not in named:raise ValueError('Missing interpreter switch section')
    index,s=named['.rodata']
    if s[1]!=1 or s[2]&1 or not s[2]&2:raise ValueError('Switch section must be allocated and non-writable')
    manifest=json.loads((Path(manifest_path)if manifest_path else Path(__file__).parent/'experiments/game_display_list_interpreter_15040a78_pool_manifest.json').read_bytes())
    text,fs,rs=parse_object(path)
    identities={n:dict(size=f['size'],body_SHA256=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),relocations={str(a-f['value']):[list(x)for x in rr]for a,rr in rs.items()if f['value']<=a<f['value']+f['size']})for n,f in fs.items()}
    if identities!=manifest['raw_owner_identities']:raise ValueError('Interpreter owner body or bindings changed; requalify before binding')
    raw=bytearray(data[s[4]:s[4]+s[5]]);symtab=named['.symtab'][1]
    symbols=[SYMBOL.unpack_from(data,at)for at in range(symtab[4],symtab[4]+symtab[5],symtab[9]or SYMBOL.size)]
    bindings=[]
    for rh in hs:
        if rh[1]!=9 or rh[7]!=index:continue
        for at in range(rh[4],rh[4]+rh[5],rh[9]or RELOCATION.size):
            location,info=RELOCATION.unpack_from(data,at);sym=symbols[info>>8]
            if info&255!=2 or sym[5]!=named['.text'][0]:raise ValueError('Unsupported switch relocation')
            value=struct.unpack_from('>I',raw,location)[0]+sym[1]
            owners=[(n,value-f['value'])for n,f in fs.items()if f['value']<=value<f['value']+f['size']]
            if len(owners)!=1:raise ValueError('Unowned switch target')
            bindings.append([location,*owners[0]]);struct.pack_into('>I',raw,location,0)
    if len(raw)!=32 or hashlib.sha256(raw).hexdigest()!=manifest['pool_normalized_SHA256']or sorted(bindings)!=manifest['pool_bindings']:raise ValueError('Interpreter switch order, targets or alignment changed')
    fn=fs[NAME]
    if any(n=='.rodata'for at,rr in rs.items()if not fn['value']<=at<fn['value']+fn['size']for _,n in rr):raise ValueError('Another function uses this switch pool')
    return dict(verified=True,function=NAME,body_words=148,frame=184,checked_pool_bytes=32,retained_switch_bytes=24,checked_switch_targets=6,unchanged_owner_functions=65)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('object',type=Path);a=p.parse_args()
    try:report=verify(a.object)
    except(ValueError,OSError,KeyError,IndexError,struct.error)as e:p.exit(1,'Interpreter switch binding rejected: '+str(e)+'\n')
    print(json.dumps(report))
if __name__=='__main__':main()
