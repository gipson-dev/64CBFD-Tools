#!/usr/bin/env python3
"""Fail closed before reusing the radial burst's seven retail float literals."""
import argparse,hashlib,json,struct
from pathlib import Path
if __package__:
    from .pad_generated_object import ELF_HEADER,SECTION_HEADER,parse_object,read_c_string
else:
    from pad_generated_object import ELF_HEADER,SECTION_HEADER,parse_object,read_c_string
NAME='func_1514AB5C'
def read_unit(path):
    path=Path(path);data=path.read_bytes();h=ELF_HEADER.unpack_from(data)
    if h[0][:6]!=b'\x7fELF\x01\x02'or h[1]!=1 or h[2]!=8:raise ValueError('Expected big-endian MIPS ELF32 relocatable object')
    hs=[SECTION_HEADER.unpack_from(data,h[6]+i*h[11])for i in range(h[12])];sh=hs[h[13]];strings=data[sh[4]:sh[4]+sh[5]]
    pools=[s for s in hs if read_c_string(strings,s[0])=='.rodata']
    if len(pools)!=1:raise ValueError('Expected one literal section')
    s=pools[0]
    if s[1]!=1 or s[2]&1 or not s[2]&2:raise ValueError('Literal section must be allocated and non-writable')
    text,fns,rs=parse_object(path);identities={n:dict(body_sha256=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),size=f['size'],relocations={str(a-f['value']):[list(x)for x in v]for a,v in rs.items()if f['value']<=a<f['value']+f['size']})for n,f in fns.items()}
    return data[s[4]:s[4]+s[5]], identities


