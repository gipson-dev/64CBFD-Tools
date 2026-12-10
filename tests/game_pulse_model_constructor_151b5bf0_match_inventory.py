"""Inventory the complete original callers/providers before choosing the root API."""
from tools.experiments.game_pulse_model_constructor_151b5bf0_match import *
import bisect

ENTRY = 0x151B5BF0
DELTA = 0x15000000 - 0x2D4B0


def main():
    dest, folder = O/'inventory-v7.json', O/'inventory-v7'
    assert not dest.exists() and not folder.exists()
    folder.mkdir()
    rom = (C/'conker.us.bin').read_bytes()
    pins = json.loads((B/'fingerprints.json').read_bytes())['inputs']
    assert hashlib.sha256(rom).hexdigest() == pins['conker/conker.us.bin']
    rows = list(csv.DictReader((B/'conker/retail_layout.us.txt').open()))
    known = {row['function'] for row in rows}
    for row in csv.DictReader((B/'conker/progress.csv').open()):
        if row['function'] == 'function' and row['offset'] == 'offset':
            continue
        if row['function'] not in known:
            start = int(row['offset'])
            rows.append(dict(section=row['section'], filename=row['filename'], function=row['function'],
                             address=hex(start), end=hex(start+int(row['length']))))
            known.add(row['function'])
    byname = {row['function']: row for row in rows}
    byaddress = {int(row['address'], 0): row for row in rows}
    elf = (B/'conker/build/conker.us.elf').read_bytes()
    captures = {}

    def capture(name):
        if name in captures:
            return captures[name]
        row = byname[name]
        start, end = int(row['address'], 0), int(row['end'], 0)
        delta = DELTA if row['section'] == 'game' else 0x10000000
        blob = rom[start-delta:end-delta]
        (folder/(name+'.bin')).write_bytes(blob)
        at = elf_slot_offset(elf, start, len(blob))
        words = struct.unpack('>'+str(len(blob)//4)+'I', blob)
        result = dict(owner=row['filename'], address=hex(start), ROM=hex(start-delta),
                      words=len(words), SHA256=hashlib.sha256(blob).hexdigest(),
                      current_complete_ELF_slot_equals_original=elf[at:at+len(blob)] == blob,
                      direct_calls=[dict(index=i, target=hex(((start+4*i+4)&0xF0000000)|((word&0x3FFFFFF)<<2)))
                                    for i, word in enumerate(words) if word>>26 == 3])
        captures[name] = result
        return result

    root = capture(FN)
    assert (folder/(FN+'.bin')).read_bytes() == (O/'original-target.bin').read_bytes()
    arities = {int(call['target'],0):None for call in root['direct_calls']}
    assert len(root['direct_calls']) == 2
    assert {int(row['target'], 0) for row in root['direct_calls']} == set(arities)
    providers = {byaddress[address]['function']: dict(capture(byaddress[address]['function']), root_call_arity=arity)
                 for address, arity in arities.items()}
    ranges = sorted(((int(row['address'], 0)-(DELTA if row['section']=='game' else 0x10000000),
                      int(row['end'], 0)-(DELTA if row['section']=='game' else 0x10000000), row)
                     for row in rows if row['section'] in ('game', 'init')),
                    key=lambda item: (item[0], item[1], item[2]['function']))
    starts = [start for start, end, row in ranges]
    needle = struct.pack('>I', 0x0C000000|((ENTRY>>2)&0x3FFFFFF))
    pointer = struct.pack('>I', ENTRY)
    callers, outside, literals = [], [], []
    for at in range(0, len(rom)-3, 4):
        if rom[at:at+4] == pointer:
            literals.append(hex(at))
        if rom[at:at+4] != needle:
            continue
        index = bisect.bisect_right(starts, at)-1
        if index < 0 or not ranges[index][0] <= at < ranges[index][1]:
            outside.append(hex(at))
            continue
        start, end, row = ranges[index]
        callers.append(dict(function=row['function'], call_VA=hex(int(row['address'],0)+at-start),
                            call_ROM=hex(at), call_index=(at-start)//4, **capture(row['function'])))
    globals = {}
    for name in ('D_800AA430',):
        address = SYMBOLS[name]
        at = elf_slot_offset(elf, address, 4)
        blob = elf[at:at+4]
        (folder/(name+'.bin')).write_bytes(blob)
        globals[name] = dict(address=hex(address), bits=blob.hex(), initial_f32=struct.unpack('>f', blob)[0],
                             allocated_backing_observed=True)
    checksum_start,checksum_end=0x15002fb4,0x1500310c
    checksum_blob=rom[checksum_start-DELTA:checksum_end-DELTA]
    assert len(checksum_blob)==344
    checksum_at=elf_slot_offset(elf,checksum_start,len(checksum_blob))
    current_checksum_blob=elf[checksum_at:checksum_at+len(checksum_blob)]
    checksum_values={}
    for name,blob in (('retail',checksum_blob),('current',current_checksum_blob)):
        (folder/('checksum-'+name+'.bin')).write_bytes(blob)
        value=0
        for word in struct.unpack('>86I',blob):value=((value+word)<<1)&0xffffffff
        checksum_values[name]=dict(words=86,SHA256=hashlib.sha256(blob).hexdigest(),result=hex(value),passes_retail_test=value==0x80d2d760)
    checksum_owner=capture('func_15002FB4')
    assert len((folder/'func_15002FB4.bin').read_bytes())==344
    report = dict(passed=True, function=FN, root=root, original_providers=providers,
                  checksum_interval=checksum_values,checksum_owner=checksum_owner,
                  actual_direct_callers=callers, unowned_literal_JALs=outside,
                  exact_word_pointer_literals=literals, computed_callers_not_excluded=True,
                  live_float_globals=globals,
                  root_API_call_arities_and_state_control_still_require_focused_proof=True,
                  source_installed=False, matching_credit=0, goal_status='active')
    dest.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ('actual_direct_callers', 'root', 'original_providers')}
                     | dict(callers=[dict(function=row['function'], words=row['words'], site=row['call_VA']) for row in callers],
                            providers={name: dict(words=row['words'], current_retail_exact=row['current_complete_ELF_slot_equals_original'])
                                       for name, row in providers.items()})), flush=True)


if __name__ == '__main__':
    main()
