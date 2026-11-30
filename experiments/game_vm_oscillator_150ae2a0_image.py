from tools.experiments import game_vm_oscillator_150ae2a0_packet as target_packet
"""Reconstruct every ELF byte from the old image and a finite named change set."""
import bisect,collections,json,struct
from tools.experiments import game_vm_oscillator_150ae2a0_compile as m
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_one_shot_timer_match import canonical_symbols,symbol_rows
from tools.check_game_data_layout import audit_layout
O=m.O;B=m.B
EH=struct.Struct('>16sHHIIIIIHHHHHH');SH=struct.Struct('>10I');SYM=struct.Struct('>IIIBBH')

def prediction(before):
    declaration=json.loads((O/'declared-image-schedule.json').read_bytes());cycles=declaration['cycles'];anchor=declaration['insert_before'];newname=declaration['insert_name'];assert newname=='func_150AE2A0'
    h=list(EH.unpack_from(before));headers=[list(SH.unpack_from(before,h[6]+i*h[11]))for i in range(h[12])];assert len(headers)==12
    sym,strtab,shstr=headers[9:12];assert sym[1]==2 and strtab[1]==shstr[1]==3 and sym[6]==10
    assert sym[4]+sym[5]==strtab[4]and strtab[4]+strtab[5]==shstr[4]and shstr[4]+shstr[5]==h[6]
    oldrows=symbol_rows(before);tokens=[(i,name,fields)for i,(_,name,fields,_)in enumerate(oldrows)]
    oldstr=before[strtab[4]:strtab[4]+strtab[5]];parts=oldstr.split(b'\0');strings=[(i,s)for i,s in enumerate(parts)]
    starts=[];position=0
    for part in parts:starts.append(position);position+=len(part)+1
    def reorder(items,naming):
        for group in cycles:
            names=[naming(item)for item in items];a=names.index(group[0]);assert names[a:a+len(group)]==group,group
            items[a:a+len(group)]=items[a+1:a+len(group)]+items[a:a+1]
        return items
    tokens=reorder(tokens,lambda t:t[1]);strings=reorder(strings,lambda t:t[1].decode())
    at=[t[1]for t in tokens].index(anchor);tokens.insert(at,(None,newname,(0,*declaration['insert_fields'])))
    at=[t[1].decode()for t in strings].index(anchor);strings.insert(at,(None,newname.encode()))
    newstr=b'\0'.join(t[1]for t in strings);assert len(newstr)==len(oldstr)+14
    locations={};position=0
    for identifier,s in strings:locations[identifier]=position;position+=len(s)+1
    packed=[]
    for identifier,name,old in tokens:
        fields=list(old)
        if identifier is None:fields[0]=locations[None]
        else:
            slot=bisect.bisect_right(starts,fields[0])-1;fields[0]=locations[slot]+fields[0]-starts[slot]
        assert newstr[fields[0]:newstr.index(0,fields[0])].decode()==name
        if name in declaration['extent_updates']:
            oldsize,newsize=declaration['extent_updates'][name];assert fields[2]==oldsize;fields[2]=newsize
        packed.append(SYM.pack(*fields))
    newsym=b''.join(packed);assert len(newsym)==sym[5]+16
    result=bytearray(before[:sym[4]]);game=headers[5];assert game[3]==0x15000000
    start=game[4]+0xadaf0;restored=(O/'original-owner.bin').read_bytes()[:2156];assert len(restored)==2156;result[start:start+2156]=restored
    result.extend(newsym);result.extend(newstr);result.extend(before[shstr[4]:shstr[4]+shstr[5]])
    result.extend(bytes((-len(result))%4));assert len(result)==h[6]+32
    sym[5]+=16;strtab[4]+=16;strtab[5]+=14;shstr[4]+=30;h[6]+=32
    result[:EH.size]=EH.pack(*h)
    for header in headers:result.extend(SH.pack(*header))
    assert len(result)==len(before)+32
    return bytes(result)

def main():
    target_packet.prepare()
    before=(B/'conker/build/conker.us.elf').read_bytes();expected=prediction(before);after=(O/'proposed-image.elf').read_bytes();reference=(O/'reference-image.elf').read_bytes()
    assert expected==after==reference,'Strict ELF reconstruction failed; no masks or exclusions are allowed'
    (O/'replay-strict-predicted-image.elf').write_bytes(expected)
    old,new=canonical_symbols(before),canonical_symbols(after);removed=list((old-new).elements());added=list((new-old).elements());assert len(removed)==2 and len(added)==3
    protected=audit_layout(O/'proposed-image.elf',m.C);assert protected['exact']
    oldsec,newsec=sections(B/'conker/build/conker.us.elf'),sections(O/'proposed-image.elf');game_diff=sum(a!=b for a,b in zip(oldsec['.game'][1],newsec['.game'][1]))
    q=dict(independent_original_ASM_complete_reference_equal=True,actual_Make_owner=True,whole_image_exclusions=0,before_bytes=len(before),after_bytes=len(after),length_delta=32,changed_aligned_file_bytes=sum(a!=b for a,b in zip(before,after))+32,target_code_changed_bytes=game_diff,restoration_window_bytes=2156,existing_function_extent_changes=2,new_named_C_function='func_150AE2A0',named_serialization_cycles=5,canonical_definition_changes=dict(removed=removed,added=added),all_other_named_definitions_and_loaded_sections_preserved=True,all_ELF_header_section_geometry_and_padding_bytes_reconstructed=True,protected_data=protected,predicted_ELF_sha256=m.sha(O/'replay-strict-predicted-image.elf'),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