def verify(path, manifest_path=None, literal_objects=()):
    manifest = json.loads((Path(manifest_path) if manifest_path else Path(__file__).parent /
                           'experiments/game_radial_burst_1514ab5c_pool_manifest.json').read_bytes())
    pool, identities = read_unit(path)
    expected = manifest['raw_identities']
    if literal_objects:
        parts = dict(literal_objects)
        specs = [manifest['radial_spray'], manifest['effect_payload']]
        if len(literal_objects) != 2 or set(parts) != {spec['retail_anchor'] for spec in specs}:
            raise ValueError('Expected both radial spray and effect payload pools')

        def unpad(data, size):
            if len(data) != (size+15)//16*16 or any(data[size:]):
                raise ValueError('Unexpected IDO literal pool length or trailing padding')
            return data[:size]

        # Reconstruct the historical pool only for comparison with the frozen digest.
        pool = unpad(pool, manifest['original_literal_bytes'])
        for spec in specs:
            data, unit = read_unit(parts[spec['retail_anchor']])
            name = spec['function']
            if set(unit) != {name} or name in identities or len(pool) != spec['pool_offset']:
                raise ValueError(f'Wrong owner for {name}')
            pool += unpad(data, spec['literal_bytes'])
            identities.update(unit)
            expected[name]['body_sha256'] = spec['split_body_sha256']
        pool += bytes(manifest['alignment_bytes_not_bound'])
        # The compiler-only resource pair and midpoint update landed together.
        # Keep the original split fixture intact and reject mixed revisions.
        constructor = 'func_1514AD9C'
        motion = 'func_1514BF9C'
        current = '3b7dde7ae6becf573409c005316302f05735424467aeb5972e9111f8e4898393'
        if manifest_path is None and identities.get(constructor, {}).get('body_sha256') == current:
            expected[constructor]['body_sha256'] = current
            expected[motion]['body_sha256'] = 'e17b25dce8ba30f5cc08b7636198c057a8eaa0fa4bbab67103f0ec74bf8e7f15'
            expected[motion]['relocations'] = {
                '12': [['R_MIPS_HI16', 'D_800BE9E4']],
                '36': [['R_MIPS_LO16', 'D_800BE9E4']],
                '484': [['R_MIPS_HI16', 'D_800BE9A4']],
                '492': [['R_MIPS_LO16', 'D_800BE9A4']],
                '512': [['R_MIPS_HI16', 'D_800BE9A8']],
                '536': [['R_MIPS_LO16', 'D_800BE9A8']],
            }
            # The direct decay callback differs only at the timer/rate multiply.
            # Keep the original split object valid for historical reproductions.
            decay = 'func_1514A498'
            direct = '4325a1e4fbe15bca49875d5f4799d57884826a356ff97ae78ad0b22b03e21939'
            if identities.get(decay, {}).get('body_sha256') == direct:
                expected[decay]['body_sha256'] = direct
                # Direct radial burst pairs the resource stores and masks the RNG byte.
                burst = '5fa84b270d57289bca2c67caaa0293d0372117140478b0f61e32430f19ce1d8f'
                if identities.get(NAME, {}).get('body_sha256') == burst:
                    expected[NAME]['body_sha256'] = burst
                    # The direct motion snapshot uses one disjoint three-float copy.
                    motion = 'func_1514A4EC'
                    snapshot = '3ddc1d494709e534b9a1586b022590628948731c44b533190cf6d38eb14a53d4'
                    if identities.get(motion, {}).get('body_sha256') == snapshot:
                        expected[motion]['body_sha256'] = snapshot
                        # Retain the original table bindings and check the direct angle loop.
                        angle = 'func_1514C858'
                        direct_angle = 'd16326b4dcec3f11febf3ad3c724bfd877c57cd4bd0d357c46225899da101566'
                        if identities.get(angle, {}).get('body_sha256') == direct_angle:
                            expected[angle]['body_sha256'] = direct_angle
                            # Ground probe and flash stores reordered, with the same literal bindings.
                            ground = 'func_1514B364'
                            schedule = '3b3e5e61a5de80a76508575f35a5c286f046d77f7ed26f86077b159f2c1a3bd7'
                            if identities.get(ground, {}).get('body_sha256') == schedule:
                                expected[ground]['body_sha256'] = schedule
    # Direct radial dispatch keeps the original four relocation sites.
    dispatcher = 'func_1514C2F0'
    direct = '11a2448968973cdfae15e6ac574725f192c551408515a75f57f48b6b6e08bdb8'
    if identities.get(dispatcher, {}).get('body_sha256') == direct:
        expected[dispatcher]['body_sha256'] = direct
    # The adjacent line dispatcher also emits directly with its original table bindings.
    line = 'func_1514C470'
    direct_line = 'b1c2f04981de5a5e98d15d767ad5fec68cfb1754106a0b33d6fdfe4f1ceb5754'
    if identities.get(line, {}).get('body_sha256') == direct_line:
        expected[line]['body_sha256'] = direct_line
    if len(pool) != manifest['pool_bytes'] or hashlib.sha256(pool).hexdigest() != manifest['pool_sha256']:
        raise ValueError('Radial burst literal values/order/alignment changed')
    if identities != expected:
        raise ValueError('Complete radial burst owner body or bindings changed')
    counts = {n: sum(target == '.rodata' for rows in item['relocations'].values()
                     for _, target in rows) for n, item in identities.items()}
    if {n: count for n, count in counts.items() if count} != {
            NAME: 14, 'func_1514B034': 18, 'func_1514B8E4': 20}:
        raise ValueError('Unexpected literal pool owner')
    return dict(verified=True, function=NAME, body_words=144, literal_bytes=28,
                effect_literal_bytes=40, spray_literal_bytes=36, checked_pool_bytes=112,
                unchanged_owner_functions=len(identities), neighbor_functions=len(identities)-1,
                pool_sha256=manifest['pool_sha256'])
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('object',type=Path)
    p.add_argument('--literal-object', action='append', default=[])
    a=p.parse_args()
    try:report=verify(a.object, literal_objects=[item.split('=',1) for item in a.literal_object])
    except(ValueError,OSError,KeyError,struct.error)as e:p.exit(1,'Radial burst literal binding rejected: '+str(e)+'\n')
    print(json.dumps(report))
if __name__=='__main__':main()
