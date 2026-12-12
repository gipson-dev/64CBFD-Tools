"""Fresh aligned retail census and complete controller/constant storage checks."""
from tools.experiments.game_path_lengths_15020388_match import *
import re
def main():
    dest=O/'caller-inventory-v43.json';assert not dest.exists();rom=(R/'conker/conker.us.bin').read_bytes();asm=(B/'conker/asm/49D30.s').read_text();jal=0x0D4080E2
    sites=[hex(4*i)for i,(w,)in enumerate(struct.iter_unpack('>I',rom))if w==jal];literals=[hex(4*i)for i,(w,)in enumerate(struct.iter_unpack('>I',rom))if w==0x15020388];assert sites==['0x4ae90']and not literals
    parents=[]
    for name,text in re.findall(r'glabel (func_[0-9A-F]+)\n([\s\S]*?)endlabel \1',asm):
        rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',text)
        if not any(int(w,16)==jal for _,_,w in rows):continue
        data=b''.join(struct.pack('>I',int(w,16))for _,_,w in rows);start=int(rows[0][0],16);frame=(-int(rows[0][2],16))&65535
        assert name=='func_1501D348'and len(rows)==473 and frame==120 and data==rom[start:start+len(data)]
        assert data==(O/'original-parent-func_1501D348.bin').read_bytes();parents.append(dict(parent=name,words=len(rows),frame=frame,ROM=hex(start),SHA256=hashlib.sha256(data).hexdigest()))
    assert len(parents)==1
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,0x800969E0,12);assert elf[at:at+12]==bytes.fromhex('3c23d70a3c23d70a3c23d70a')
    row=dict(passed=True,full_ROM_census_repeated=True,actual_direct_call_sites=sites,aligned_pointer_literals=literals,complete_original_parents=parents,protected_float_literals_exact=True,literal_addresses=['800969E0','800969E4','800969E8'],literal_word='3C23D70A',source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
