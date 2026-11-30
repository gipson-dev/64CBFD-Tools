"""Literal ELF addresses and actual initialized backing of the ten constants."""
from tools.experiments import game_record_radial_effect_15013de8_packet as target_packet
import hashlib,json,struct
from tools.experiments import game_record_radial_effect_15013de8_compile as m
from tools.pad_generated_object import ELF_HEADER,SECTION_HEADER,SYMBOL,read_c_string
from tools.check_game_data_layout import load_section
O=m.O;B=m.B
def main():
    target_packet.prepare()
    _,refs=m.payload(O/'qualified-owner.o',m.FN)
    names=sorted({n for rows in refs.values()for _,n in rows if n.startswith('D_')});assert len(names)==10
    data=(B/'conker/build/conker.us.elf').read_bytes();h=ELF_HEADER.unpack_from(data)
    sections=[SECTION_HEADER.unpack_from(data,h[6]+i*h[11])for i in range(h[12])]
    sn=sections[h[13]];section_names=data[sn[4]:sn[4]+sn[5]]
    st,=[s for s in sections if s[1]==2];ss=sections[st[6]];strings=data[ss[4]:ss[4]+ss[5]]
    entries=[SYMBOL.unpack_from(data,i)for i in range(st[4],st[4]+st[5],st[9]or SYMBOL.size)]
    rom=(m.R/'conker/conker.us.bin').read_bytes();assert m.sha(m.R/'conker/conker.us.bin')==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    base,backing=load_section(B/'conker/build/conker.us.elf','.game_data');rows=[]
    for name in names:
        symbol,=[s for s in entries if read_c_string(strings,s[0])==name];address=symbol[1];assert address==int(name[2:],16)
        assert base<=address and address+4<=base+len(backing)
        value=backing[address-base:address-base+4];off=0x2275e0+address-0x80082b20
        assert value==rom[off:off+4]
        rows.append(dict(name=name,address=address,symbol_section=symbol[5],allocated_backing='.game_data',bytes=4,ROM=off,bits=struct.unpack('>I',value)[0],value=struct.unpack('>f',value)[0]))
    assert [r['address']for r in rows]==list(range(0x80096654,0x8009667c,4))
    table=0x80082ecc;off=table-base;pointer=backing[off+14*4:off+15*4]
    assert pointer==struct.pack('>I',0x15013de8)==rom[0x2279c4:0x2279c8]
    q=dict(bindings=rows,absolute_symbols_are_not_assumed_unbacked=True,all10_float_words_have_verified_initialized_Game_data_backing=True,callback_table_index14_initialized_pointer_verified=True,owner_local_packet_layout_bytes=72,padding_35_to_37_unread_by_original_provider=True,shared_structures_not_renamed=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-bindings.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(dict(symbols=len(rows),physical_backing='.game_data',retail_values=[r['value']for r in rows])),flush=True)
if __name__=='__main__':main()
