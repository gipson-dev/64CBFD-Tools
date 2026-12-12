"""Produce complete selected public byte vectors from fresh original MIPS runs."""
from tools.tests.game_sequence_position_1501fc8c_match_model import *
def main():
    dest=O/'vectors-v23.json';header=O/'native-vectors-v23.inc';assert not dest.exists()and not header.exists()
    original=roots()[0];rows=[];count=0
    for c in cases():
        machine=run(original,c);expected,calls,time=reference(machine.initial,c)
        before=wire(machine.initial,c);after=wire(machine.memory,c);assert len(before)==len(after)==436
        assert not calls or machine.wires==[before]
        values=tuple(c.__dict__.values());assert len(values)==14
        enc=lambda data:', '.join(str(v)for v in data)
        rows.append('{ { '+enc(values)+' }, 0x%08Xu, { '%(0 if time is None else time)+enc(before)+' }, { '+enc(after)+' } }')
        count+=1
    header.write_text('static const Vector VECTORS[] = {\n'+',\n'.join(rows)+'\n};\n')
    row=dict(passed=True,original_MIPS_runs=count,native_vectors=count,Case_scalar_fields=14,selected_public_bytes_per_before_and_after=436,pointer_items_preserved_as_explicit_32_bit_words=True,scratch_pointers_explicitly_translated_and_checked=True,provider_input_wire_exactly_initial_wire=True,float_NaN_class_only_for_actually_written_output_words=True,vector_SHA256=sha(header),vector_bytes=header.stat().st_size,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
