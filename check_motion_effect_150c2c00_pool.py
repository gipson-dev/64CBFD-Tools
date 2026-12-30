#!/usr/bin/env python3
"""Fail closed before binding this compact owner's literal pool to retail data."""
import argparse
import hashlib
import json
from pathlib import Path

if __package__:
    from .pad_generated_object import ELF_HEADER, SECTION_HEADER, parse_object, read_c_string
else:
    from pad_generated_object import ELF_HEADER, SECTION_HEADER, parse_object, read_c_string

NAME='func_150C2C00'

# Literal values and relocation sites are identical across schedules.
DIRECT_SHA256 = 'f8e89e12835462b479ed279995798afdf55068e3991b0afb0e5792d1ed38c56b'
MOTION_XZ_SHA256 = '7a3ccd50d8b269c96a947751eafa04baab45a85b02bdb12401d4e69439051ce0'


def verify(path, *, motion_xz=False, direct=False):
    if direct and motion_xz:
        raise ValueError('Select only one motion schedule')
    path=Path(path);data=path.read_bytes();header=ELF_HEADER.unpack_from(data)
    if header[0][:6]!=b'\x7fELF\x01\x02' or header[1]!=1 or header[2]!=8:
        raise ValueError('Expected a big-endian MIPS ELF32 relocatable object')
    headers=[SECTION_HEADER.unpack_from(data,header[6]+i*header[11]) for i in range(header[12])]
    names=headers[header[13]];strings=data[names[4]:names[4]+names[5]]
    rodata=[h for h in headers if read_c_string(strings,h[0])=='.rodata']
    if len(rodata)!=1 or rodata[0][1]!=1 or rodata[0][2]&1 or not rodata[0][2]&2:
        raise ValueError('Expected one allocated, non-writable literal section')
    manifest=json.loads((Path(__file__).parent/'experiments/game_motion_effect_150c2c00_manifest.json').read_text())
    section=rodata[0];pool=data[section[4]:section[4]+section[5]]
    if len(pool)!=80 or hashlib.sha256(pool).hexdigest()!=manifest['constant_pool_sha256']:
        raise ValueError('Motion literal values/order changed; retail binding rejected')
    text,functions,relocations=parse_object(path)
    if NAME not in functions:raise ValueError('Motion function missing from owner')
    fn=functions[NAME];raw=text[fn['value']:fn['value']+fn['size']]
    expected = MOTION_XZ_SHA256 if motion_xz else manifest['raw_body_sha256']
    if direct:
        expected = DIRECT_SHA256
    if len(raw)!=972 or hashlib.sha256(raw).hexdigest()!=expected:
        raise ValueError('Motion compiler body changed; update qualification first')
    refs={str(at-fn['value']):[list(x) for x in values] for at,values in relocations.items() if fn['value']<=at<fn['value']+fn['size']}
    if refs!=manifest['raw_relocations']:raise ValueError('Motion relocation set changed')
    if any(name=='.rodata' for at,values in relocations.items() if not fn['value']<=at<fn['value']+fn['size'] for kind,name in values):
        raise ValueError('Another function uses this pool; owner binding needs review')
    return dict(function=NAME,body_words=243,literal_bytes=80,pool_sha256=manifest['constant_pool_sha256'],verified=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    schedule = parser.add_mutually_exclusive_group()
    schedule.add_argument('--direct', action='store_true',
                          help='Require the guard-free motion schedule')
    schedule.add_argument('--motion-xz', action='store_true',
                        help='Require the nine-guard planar motion schedule')
    parser.add_argument('object', type=Path)
    args = parser.parse_args()
    try:report=verify(args.object, motion_xz=args.motion_xz, direct=args.direct)
    except (ValueError,OSError) as exc:parser.exit(1,'Motion literal binding check failed: '+str(exc)+'\n')
    print(json.dumps(report))

if __name__=='__main__':main()
