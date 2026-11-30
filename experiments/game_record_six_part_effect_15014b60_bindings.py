"""Inspect actual symbol addresses and physical backing instead of inferring it."""
from tools.experiments import game_record_six_part_effect_15014b60_packet as target_packet
import hashlib,json,struct
from tools.experiments import game_record_six_part_effect_15014b60_compile as m
from tools.pad_generated_object import ELF_HEADER,SECTION_HEADER,SYMBOL,read_c_string
O=m.O;B=m.B
def main():
    target_packet.prepare()
    _,refs=m.payload(O/'qualified-owner.o',m.FN)
    names=sorted({n for rows in refs.values()for _,n in rows if n.startswith('D_')})
    assert names==['D_80096698','D_8009669C','D_800966A0','D_800966A4','D_800966A8','D_800966AC','D_800966B0','D_800A0938','D_800BE9F0']
    data=(B/'conker/build/conker.us.elf').read_bytes();h=ELF_HEADER.unpack_from(data)
    sections=[SECTION_HEADER.unpack_from(data,h[6]+i*h[11])for i in range(h[12])];sn=sections[h[13]];section_names=data[sn[4]:sn[4]+sn[5]]
    st,=[s for s in sections if s[1]==2];ss=sections[st[6]];strings=data[ss[4]:ss[4]+ss[5]];entries=[SYMBOL.unpack_from(data,i)for i in range(st[4],st[4]+st[5],st[9]or SYMBOL.size)]
    rom=(m.R/'conker/conker.us.bin').read_bytes();assert m.sha(m.R/'conker/conker.us.bin')==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    rows=[]
    for name in names:
        symbol,=[s for s in entries if read_c_string(strings,s[0])==name];a=symbol[1];assert a==int(name[2:],16)
        backing=[]
        for sec in sections:
            if not sec[2]&2 or not sec[3]<=a<sec[3]+sec[5]:continue
            offset=a-sec[3];assert offset+4<=sec[5]
            row=dict(section=read_c_string(section_names,sec[0]),type='SHT_NOBITS'if sec[1]==8 else'SHT_PROGBITS'if sec[1]==1 else str(sec[1]),bytes=4)
            if sec[1]!=8:
                raw=data[sec[4]+offset:sec[4]+offset+4];row.update(bits=struct.unpack('>I',raw)[0],sha256=hashlib.sha256(raw).hexdigest())
                if row['section']=='.game_data':
                    off=0x2275e0+a-0x80082b20;assert raw==rom[off:off+4];row['ROM']=off
            backing.append(row)
        rows.append(dict(name=name,address=a,symbol_section=symbol[5],allocated_backing=backing))
    for name in names:
        row,=[r for r in rows if r['name']==name]
        if name=='D_800BE9F0':
            assert row['symbol_section']==65521 and row['allocated_backing']==[]
        else:assert len(row['allocated_backing'])==1 and row['allocated_backing'][0]['section']=='.game_data'
    floats={r['name']:r['allocated_backing'][0]['bits']for r in rows if r['name'].startswith('D_800966')}
    game,=[s for s in sections if read_c_string(section_names,s[0])=='.game_data'];offset=0x800a0938-game[3];palette=data[game[4]+offset:game[4]+offset+18];off=0x2275e0+0x800a0938-0x80082b20;assert len(palette)==18 and palette==rom[off:off+18]
    q=dict(bindings=rows,retail_float_bits=floats,retail_palette=list(palette),palette_bytes=18,mode_is_absolute_RAM_word_without_ELF_allocated_backing=True,absolute_symbols_are_not_assumed_unbacked=True,payload_bytes=72,initialized_payload_bytes=69,record_stride=52,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-bindings.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(dict(symbols=len(rows),backed_symbols=[r['name']for r in rows if r['allocated_backing']],retail_float_values={n:struct.unpack('>f',struct.pack('>I',v))[0]for n,v in floats.items()})),flush=True)
if __name__=='__main__':main()
