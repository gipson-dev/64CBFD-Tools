"""Pin the real factory, callback registry, dispatcher and projection helpers."""
from tools.tests.game_framebuffer_bounds_150ce200_match_objects import *

def main():
    dest=O/'inventory-v21.json';assert not dest.exists()and json.loads((O/'objects-v20.json').read_bytes())['passed'];rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes();pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin'];layout=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()))
    def hits(word):
        needle=struct.pack('>I',word);result=[];start=0
        while True:
            at=rom.find(needle,start)
            if at<0:break
            if at%4==0:result.append(hex(at))
            start=at+1
        return result
    roots=hits(0x0c000000|((ENTRY>>2)&0x3ffffff));pointers=hits(ENTRY);assert not roots and pointers==['0x22fb94'],(roots,pointers)
    callback=rom[0x22fb90:0x22fb98];assert callback==struct.pack('>2I',0x151600d8,ENTRY)and elf[elf_slot_offset(elf,0x8008b0d0,8):elf_slot_offset(elf,0x8008b0d0,8)+8]==callback
    data={}
    for name,address,size in(('D_800A07F0',0x800a07f0,12),('D_800A07FC',0x800a07fc,4),('D_800A0800',0x800a0800,4)):
        at=elf_slot_offset(elf,address,size);part=elf[at:at+size];romat=0x22fb90+(address-0x8008b0d0);assert part==rom[romat:romat+size];data[name]=dict(VA=hex(address),ROM=hex(romat),bits=[hex(v)for v in struct.unpack('>%dI'%(size//4),part)],values=[struct.unpack_from('>f',part,i)[0]for i in range(0,size,4)])
    bodies={}
    for fn in('func_150CE150','func_1515FFEC','func_15143134','func_15144CEC','func_15142314','func_150A7960'):
        rows=[r for r in layout if r['function']==fn];assert len(rows)==1,(fn,rows);row=rows[0];va,end=int(row['address'],16),int(row['end'],16);off=va-0x15000000+0x2d4b0;part=rom[off:off+end-va];current=elf[elf_slot_offset(elf,va,len(part)):elf_slot_offset(elf,va,len(part))+len(part)];p=O/(fn+'-original-v21.bin');assert not p.exists();p.write_bytes(part);bodies[fn]=dict(entry=hex(va),ROM=hex(off),words=len(part)//4,owner=row['filename'],original_SHA256=sha(p),production_current_literal_original=current==part,frame_words=[hex(w)for w in struct.unpack('>%dI'%(len(part)//4),part)if w>>16==0x27bd and w&0x8000])
    result=dict(passed=True,function=FN,API='s32(u8*)',literal_JAL_sites=roots,literal_pointer_ROM_words=pointers,computed_callers_not_excluded=True,callback_registry='D_8008B0D0[1]',actual_registry_extent=2,callback_result_zero_retires_record=True,callback_dispatcher='func_1515FFEC',factory_payload='LargeOwnerPayloadFB600',factory_payload_bytes=0x8f0,actual_renderer_payload_bytes=0x8f0,actual_SDK_owner='struct127',owner_fields=dict(interaction_state=0,unique_id=0x3b,unk1D4=0x1d4),matrix_byte_storage_offset=0xd00,projection_actual_API='s32(struct17*,f32*,f32*,f32*,f32*,volatile u8)',transform_actual_API='void(f32*,f32*,u8*)',union_bridge_type='FrameProjectionPoint150CE200',protected_data=data,complete_original_bodies=bodies,source_SHA256=sha(SELECTED),raw_SHA256=sha(RAW),source_installed=False,matching_credit=0,goal_status='active');dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
