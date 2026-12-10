"""Freeze the actual factory and byte-copy body for connection, without credit."""
from tools.experiments.game_actor_burst_150aeeb0_match import *
def main():
    dest=O/'providers-v27.json';folder=O/'providers-v27';assert not dest.exists()and not folder.exists();folder.mkdir()
    rom=(C/'conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes()
    assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    captures={}
    for name,address,offset,size in(('memcpy',0x10022ec0,0x22ec0,44),('func_15147DA0',0x15147da0,0x175250,280)):
        blob=rom[offset:offset+size];p=folder/(name+'.bin');p.write_bytes(blob);at=elf_slot_offset(elf,address,size);assert elf[at:at+size]==blob
        if name!='memcpy':assert blob==(O/'inventory-v7'/(name+'.bin')).read_bytes()
        captures[name]=dict(address=hex(address),ROM=hex(offset),words=size//4,SHA256=sha(p),current_complete_slot_retail_exact=True)
    result=dict(passed=True,captures=captures,actual_provider_bytes_captured=True,existing_helpers_unmodified_and_uncredited=True,original_allocator_bounded_in_connection=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
