"""Bank lossless original MIPS wires for the explicitly defined native C domain."""
from tools.tests.game_sequence_samples_1501f72c_match_model import *
MATRIX_ROLE=0xFFF00001

def main():
    dest=O/'vectors-v22.json';header=O/'native-vectors-v22.inc'
    assert not dest.exists()and not header.exists()and json.loads((O/'guest-v19.json').read_bytes())['passed']
    blocks=[];lookup={};vectors=[];events=[];digest=hashlib.sha256();total=0
    def encode(data):
        indices=[]
        for at in range(0,len(data),32):
            block=data[at:at+32].ljust(32,b'\0')
            if block not in lookup:lookup[block]=len(blocks);blocks.append(block)
            indices.append(lookup[block])
        assert b''.join(blocks[i]for i in indices)[:len(data)]==data
        return indices
    for c in cases():
        if not native_ordinary(c):continue
        m=run(roots()[0],c);before,after=wire(m.initial),wire(m.memory)
        aa,bb=encode(before),encode(after);digest.update(before);digest.update(after);total+=len(before)+len(after);start=len(events)
        for target,args,observed in m.observations:
            logical=list(args)
            if target==MATRIX:
                assert args[0]==STACK+c.phase-64;logical[0]=MATRIX_ROLE
            logical+=([0]*(4-len(logical)));assert len(logical)==4
            encoded=encode(observed);events.append((target,tuple(logical),encoded))
            digest.update(struct.pack('>5I',target,*logical));digest.update(observed);total+=len(observed)
        values=tuple(c.__dict__.values());assert len(values)==11
        selected=read(m.memory,FRAME);guest_matrix=STACK+c.phase-64
        vectors.append((values,start,len(events)-start,m.r[2],selected,guest_matrix,aa,bb))
        digest.update(struct.pack('>14I',*values,m.r[2],selected,guest_matrix))
    assert len(vectors)==284 and len(blocks)<65535
    number=lambda n:'0x%Xu'%n;array=lambda values:', '.join(map(number,values))
    block_count=(WIRE_BYTES+31)//32
    rows=[f'#define WIRE_BYTES {WIRE_BYTES}\n#define WIRE_BLOCKS {block_count}\n#define MATRIX_ROLE 0xFFF00001u\n']
    rows.append('typedef struct {u32 target,args[4];u16 wire[WIRE_BLOCKS];} CallEvent;\n')
    rows.append('typedef struct {u32 c[11],start,count,result,selected,guest_matrix;u16 before[WIRE_BLOCKS],after[WIRE_BLOCKS];} Vector;\n')
    rows.append('static const u8 BLOCKS[][32] = {\n'+',\n'.join('{ '+', '.join(str(v)for v in block)+' }'for block in blocks)+'\n};\n')
    rows.append('static const CallEvent EVENTS[] = {\n'+',\n'.join('{ '+number(t)+', { '+array(args)+' }, { '+array(wire)+' } }'for t,args,wire in events)+'\n};\n')
    rows.append('static const Vector VECTORS[] = {\n'+',\n'.join('{ { '+array(values)+' }, '+array((start,count,answer,selected,guest_matrix))+', { '+array(before)+' }, { '+array(after)+' } }'for values,start,count,answer,selected,guest_matrix,before,after in vectors)+'\n};\n')
    header.write_text('\n'.join(rows))
    schema=dict(regions=REGIONS,wire_bytes=WIRE_BYTES,case_fields=list(Case.__dataclass_fields__),block_bytes=32,unique_blocks=len(blocks),event_words_before_wire=5,private_matrix_role=MATRIX_ROLE,private_matrix_incoming_SP_offset=-64,guest_matrix_address_checked_before_role_encoding=True,guest_matrix_address_preserved_separately_for_controlled_provider_checksum=True,all_public_pointer_bits_literal=True,all_float_bytes_banked_losslessly=True,native_domain='count on entry in 1/2/8, captured flag zero, output is typed ordinary array or coefficient array',linear_indeterminate_return_zero_count_sparse_wide_tables_and_other_aliases_excluded=True,logical_stream_SHA256=digest.hexdigest())
    (O/'native-vector-schema-v22.json').write_text(json.dumps(schema,indent=2)+'\n')
    row=dict(passed=True,original_MIPS_runs=len(vectors),native_vectors=len(vectors),public_bytes_per_wire=WIRE_BYTES,callback_events=len(events),all_callback_arguments_and_full_public_wires_banked=True,unique_blocks=len(blocks),all_wire_bytes_independently_roundtripped=total,block_bytes=32,banked_float_and_public_pointer_bits_literal=True,only_checked_private_matrix_argument_role_encoded=True,undefined_return_and_selected_key_domains_excluded=True,vector_SHA256=sha(header),vector_bytes=header.stat().st_size,schema_SHA256=sha(O/'native-vector-schema-v22.json'),logical_stream_SHA256=digest.hexdigest(),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
