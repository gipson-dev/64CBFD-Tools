"""Qualify the sole original caller image, ABI, constants and existing queue helper."""
from tools.experiments.game_sequence_actor_reset_1501ea18_match import *
import re
def extract(name):
    full=(B/'conker/asm/49D30.s').read_text();a=full.index('glabel '+name+'\n');z=full.index('endlabel '+name,a)+len('endlabel '+name);source=full[a:z]+'\n'
    rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',source);data=b''.join(struct.pack('>I',int(w,16))for _,_,w in rows)
    return source,rows,data
def main():
    dest=O/'parent-v14.json';assert not dest.exists()
    rom=(R/'conker/conker.us.bin').read_bytes();jal=0x0C000000|((0x1501EA18&0x0FFFFFFF)>>2);calls=[];literals=[]
    for i,(w,)in enumerate(struct.iter_unpack('>I',rom)):
        if w==jal:calls.append(hex(4*i))
        if w==0x1501EA18:literals.append(hex(4*i))
    assert calls==['0x4bda8']and literals==[]
    (O/'caller-inventory-v4.json').write_text(json.dumps(dict(passed=True,all_aligned_direct_JAL_ROM_offsets=calls,all_aligned_function_pointer_ROM_offsets=literals,source_installed=False,new_matching_credit=0),indent=2)+'\n');census=json.loads((O/'caller-inventory-v4.json').read_bytes());assert census['all_aligned_direct_JAL_ROM_offsets']==['0x4bda8']and not census['all_aligned_function_pointer_ROM_offsets']
    source,rows,data=extract('func_1501E81C');rom=(R/'conker/conker.us.bin').read_bytes();assert len(rows)==127 and int(rows[0][0],16)==0x4BCCC and data==rom[0x4BCCC:0x4BEC8]
    words=struct.unpack('>127I',data);assert words[0]==0x27BDFFB8 and words[2]==0x00A08025
    window=rom[0x4BDA8:0x4BDB8];assert struct.unpack('>4I',window)==(0x0D407A86,0x02002025,0x0D407950,0x02002025)
    (O/'original-parent-v14.s').write_text(source);(O/'original-parent-v14.bin').write_bytes(data);(O/'original-caller-window-v14.bin').write_bytes(window)
    elf=(B/'conker/build/conker.us.elf').read_bytes();constants=b''.join(elf[elf_slot_offset(elf,a,4):elf_slot_offset(elf,a,4)+4]for a in(0x800969C4,0x800969C8));assert len(constants)==8
    (O/'original-constants.bin').write_bytes(constants)
    helper=rom[0x15AA10:0x15AAB4];assert len(helper)==164
    at=elf_slot_offset(elf,0x1512D560,164);assert elf[at:at+164]==helper
    (O/'original-enqueue-v14.bin').write_bytes(helper)
    assert SYMBOLS['D_800D121C']-SYMBOLS['D_800CC2D0']==25*0x32C
    helper_source=B/'conker/src/game/generated_15AA10.c';assert 'void func_1512D560(u8 *object, s32 command, void *payload)'in helper_source.read_text()
    row=dict(passed=True,parent='func_1501E81C',parent_words=127,parent_frame=72,whole_parent_image_ROM_verified=True,parent_SHA256=sha(O/'original-parent-v14.bin'),call_site_ROM='0x4BDA8',call_leg_VA='0x1501E8F8..0x1501E900',call_leg_words=2,continuation_inspection_words=2,one_s32_group_argument_from_saved_S0=True,group_saved_from_parent_A1=True,callee_return_unused=True,next_real_call='func_1501E540',whole_parent_execution_not_claimed=True,queue_helper_already_byte_exact=True,queue_helper_words=41,queue_helper_API='void(u8*,s32,void*)',queue_helper_SHA256=sha(O/'original-enqueue-v14.bin'),queue_helper_source_SHA256=sha(helper_source),actor_stride=812,actor_rows=25,actor_end_is_existing_scalar_marker_address=True,constant_words=['0x%08X'%w for w in struct.unpack('>2I',constants)],source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
