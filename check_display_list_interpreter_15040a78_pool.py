#!/usr/bin/env python3
"""Reject changed interpreter bodies or switch targets before retail binding."""
import argparse,hashlib,json,struct
from pathlib import Path
if __package__:
    from .pad_generated_object import ELF_HEADER,SECTION_HEADER,SYMBOL,RELOCATION,parse_object,read_c_string
else:
    from pad_generated_object import ELF_HEADER,SECTION_HEADER,SYMBOL,RELOCATION,parse_object,read_c_string
NAME='func_15040A78'

def verify(path,manifest_path=None, *, with_validator=False):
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
    # Retain the original interpreter contract for standalone historical checks.
    # The combined owner has six interpreter targets followed by 77 validator
    # targets. The latter gain a delay slot after compact offset 0x270.
    expected = manifest['raw_owner_identities'].copy()
    expected_bindings = list(manifest['pool_bindings'])
    pool_size = 32
    normalized = manifest['pool_normalized_SHA256']
    owners_allowed = {NAME}
    if with_validator:
        validator = manifest['validator']
        symbol = 'func_150403C8'
        expected[symbol] = validator['identity']
        owners_allowed.add(symbol)
        offsets = validator['retail_offsets']
        if len(offsets) != 77:
            raise ValueError('Expected 77 validator targets')
        for slot, offset in enumerate(offsets):
            if offset % 4 or not 0 <= offset < 868 or offset == 0x274:
                raise ValueError('Invalid validator switch target')
            compact = offset - 4 if offset > 0x274 else offset
            expected_bindings.append([24 + slot * 4, symbol, compact])
        pool_size = 336
        normalized = hashlib.sha256(bytes(pool_size)).hexdigest()
    if identities!=expected:raise ValueError('Interpreter owner body or bindings changed; requalify before binding')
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
    if (len(raw) != pool_size or hashlib.sha256(raw).hexdigest() != normalized
            or sorted(bindings) != expected_bindings):
        raise ValueError('Switch order, targets or alignment changed')
    for at, relocs in rs.items():
        if any(n == '.rodata' for _, n in relocs):
            if not any(fs[n]['value'] <= at < fs[n]['value'] + fs[n]['size']
                       for n in owners_allowed):
                raise ValueError('Another function uses this switch pool')
    return dict(verified=True, function=NAME, body_words=148, frame=184,
                checked_pool_bytes=pool_size, retained_switch_bytes=len(bindings)*4,
                checked_switch_targets=len(bindings),
                unchanged_owner_functions=len(fs)-int(with_validator))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('object',type=Path);p.add_argument('--with-validator', action='store_true');a=p.parse_args()
    try:report=verify(a.object,with_validator=a.with_validator)
    except(ValueError,OSError,KeyError,IndexError,struct.error)as e:p.exit(1,'Interpreter switch binding rejected: '+str(e)+'\n')
    print(json.dumps(report))
if __name__=='__main__':main()
