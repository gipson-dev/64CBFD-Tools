"""Exact original-guest native vectors; delta storage expands to complete byte wires."""
from tools.tests.game_plane_slope_solver_1510e388_match_callers import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
def native_schema():
    fields=[]
    for i in range(3):fields.append((4*i,3))
    for i,j in itertools.product(range(3),range(3)):fields.append((32+16*i+2*j,2))
    for i in range(9):fields.append((128+2*i,2))
    for i in range(16):fields.append((192+4*i,1))
    fields.append((256,1));assert len(fields)==len(set(fields))==38
    return dict(regions=[list(r)for r in REGIONS]+[[SCALE,4]],wire_bytes=[256,260],fields=fields,pages=sorted({p&~4095 for p,n in REGIONS}|{SCALE&~4095}),pointer_table=POINTERS,packed=PACKED,output=OUTPUT,scale=SCALE)
def direct_public(memory):return b''.join(bytes(memory[p+i]for i in range(n))for p,n in REGIONS)
def main():
    dest=O/'vectors-v32.json';assert not dest.exists()
    for n in('guest-v14','callers-v25','literal-v22','owner-sdk-v18','runtime-identities-v31'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    bases={};blobs=[];blob_ids={};changes=[];rows=[];unique=set();counts=[0,0]
    def blob(kind,data):
        assert len(data)==len(bases[kind]);delta=tuple((i,v)for i,(a,v)in enumerate(zip(bases[kind],data))if a!=v)
        if delta not in blob_ids:
            blob_ids[delta]=len(blobs);blobs.append((len(changes),len(delta)));changes.extend(delta)
        return blob_ids[delta]
    def add(kind,args,before,after,returned):
        key=(kind,tuple(args),before,after,returned)
        if key in unique:return
        unique.add(key);bases.setdefault(kind,before);args=tuple(args)+(0,)*(7-len(args));assert len(args)==7
        rows.append((kind,args,blob(kind,before),blob(kind,after),returned));counts[kind]+=1
    for c in cases():
        # Mixed s16/f32 object overlaps and pointer-table overwrite are binary
        # guest-only probes. Native calls use valid typed input/output objects.
        if c.phase or c.alias not in(0,1):continue
        memory=fixture(c);m=Machine(original_words(),memory,c).run();add(0,arguments(c),direct_public(memory),direct_public(m.memory),m.r[2])
    parent=struct.unpack('>43I',(O/'original-parent-v20.bin').read_bytes())
    for c in parent_cases():
        if c.phase:continue
        args=parent_arguments(c);memory=initial(c,args);m=Connected(parent,memory,c,args,original_words()).run();assert len(m.root_exits)==1
        add(1,args,public_wire(memory),public_wire(m.memory),0)
    assert set(bases)=={0,1}and all(counts)
    schema=native_schema();(O/'native-schema-v32.json').write_text(json.dumps(schema,indent=2)+'\n')
    text='static const u8 native_base[2][260]={\n'+',\n'.join('{'+','.join(str(v)for v in bases[i])+'}'for i in(0,1))+'\n};\n'
    text+='static const struct Change native_changes[]={'+','.join('{%d,%d}'%r for r in changes)+'};\n'
    text+='static const struct Blob native_blobs[]={'+','.join('{%d,%d}'%r for r in blobs)+'};\n'
    text+='static const struct Vector native_vectors[]={\n'+',\n'.join('{%d,{%s},%d,%d,%d}'%(k,','.join('0x%08Xu'%v for v in a),b,c,r)for k,a,b,c,r in rows)+'\n};\n'
    path=O/'native-v32-vectors.inc';assert not path.exists();path.write_bytes(text.encode())
    for kind,args,before,after,returned in rows:
        for identifier in(before,after):
            out=bytearray(bases[kind]);at,n=blobs[identifier]
            for i,v in changes[at:at+n]:assert i<len(out);out[i]=v
            assert len(out)==schema['wire_bytes'][kind]
    row=dict(passed=True,cases=len(rows),direct_cases=counts[0],complete_parent_cases=counts[1],exact_duplicate_inputs_and_expected_wires_deduplicated=True,direct_public_bytes=256,parent_public_bytes=260,delta_blobs=len(blobs),delta_changes=len(changes),process_private_pages=len(schema['pages']),vector_SHA256=sha(path),schema_SHA256=sha(O/'native-schema-v32.json'),all_expected_wires_from_original_MIPS_executions=True,no_comparison_hashes_or_retained_byte_masks=True,native_typed_object_domain_only=True,mixed_type_and_private_frame_aliases_are_guest_only=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
