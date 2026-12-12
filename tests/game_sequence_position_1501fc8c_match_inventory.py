"""Qualify the complete retained parent image and its six-argument call leg."""
from tools.experiments.game_sequence_position_1501fc8c_match import *
import re
def main():
    dest=O/'parent-v14.json';assert not dest.exists()
    rom=(R/'conker/conker.us.bin').read_bytes();jal=0x0C000000|((0x1501FC8C&0x0FFFFFFF)>>2);calls=[];literals=[]
    for i,(w,)in enumerate(struct.iter_unpack('>I',rom)):
        if w==jal:calls.append(hex(4*i))
        if w==0x1501FC8C:literals.append(hex(4*i))
    assert calls==['0x4cb34']and literals==[]
    (O/'caller-inventory-v4.json').write_text(json.dumps(dict(passed=True,all_aligned_direct_JAL_ROM_offsets=calls,all_aligned_function_pointer_ROM_offsets=literals,source_installed=False,new_matching_credit=0),indent=2)+'\n')
    census=json.loads((O/'caller-inventory-v4.json').read_bytes());assert census['all_aligned_direct_JAL_ROM_offsets']==['0x4cb34']and not census['all_aligned_function_pointer_ROM_offsets']
    full=(B/'conker/asm/49D30.s').read_text();name='func_1501EC38';a=full.index('glabel '+name+'\n');z=full.index('endlabel '+name,a)+len('endlabel '+name);source=full[a:z]+'\n'
    rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',source);words=tuple(int(w,16)for _,_,w in rows);binary=struct.pack('>%dI'%len(words),*words)
    rom=(R/'conker/conker.us.bin').read_bytes();assert len(words)==701 and int(rows[0][0],16)==0x4C0E8 and int(rows[0][1],16)==0x1501EC38
    assert binary==rom[0x4C0E8:0x4CBDC] and words[0]==0x27BDFD20
    (O/'original-parent-v14.s').write_text(source);(O/'original-parent-v14.bin').write_bytes(binary)
    window=rom[0x4CB10:0x4CB48];actual=struct.unpack('>14I',window)
    expected=(0x8FB902E0,0x8FA400F4,0x01CC3021,0x24CF0008,0xAFAF0010,0x24C70004,0x8FA50128,0xAFAC009C,0xAFAD00A0,0x0D407F23,0xAFB90014,0x8FAC009C,0x8FAD00A0,0x27BF0268)
    assert actual==expected
    (O/'original-caller-window-v14.bin').write_bytes(window)
    row=dict(passed=True,parent=name,parent_words=701,parent_frame=736,whole_parent_ROM_equals_retained_ASM=True,parent_SHA256=sha(O/'original-parent-v14.bin'),call_window_VA='0x1501F660..0x1501F698',call_window_words=14,call_ROM='0x4CB34',callee_arguments=['s32 index','f32 percentage bits in a1','f32* x in a2','f32* y in a3','f32* z at incoming SP+16','s32 group at incoming SP+20'],caller_result_unused=True,parent_reloads_t4_t5_and_restores_private_RA_role=True,full_parent_execution_pending_and_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
