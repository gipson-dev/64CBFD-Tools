"""Account for the forwarded register through the already installed void caller."""
from pathlib import Path
from tools.experiments import game_actor_texture_rotation_15062e24_packet as target_packet
import hashlib,json,re,struct
R=target_packet.ROOT;O=target_packet.OUT;
def main():
    target_packet.prepare()
    asm=(R/'conker/asm/49D30.s').read_text();name='func_1502378C';a=asm.index('glabel '+name+'\n');z=asm.index('endlabel '+name,a)+len('endlabel '+name);text=asm[a:z]+'\n';rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]+) \*/',text)
    rom=(R/'conker/conker.us.bin').read_bytes();body=b''.join(struct.pack('>I',int(w,16))for _,pc,w in rows)
    for off,pc,w in rows:assert struct.unpack_from('>I',rom,int(off,16))[0]==int(w,16)
    d=(R/'conker/build/conker.us.elf').read_bytes();h=struct.unpack_from('>16sHHIIIIIHHHHHH',d);sections=[struct.unpack_from('>10I',d,h[6]+i*h[11])for i in range(h[12])];entry=int(rows[0][1],16);section=next(s for s in sections if s[1]==1 and s[3]<=entry and entry+len(body)<=s[3]+s[5]);offset=section[4]+entry-section[3]
    assert d[offset:offset+len(body)]==body,'Installed outer caller is not literally original'
    source=(R/'conker/src/game/generated_49D30.c').read_text();assert 'void func_15061B4C(void);'in source and 'void func_1502378C(void)'in source and '        func_15061B4C();'in source
    sites=[m.start()for m in re.finditer(re.escape(struct.pack('>I',0x0d4186d3)),rom)if m.start()%4==0];assert sites==[0x50cec,0x78224],sites
    alternate=(R/'conker/asm/nonmatchings/game_77AD0/func_1504A730.s').read_text();alternate_rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]+) \*/',alternate)
    for off,pc,w in alternate_rows:assert struct.unpack_from('>I',rom,int(off,16))[0]==int(w,16)
    alt_code={int(pc,16):int(w,16)for off,pc,w in alternate_rows};assert [alt_code[p]for p in(0x1504ad74,0x1504ad78,0x1504ad7c,0x1504ad80)]==[0x0d4186d3,0,0x0d420319,0]
    assert (O/'func_1504A730-original.s').read_text()==alternate
    assert (O/'func_1504A730-original.bin').read_bytes()==b''.join(struct.pack('>I',int(w,16))for off,pc,w in alternate_rows)
    after=[(int(pc,16),int(w,16))for off,pc,w in rows if int(pc,16)>0x15023840]
    assert all((w>>26==35 and(w>>16&31)in(31,16,17,18,19,20))or w==0x03e00008 or w>>16==0x27bd for pc,w in after)
    assert (O/(name+'-original.s')).read_text()==text
    assert (O/(name+'-original.bin')).read_bytes()==body
    q=dict(outer_function=name,words=len(rows),all_original_words_equal_installed_ELF=True,parent_direct_JAL_sites=sites,parent_declared_void_in_installed_outer_C=True,outer_definition_declared_void=True,no_post_call_register_operand_uses=True,alternate_outer_function='func_1504A730',alternate_outer_words=len(alternate_rows),alternate_return_channels_overwritten_by_immediate_original_call='func_15080C64',physical_V0_F0_may_pass_unchanged_through_void_returns=True,current_void_contract_supported_by_installed_outer_C=True,historical_C_spelling_or_absence_of_computed_routes_claimed=False,source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (O/'outer-contract.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)

if __name__=='__main__':main()
