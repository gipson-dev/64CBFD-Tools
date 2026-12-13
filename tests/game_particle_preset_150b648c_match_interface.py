"""Pin complete real helpers, the angle table and the original ignored-result caller."""
from tools.experiments.game_particle_preset_150b648c_match import *
from tools.experiments.game_particle_preset_150b648c_match import original
import os,re
def main():
    dest=O/'interface-v12.json';assert not dest.exists()and json.loads((O/'candidate-v11.json').read_bytes())['direct_words']==148
    rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes();pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];layout=list(csv.reader((B/'conker/retail_layout.us.txt').read_text().splitlines()))[1:];helpers={};supplemental={}
    for name,nwords in(('func_151423D8',27),('func_15143794',40),('func_150B3F5C',99)):
        rows=[r for r in layout if r[2]==name];assert len(rows)==1;row=rows[0]
        names=['conker/asm/'+row[1].removeprefix('generated_')+'.s','conker/asm/nonmatchings/'+row[1]+'/'+name+'.s']
        candidates=[(n,p)for n in names for p in(B/n,R/n)if p.is_file()and'glabel '+name+'\n'in p.read_text()]
        if candidates:
            n,p=candidates[0]
            if not(B/n).exists():
                p=B/n;p.parent.mkdir(parents=True,exist_ok=True);os.link(R/n,p);supplemental[n]=sha(p)
            asm,rs,data=original(p.read_text(),name);assert len(rs)==nwords,(name,len(rs));start=int(rs[0][0],16);entry=int(rs[0][1],16);assert data==rom[start:start+len(data)]
            (O/('original-helper-'+name+'-v12.s')).write_text(asm+'\n')
        else:
            entry=int(row[3],0);assert int(row[4],0)-entry==nwords*4
            start=entry-0x15000000+0x2D4B0;n=None;data=rom[start:start+nwords*4]
        at=elf_slot_offset(elf,entry,len(data));canonical=data==elf[at:at+len(data)]
        assert canonical,('Reassess actual helper status before connecting it',name)
        bp=O/('original-helper-'+name+'-v12.bin');bp.write_bytes(data)
        helpers[name]=dict(VA=hex(entry),ROM=hex(start),words=nwords,SHA256=sha(bp),original_ASM=n,retail_ROM_layout_range_used_when_no_standalone_ASM=n is None,complete_original_ROM_and_frozen_canonical_ELF_equal=canonical,executed_original_in_guest=name!='func_150B3F5C',opaque_creator_boundary=name=='func_150B3F5C')
    table=0x8009A220;at=elf_slot_offset(elf,table,260);tp=O/'original-angle-table-v12.bin';tp.write_bytes(elf[at:at+260]);assert len(tp.read_bytes())==260
    prep=json.loads((O/'preparation-v3.json').read_bytes());assert len(prep['complete_parent_images'])==1;parent=prep['complete_parent_images']['func_1502460C'];data=(O/'original-parent-func_1502460C.bin').read_bytes();assert len(data)==2032*4 and sha(O/'original-parent-func_1502460C.bin')==parent['SHA256']
    entry=0x1502460C;window=0x150252F4;at=window-entry;body=struct.unpack('>4I',data[at:at+16]);assert body==(0x0D42D923,0x92440005,0x100004AD,0x24020001)
    target=window+12+4*(((body[2]&65535)^32768)-32768);assert target==0x150265B4;end=0x150265CC;epilogue=data[target-entry:end-entry];assert len(epilogue)==24
    (O/'original-caller-window-v12.bin').write_bytes(data[at:at+16]);(O/'original-caller-epilogue-v12.bin').write_bytes(epilogue)
    row=dict(passed=True,root_API='void(u8)',byte_loaded_at_event_offset5_in_actual_JAL_delay=True,root_pointer_result_not_consumed_and_replaced_by1_in_actual_branch_delay=True,original_caller_words=2032,caller_frame=344,complete_original_caller_ROM_equal=True,full_parent_execution_not_claimed=True,authentic_window_entry=hex(window),authentic_window_words=4,authentic_epilogue_entry=hex(target),authentic_epilogue_words=6,helpers=helpers,angle_table=dict(VA=hex(table),words=65,SHA256=sha(tp)),complete_source_packet_bytes=64,source_packet_SP=0x30,position_SP=0x24,position_bytes=12,count_row_bytes=4,count_halfword_offset=0,count_table_API='s16[][2]',two_pure_read_only_angle_helpers_to_execute_original=True,creator_actual_full99_words_pinned_but_service_not_emulated=True,supplemental_original_inputs=supplemental,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
