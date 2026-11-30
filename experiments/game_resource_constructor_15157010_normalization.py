from tools.experiments import game_resource_constructor_15157010_packet as target_packet
"""Two independent saved-register initialization pairs, with exact words."""
import csv, hashlib, io, json, struct
from tools.experiments import game_resource_constructor_15157010_compile as m
O=m.O; R=m.R; B=m.B; FN=m.FN; OWNER='generated_183640'
PAIRS=(71,84)

def derive(words):
    w=words[:]
    assert len(w)==109 and w[0]==0x27BDFFC0
    for i in PAIRS:
        assert w[i:i+2]==[0x02608025,0x00008825],(i,w[i:i+2])
        # OR s0,s3,zero and OR s1,zero,zero have disjoint destinations;
        # neither reads the other destination. No memory or exception effects.
        w[i:i+2]=w[i:i+2][::-1]
    return w

def evaluate(words):
    regs=[('G',n)for n in range(32)];regs[0]=0
    for w in words:
        assert w>>26==0 and w&63==37
        rs,rt,rd=w>>21&31,w>>16&31,w>>11&31
        assert rt==0
        regs[rd]=regs[rs]
    return regs

def main():
    target_packet.prepare()
    raw=m.bound_blob(*m.payload(O/'qualified-owner.o',FN),m.symbol_table)
    truth=list(struct.unpack('>109I',(O/'original-function.bin').read_bytes()))
    assert derive(raw)==truth
    for i in PAIRS:assert evaluate(raw[i:i+2])==evaluate(truth[i:i+2])
    before=(B/'conker/retail_word_patches.us.csv').read_bytes()
    assert before.endswith(b'\n')
    rows=list(csv.DictReader(io.StringIO(before.decode())))
    assert not any(r['function']==FN for r in rows)
    fields=next(csv.reader(io.StringIO(before.decode())));guards=[]
    refs=m.payload(O/'qualified-owner.o',FN)[1]
    for i in [j for start in PAIRS for j in (start,start+1)]:
        assert 4*i not in refs
        row={k:''for k in fields}
        row.update(filename=OWNER,function=FN,offset=f'0x{4*i:03X}',expected=f'0x{raw[i]:08X}',replacement=f'0x{truth[i]:08X}',expected_relocations='-',replacement_relocations='-',note='Normalize independent resource-constructor cursor and index initialization schedule',omit='false')
        guards.append(row)
    out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(guards)
    suffix=out.getvalue().encode();(O/'replay-proposed-guards.csv').write_bytes(before+suffix)
    (O/'guard-rows.json').write_text(json.dumps(guards,indent=2)+'\n')
    controls=[]
    for label,start in [('first-dependent-source',71),('second-dependent-source',84)]:
        bad=raw[:];bad[start+1]=0x02008825
        assert evaluate(bad[start:start+2])!=evaluate(truth[start:start+2])
        try:derive(bad);raise RuntimeError('ineffective '+label)
        except AssertionError:controls.append(label)
    report=dict(raw_words=109,retail_words=109,frame=64,direct_words=105,guards=4,guard_offsets=[4*j for i in PAIRS for j in(i,i+1)],guard_prefix_preserved=True,old_guard_SHA256=hashlib.sha256(before).hexdigest(),guard_suffix_SHA256=hashlib.sha256(suffix).hexdigest(),insertions=0,omissions=0,arbitrary_register_pair_states_equal=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-normalization.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report

if __name__=='__main__':main()
