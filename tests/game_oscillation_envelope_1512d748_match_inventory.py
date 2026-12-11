"""Pin the complete retail leaf, read-only presets and literal caller interfaces."""
from tools.tests.game_oscillation_envelope_1512d748_match_objects import *
import re
def main():
    dest=O/'inventory-v58.json';assert not dest.exists()and json.loads((O/'objects-v57.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes()
    assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    def hits(data):return [i for i in range(0,len(rom)-3,4)if rom[i:i+4]==data]
    calls=hits(struct.pack('>I',0x0c000000|((ENTRY>>2)&0x3ffffff)));pointers=hits(struct.pack('>I',ENTRY));layout=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));found=[]
    for at in calls:
        assert 0x2d4b0<=at<0x20fd80,hex(at);va=0x15000000+at-0x2d4b0
        rows=[r for r in layout if int(r['address'],16)<=va<int(r['end'],16)];assert len(rows)==1,(hex(at),rows)
        r=rows[0];size=int(r['end'],16)-int(r['address'],16)
        found.append(dict(ROM=hex(at),VA=hex(va),caller=r['function'],owner=r['filename'],words=size//4,following_words=[hex(w)for w in struct.unpack('>6I',rom[at+8:at+32])]))
    preset=rom[0x22e090:0x22e0f0];offset=elf_slot_offset(elf,0x800895d0,96);assert elf[offset:offset+96]==preset and preset[-6:]==bytes(6)
    assert 'void func_1512D748(struct108*, s32, s32);'in(B/'conker/include/functions.h').read_text()
    assembly=(B/'conker/asm/E0F60.s').read_text();fragment=assembly.split('glabel func_150B3AB0\n',1)[1].split('endlabel func_150B3AB0',1)[0]
    rows=re.findall(r'/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/',fragment);data=struct.pack('>'+str(len(rows))+'I',*(int(r[2],16)for r in rows));off=int(rows[0][0],16);entry=int(rows[0][1],16)
    assert data==rom[off:off+len(data)]and elf[elf_slot_offset(elf,entry,len(data)):elf_slot_offset(elf,entry,len(data))+len(data)]==data and len(rows)==87
    for name,data in(('caller-150b3ab0-v58.bin',data),('preset-data-v58.bin',preset)):
        p=O/name;assert not p.exists();p.write_bytes(data)
    assert all(r['following_words'][0]!='0x44000000'for r in found)
    result=dict(passed=True,function=FN,API='void(struct108*,s32,s32)',source_SHA256=sha(SELECTED),raw_SHA256=sha(RAW),original_words=142,frame=16,no_calls=True,literal_JAL_sites=found,literal_pointer_ROM_words=[hex(i)for i in pointers],computed_callers_not_excluded=True,preset_VA='0x800895D0',preset_ROM='0x22E090',preset_span_bytes=96,nine_full10byte_presets_and_six_trailing_zero_bytes=True,preset_bytes=list(preset),record_base='0x800DC2C0',record_stride=104,global_record_extent_not_invented=True,actor_index_offset=573,actual_struct108_owner_offset=980,actual_struct127_gate_offset=288,connected_complete_original_caller='func_150B3AB0',connected_caller_words=87,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('preset_bytes','literal_JAL_sites')},indent=2),flush=True)
    print(json.dumps({'literal_JAL_sites':found}),flush=True)
if __name__=='__main__':main()
