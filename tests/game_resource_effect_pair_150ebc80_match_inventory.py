from tools.tests.game_resource_effect_pair_150ebc80_match_objects import *

def main():
    dest=O/'inventory-v11.json';assert not dest.exists() and json.loads((O/'objects-v8.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes()
    pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    def hits(word):
        needle=struct.pack('>I',word);out=[];at=0
        while True:
            at=rom.find(needle,at)
            if at<0:return out
            if at%4==0:out.append(hex(at))
            at+=1
    jals=hits(0x0c000000|((ENTRY>>2)&0x3ffffff));pointers=hits(ENTRY)
    assert jals==['0x1189e4'] and not pointers,(jals,pointers)
    layout=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));bodies={}
    names=('func_150EB484','func_150ADA20','func_150ADA68','func_150E83AC','func_151D8868','func_15164F0C','func_151D3FF4','func_151D5514','func_151541B8')
    for fn in names:
        rows=[r for r in layout if r['function']==fn];assert len(rows)==1
        row=rows[0];va,end=int(row['address'],16),int(row['end'],16);off=va-0x15000000+0x2d4b0
        part=rom[off:off+end-va];current=elf[elf_slot_offset(elf,va,len(part)):elf_slot_offset(elf,va,len(part))+len(part)]
        p=O/(fn+'-original-v9.bin');assert p.read_bytes()==part
        bodies[fn]=dict(entry=hex(va),ROM=hex(off),slot_words=len(part)//4,owner=row['filename'],original_SHA256=sha(p),frozen_current_literal_original=current==part)
    parent=(O/'func_150EB484-original-v9.bin').read_bytes();assert len(parent)==400 and struct.unpack_from('>I',parent,0xbc)[0]==0x24020001
    at=elf_slot_offset(elf,0x800a14fc,4);data=elf[at:at+4];romat=0x22fb90+(0x800a14fc-0x8008b0d0);assert data==rom[romat:romat+4]
    result=dict(passed=True,function=FN,API='void(GeneratedCDE80Record*,u8,s32)',literal_JAL_sites=jals,literal_pointer_ROM_words=pointers,universal_computed_call_proof=False,caller='func_150EB484',caller_words=100,caller_overwrites_incidental_V0_with_one=True,record_bytes=52,position_type='actual SDK struct17, three f32 members',position_bytes=12,timed_request_bytes=8,request_uninitialized_bytes=[1,7],effect_low_byte=True,context_full_signed32=True,RNG_signed_return_reinterpreted_unsigned_before_modulo=True,integer_RNG_draws=4,float_RNG_draws=2,dynamic_calls=15,global_snapshot_after_prefix_helpers=True,protected_data=dict(D_800A14FC=dict(VA='0x800a14fc',ROM=hex(romat),bits=hex(struct.unpack('>I',data)[0]),value=struct.unpack('>f',data)[0],writability_not_inferred=True)),complete_original_bodies=bodies,helpers_are_opaque_observers_in_root_tests=True,legacy_array_vector_prototypes_are_not_shared_C_definitions=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
