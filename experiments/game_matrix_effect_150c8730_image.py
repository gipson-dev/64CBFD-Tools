from tools.experiments import game_matrix_effect_150c8730_packet as target_packet
"""Reconstruct every ELF byte from the old image, original slot and one extent."""
import json,struct
from tools.experiments import game_matrix_effect_150c8730_compile as m
from tools.tests.test_game_one_shot_timer_match import symbol_rows
from tools.check_game_data_layout import audit_layout
from tools.pad_generated_object import read_c_string
O=m.O;B=m.B
def main():
    target_packet.prepare()
    before=(B/'conker/build/conker.us.elf').read_bytes();after=(O/'proposed-image.elf').read_bytes();reference=(O/'reference-image.elf').read_bytes();expected=bytearray(before)
    h=struct.unpack_from('>16sHHIIIIIHHHHHH',before);headers=[struct.unpack_from('>10I',before,h[6]+i*h[11])for i in range(h[12])];game=headers[5];assert game[3]==0x15000000
    expected[game[4]+0xc8730:game[4]+0xc88d0]=(O/'original-slot.bin').read_bytes();rows=[r for r in symbol_rows(before)if r[1]==m.FN];assert len(rows)==1;offset,name,fields,_=rows[0];assert fields[1]==0x150c8730 and fields[2]==12;struct.pack_into('>I',expected,offset+8,416)
    # GNU serialization moves one global name behind these four existing names.
    # Reconstruct that finite rotation from old bytes, including every st_name
    # offset (and any suffix reference), rather than excluding metadata sections.
    names=['D_800A04F0','D_8009F878','D_800AD698','D_8009F098','D_800A08C0']
    allrows=list(symbol_rows(before));window=allrows[9875:9880];assert [r[1]for r in window]==names
    shstr=headers[h[13]];strings=before[shstr[4]:shstr[4]+shstr[5]];tables={read_c_string(strings,x[0]):x for x in headers}
    st=tables['.strtab'];start=window[0][2][0];width=11;assert all(len(n.encode())+1==width for n in names)
    old=b''.join(n.encode()+b'\0'for n in names);assert before[st[4]+start:st[4]+start+len(old)]==old
    expected[st[4]+start:st[4]+start+len(old)]=old[width:]+old[:width]
    rewritten=[]
    for at,n,f,_ in allrows:
        value=f[0]
        if start<=value<start+5*width:
            new=value+4*width if value<start+width else value-width;struct.pack_into('>I',expected,at,new);rewritten.append(n)
    records=[bytes(expected[r[0]:r[0]+16])for r in window]
    for row,data in zip(window,records[1:]+records[:1]):expected[row[0]:row[0]+16]=data
    assert bytes(expected)==after==reference,'Strict whole ELF comparison, no exclusions'
    out=O/'replay-strict-predicted-image.elf';out.write_bytes(expected);protected=audit_layout(out,m.C);assert protected['exact']
    changes=sum(a!=b for a,b in zip(before,after));code=sum(a!=b for a,b in zip(before[game[4]:game[4]+game[5]],after[game[4]:game[4]+game[5]]))
    q=dict(whole_image_exclusions=0,independent_original_ASM_image_equal=True,all_ELF_bytes_reconstructed=True,ELF_growth_bytes=0,target_slot_bytes=416,target_body_words=104,alignment_words=0,changed_bytes=changes,target_code_changed_bytes=code,explicit_metadata_changed_bytes=changes-code,only_extent_update=[m.FN,12,416],explicit_symbol_string_rotation=names,rewritten_string_references=rewritten,all_other_loaded_bytes_and_definitions_unchanged=True,protected_data=protected,predicted_ELF_sha256=m.sha(out),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
