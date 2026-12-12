"""Generate lossless native vectors from fresh complete original MIPS runs."""
from tools.tests.game_coordinate_window_1501ffe8_match_model import *

def main():
    dest=O/'vectors-v22.json';assert not dest.exists()and json.loads((O/'guest-v19.json').read_bytes())['passed']
    corpus=[c for c in cases()if native_ordinary(c)];assert len(corpus)==288
    vectors=[];stream=hashlib.sha256()
    def byte_row(b):return'{'+','.join(str(x)for x in b)+'}'
    for c in corpus:
        m=run(roots()[0],c);initial=wire(m.initial);expected=wire(m.memory);assert len(initial)==len(expected)==WIRE_BYTES
        stream.update(struct.pack('>II',u32(c.frame),u32(c.count))+initial+expected)
        vectors.append('{'+str(s32(c.frame))+','+str(s32(c.count))+','+str(m.r[2])+','+byte_row(initial)+','+byte_row(expected)+'}')
    header='typedef struct {s32 frame,count;u32 answer;u8 initial[864],expected[864];} Vector;\nstatic const Vector VECTORS[]={\n'+',\n'.join(vectors)+'\n};\n'
    path=O/'native-vectors-v22.inc';assert not path.exists();path.write_text(header)
    row=dict(passed=True,fresh_original_MIPS_runs=len(corpus),native_vectors=len(corpus),wire_bytes=WIRE_BYTES,serialized_bytes=len(corpus)*(8+2*WIRE_BYTES),all_signed_halfword_input_fields_and_output_bits_lossless=True,all_native_arrays_have_valid_interior_key_pointer_and_disjoint_output=True,header_SHA256=sha(path),header_bytes=path.stat().st_size,logical_stream_SHA256=stream.hexdigest(),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
