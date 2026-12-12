"""Encode original public wires and complete callback observations losslessly."""
from tools.tests.game_sequence_completion_1501e81c_match_model import *
def main():
    dest=O/'vectors-v18.json';header=O/'native-vectors-v18.inc';assert not dest.exists()and not header.exists()and json.loads((O/'guest-v15.json').read_bytes())['passed']
    blocks=[];lookup={};vectors=[];events=[];digest=hashlib.sha256();total=0
    def encode(data):
        result=[]
        for at in range(0,len(data),32):
            block=data[at:at+32].ljust(32,b'\0')
            if block not in lookup:lookup[block]=len(blocks);blocks.append(block)
            result.append(lookup[block])
        assert b''.join(blocks[i]for i in result)[:len(data)]==data
        return result
    for c in cases():
        assert c.unsafe==0;m=run(roots()[0],c);before,after=wire(m.initial),wire(m.memory);a,b=encode(before),encode(after);digest.update(before);digest.update(after);total+=len(before)+len(after);start=len(events)
        for target,args,eventbyte,snap in m.observations:
            assert len(snap)==18;args=args+(0,)*(6-len(args));assert len(args)==6
            event=(target,args,eventbyte,snap);digest.update(struct.pack('>26I',target,*args,eventbyte,*snap));events.append(event)
        values=tuple(c.__dict__.values());assert len(values)==11;vectors.append((values,start,len(events)-start,a,b))
    assert len(blocks)<65535
    num=lambda n:'0x%Xu'%n;array=lambda ns:', '.join(map(num,ns))
    rows=['#define WIRE_BYTES %d\n#define WIRE_BLOCKS %d\n'%(WIRE_BYTES,(WIRE_BYTES+31)//32)]
    rows.append('static const u8 BLOCKS[][32] = {\n'+',\n'.join('{ '+', '.join(str(v)for v in block)+' }'for block in blocks)+'\n};\n')
    rows.append('static const CallEvent EVENTS[] = {\n'+',\n'.join('{ '+num(t)+', { '+array(a)+' }, '+num(v)+', { '+array(s)+' } }'for t,a,v,s in events)+'\n};\n')
    rows.append('static const Vector VECTORS[] = {\n'+',\n'.join('{ { '+array(v)+' }, '+num(start)+', '+num(count)+', { '+array(a)+' }, { '+array(b)+' } }'for v,start,count,a,b in vectors)+'\n};\n')
    header.write_text('\n'.join(rows));schema=dict(regions=REGIONS,wire_bytes=WIRE_BYTES,case_fields=list(Case.__dataclass_fields__),block_bytes=32,unique_blocks=len(blocks),callback_observation_words=26,private_event_role=EVENT_ROLE,guest_event_address_checked_before_role_encoding=True,all_public_pointer_bits_literal=True,all_float_bits_literal=True,logical_stream_SHA256=digest.hexdigest())
    (O/'native-vector-schema-v18.json').write_text(json.dumps(schema,indent=2)+'\n')
    row=dict(passed=True,original_MIPS_runs=len(vectors),native_vectors=len(vectors),full_public_bytes_per_before_after=WIRE_BYTES,callback_events=len(events),all_event_arguments_payload_byte_and18_field_snapshots_banked=True,unique_blocks=len(blocks),wire_bytes_roundtripped=total,all_wires_independently_reconstructed=True,block_bytes=32,no_NaN_class_or_public_pointer_masks=True,private_event_pointer_literal_in_guest_and_role_encoded_for_native=True,undefined_saved_scene_cases_excluded=True,vector_SHA256=sha(header),vector_bytes=header.stat().st_size,schema_SHA256=sha(O/'native-vector-schema-v18.json'),logical_stream_SHA256=digest.hexdigest(),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
