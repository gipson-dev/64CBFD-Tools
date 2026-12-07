"""Pin the callback registry and distinguish real and index-excluded xrefs."""
from tools.tests.game_linked_actor_position_150b17dc_match_interfaces import *
import re
def main():
    assert not(O/'entry-packet-v4.json').exists();assert json.loads((O/'interfaces-v3.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes()
    text=(R/'conker/asm/data/22AAC0.rodata.s').read_text();a=text.index('dlabel D_80086014\n');b=text.index('enddlabel D_80086014',a)
    rows=re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',text[a:b]);assert rows and int(rows[0][0],16)==0x22aad4 and int(rows[0][1],16)==0x80086014
    table=b''.join(bytes.fromhex(r[2])for r in rows);assert table==rom[0x22aad4:0x22aad4+len(table)]
    at=elf_slot_offset(image,0x80086014,len(table));assert image[at:at+len(table)]==table and table[44:48]==ENTRY.to_bytes(4,'big')
    out=O/'entry-packet-v4';assert not out.exists();out.mkdir();(out/'callback-table.bin').write_bytes(table)
    layout={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())};parents={}
    for name in('func_1504A730','func_15022998'):
        row=layout[name];start,end=int(row['address'],0),int(row['end'],0);blob=rom[start-DELTA:end-DELTA];assert len(blob)==end-start
        (out/(name+'.bin')).write_bytes(blob);at=elf_slot_offset(image,start,len(blob));parents[name]=dict(entry=hex(start),ROM=hex(start-DELTA),words=len(blob)//4,sha256=hashlib.sha256(blob).hexdigest(),current_production_literal_retail=image[at:at+len(blob)]==blob)
    result=dict(passed=True,inventory_only=True,callback_registry='D_80086014',registry_words=len(rows),registry_SHA256=hashlib.sha256(table).hexdigest(),slot=11,pointer_VA='0x80086040',pointer_ROM='0x22AB00',original_parents=parents,actual_parent='func_1504A730',actual_parent_callback_site='0x1504AB2C',actual_parent_A0_delay_word='0x02002025',secondary_xref='func_15022998',secondary_xref_indices=[4,27],secondary_xref_cannot_select_slot_11=True,table_header_return_type='void, but full original parent volatile return liveness remains required',source_installed=False,matching_credit=0,next_candidate_compiled=False,goal_status='active')
    (O/'entry-packet-v4.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
