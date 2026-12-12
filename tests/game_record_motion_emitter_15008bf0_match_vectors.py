"""Freeze exact original-MIPS wires for native typed root and complete-parent tests."""
from tools.tests.game_record_motion_emitter_15008bf0_match_callers import *

def native_wire(data):
    assert len(data)==276;out=bytearray(data)
    swaps=[(16+i,2) for i in (0,2,4,6)]+[(16+i,4) for i in (12,16)]
    swaps += [(92+16+i,2) for i in (0,2,4,6,56,58,68,70)]
    swaps += [(92+16+i,4) for i in (*range(8,56,4),60,64,72,76)]
    swaps += [(204,4)]+[(244+4*i,4) for i in range(6)]
    for p,n in swaps:out[p:p+n]=data[p:p+n][::-1]
    return bytes(out)

def literal(data):return '{'+','.join(str(v) for v in data)+'}'

def main():
    dest=O/'vectors-v35.json';assert not dest.exists()
    for name in ('guest-v32','callers-v33','literal-v34','owner-sdk-v30','objects-v31'):assert json.loads((O/(name+'.json')).read_bytes())['passed'],name
    rows=[];seen=set();counts={'direct':0,'parent':0};original=roots()[0];parent=struct.unpack('>16I',(O/'original-parent-v9.bin').read_bytes())
    corpus=[(c,22,0) for c in cases()]+[(c,selector,1) for c,selector in parent_cases()]
    for c,selector,path in corpus:
        initial=fixture(c,selector)
        m=(Connected(parent,initial,c,original) if path else Machine(original,initial,c)).run()
        expected,calls,packet,wires=reference(initial,c,home=STACK+c.phase-24 if path else None,parent=bool(path),selector=selector)
        actual=[row for row in m.calls if row[0]!=ENTRY]
        assert actual==calls and m.observations==([] if packet is None else [packet]) and m.call_wires==wires and wire(m.memory)==wire(expected) and m.r[2]==1
        active=bool(actual);args=actual[0][1][:2] if active else (0,0);enabled=actual[1][1][1] if active else 0
        header=(path,c.mode,*args,enabled,c.offsetX,c.offsetZ,int(active))
        values=tuple(native_wire(v) for v in (wire(initial),wire(m.memory),*(wires if active else (wire(initial),wire(initial)))))
        key=(header,values)
        if key in seen:continue
        seen.add(key);counts['parent' if path else 'direct']+=1
        rows.append('{'+','.join(literal(part) for part in (header,*values))+'}')
    text='static const struct Vector vectors[]={\n'+',\n'.join(rows)+'\n};\n';p=O/'native-v35-vectors.inc';assert not p.exists();p.write_text(text)
    schema=dict(public_wire_bytes=276,wire_regions=REGIONS,normalization='Only specified scalar endianness; no masks. Private pointers checked as exact source-object relationships.',header=['parent_path','service_mode','signed16_angle_argument_word','F32_radius_argument_word','U8_enabled_argument','offsetX_F32_bits','offsetZ_F32_bits','active'],arrays=['before','after','before_offset_provider','before_descriptor_provider'],actual_original_MIPS_executions=len(corpus),exact_tuple_deduplication=True,typed_input_size=60,typed_descriptor_size=80,source_SHA256=sha(O/'candidate-v26.c'),raw_SHA256=sha(O/'candidate-v26-owner.o'),original_SHA256=sha(O/'original-target.bin'),all_oracle_and_reference_helpers={n:sha(TOOLROOT/n) for n in ('tests/game_record_motion_emitter_15008bf0_match_model.py','tests/game_record_motion_emitter_15008bf0_match_callers.py','tests/game_record_motion_emitter_15008bf0_match_literal.py','experiments/game_record_motion_emitter_15008bf0_match.py')})
    s=O/'native-schema-v35.json';s.write_text(json.dumps(schema,indent=2)+'\n')
    row=dict(passed=True,unique_cases=len(rows),counts=counts,original_MIPS_executions=len(corpus),wire_bytes=276,exact_full_before_after_and_call_wires=True,wire_masks=0,private_output_members_contiguous_and_descriptor_follows_them=True,vector_SHA256=sha(p),schema_SHA256=sha(s),vector_bytes=p.stat().st_size,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
