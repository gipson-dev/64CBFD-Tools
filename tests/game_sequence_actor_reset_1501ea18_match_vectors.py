"""Losslessly encode original full public wires and callback packets in 32-byte blocks."""
from tools.tests.game_sequence_actor_reset_1501ea18_match_model import *
BLOCK_BYTES=32
def main():
    dest=O/'vectors-v23.json';header=O/'native-vectors-v23.inc';assert not dest.exists()and not header.exists()
    assert json.loads((O/'guest-v18.json').read_bytes())['passed']
    blocks=[];lookup={};vectors=[];events=[];digest=hashlib.sha256();original=roots()[0]
    def encode(data):
        indices=[]
        for at in range(0,len(data),BLOCK_BYTES):
            block=data[at:at+BLOCK_BYTES].ljust(BLOCK_BYTES,b'\0')
            if block not in lookup:lookup[block]=len(blocks);blocks.append(block)
            indices.append(lookup[block])
        assert b''.join(blocks[i]for i in indices)[:len(data)]==data
        return indices
    total=0
    for c in cases():
        m=run(original,c);before,after=wire(m.initial),wire(m.memory);assert len(before)==len(after)==WIRE_BYTES
        a,b=encode(before),encode(after);digest.update(before);digest.update(after);start=len(events);packet=iter(m.packets)
        for target,args in m.calls:
            data=next(packet)if target==QUEUE else None;event=(target,*(args+(0,)*(3-len(args))),encode(data)if data is not None else[65535]*3)
            if data is not None:digest.update(data)
            events.append(event)
        assert next(packet,None)is None
        values=tuple(c.__dict__.values());assert len(values)==14
        vectors.append((values,start,len(events)-start,a,b));total+=len(before)+len(after)
    assert len(blocks)<65535
    number=lambda n:'0x%Xu'%n
    array=lambda values:', '.join(map(number,values))
    rows=['#define WIRE_BYTES %d\n#define WIRE_BLOCKS %d\n'%(WIRE_BYTES,(WIRE_BYTES+31)//32)]
    rows.append('static const u8 BLOCKS[][32] = {\n'+',\n'.join('{ '+', '.join(str(x)for x in block)+' }'for block in blocks)+'\n};\n')
    rows.append('static const CallEvent EVENTS[] = {\n'+',\n'.join('{ '+array(event[:4])+', { '+array(event[4])+' } }'for event in events)+'\n};\n')
    rows.append('static const Vector VECTORS[] = {\n'+',\n'.join('{ { '+array(values)+' }, '+number(start)+', '+number(count)+', { '+array(a)+' }, { '+array(b)+' } }'for values,start,count,a,b in vectors)+'\n};\n')
    header.write_text('\n'.join(rows))
    schema=dict(regions=REGIONS,wire_bytes=WIRE_BYTES,block_bytes=32,unique_blocks=len(blocks),case_scalar_fields=list(Case.__dataclass_fields__),calls=len(events),logical_wire_and_packet_stream_SHA256=digest.hexdigest(),lossless_exact_byte_block_encoding=True,no_hash_only_or_masked_comparisons=True)
    (O/'native-vector-schema-v23.json').write_text(json.dumps(schema,indent=2)+'\n')
    row=dict(passed=True,original_MIPS_runs=len(vectors),native_vectors=len(vectors),full_public_bytes_per_before_after=WIRE_BYTES,unique_blocks=len(blocks),block_bytes=32,full_callback_events=len(events),all_queue_packets_losslessly_banked=True,original_wire_bytes_roundtripped=total,all_encoded_wires_independently_reconstructed=True,no_masks_or_NaN_class_folding=True,logical_stream_SHA256=digest.hexdigest(),vector_SHA256=sha(header),vector_bytes=header.stat().st_size,schema_SHA256=sha(O/'native-vector-schema-v23.json'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
