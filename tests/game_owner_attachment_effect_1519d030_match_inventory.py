"""Freeze actual callees/callers and the source/ABI contract, without credit."""
from tools.experiments.game_owner_attachment_effect_1519d030_match import *
import re

SELECTED=O/'candidate-v44.c';CB='func_1519E464'
def definition(text,name):
    matches=list(re.finditer(r'^[A-Za-z_]\w*(?:\s*\*+\s*|\s+)'+re.escape(name)+r'\s*\([^;{}]*\)\s*\{',text,re.M));assert len(matches)==1,(name,len(matches));start=matches[0].start();opening=text.index('{',start);depth=0
    for m in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|[{}]',text[opening:]):
        if m[0]=='{':depth+=1
        elif m[0]=='}':
            depth-=1
            if not depth:return text[start:opening+m.end()]
    raise AssertionError(name)
def prefix():
    text=SELECTED.read_text();pos=text.index('void func_1519CF70(');return text[:pos]
def main():
    dest=O/'inventory-v35.json';assert not dest.exists()and json.loads((O/'objects-v34.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];elf=(B/'conker/build/conker.us.elf').read_bytes();out=O/'inventory-v35';out.mkdir(exist_ok=True)
    specs=[(FN,0x1519d030,132),(CB,0x1519e464,67),('func_1519E304',0x1519e304,46),('func_1519E3BC',0x1519e3bc,42),('func_15147A80',0x15147a80,115),('func_15143134',0x15143134,98),('func_1514ED3C',0x1514ed3c,20),('func_1514EC1C',0x1514ec1c,49),('memcpy',0x10022ec0,11)]
    records=[]
    for name,address,n in specs:
        off=address-0x15000000+0x2d4b0 if address>=0x15000000 else address-0x10000000;data=rom[off:off+n*4];assert len(data)==n*4
        if name!=FN:at=elf_slot_offset(elf,address,len(data));assert elf[at:at+len(data)]==data,(name,'Existing provider/caller differs from original')
        p=out/(name+'.bin')
        if p.exists():assert p.read_bytes()==data,name
        else:p.write_bytes(data)
        records.append(dict(name=name,entry=hex(address),ROM=hex(off),words=n,SHA256=hashlib.sha256(data).hexdigest(),current_code_literal_original=name!=FN))
    def hits(word):
        needle=struct.pack('>I',word);at=rom.find(needle);found=[]
        while at!=-1:
            if at%4==0:found.append(at)
            at=rom.find(needle,at+1)
        return found
    calls=hits(0x0c000000|((0x1519d030>>2)&0x3ffffff));pointers=hits(0x1519d030);assert len(calls)==4 and not pointers,dict(calls=[hex(v)for v in calls],pointers=[hex(v)for v in pointers])
    original_sites=[]
    for owner in('1CA420','50D80'):
        source=(B/('conker/asm/'+owner+'.s')).read_text()
        for m in re.finditer(r'/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/\s*jal\s+func_1519D030\b',source):original_sites.append(dict(source='conker/asm/'+owner+'.s',ROM=int(m[1],16),site=int(m[2],16)))
    assert sorted(calls)==sorted(r['ROM']for r in original_sites)
    texts={n:(B/n).read_text()for n in('conker/src/game/generated_174BF0.c','conker/src/game_16EE20.c','conker/src/game/generated_179F30.c')}
    providers={name:definition(texts[n],name).split('{',1)[0].strip()for name,n in(('func_15147A80','conker/src/game/generated_174BF0.c'),('func_15143134','conker/src/game_16EE20.c'),('func_1514ED3C','conker/src/game/generated_179F30.c'),('func_1514EC1C','conker/src/game/generated_179F30.c'))}
    assert providers['func_1514EC1C']=='s32 func_1514EC1C(s32 object, s32 ownerAddress, s16 key)'and providers['func_1514ED3C']=='s32 func_1514ED3C(GameListNode *node, s32 key, GameListNode **result)'
    linkwords=struct.unpack('>49I',(out/'func_1514EC1C.bin').read_bytes());assert linkwords[:4]==(0x27bdffe0,0xafbf0014,0xafa60028,0x00a03825)
    sdk=(B/'conker/include/structs.h').read_text();assert 'struct255 *unk1D4;'in sdk and 'u8  pad2F0[0x8];'in sdk and 'u8  unique_id;'in sdk
    selected=SELECTED.read_text();assert '(s32)record, NULL)'in selected and 'func_1514EC1C((s32)effect, (s32)payload->owner, 0x10);'in selected
    result=dict(passed=True,function=FN,root_API='u8*(u8*,s32,s16,u8,u8,s32)',source=SOURCE,selected_source=SELECTED.name,selected_SHA256=sha(SELECTED),raw_SHA256=sha(O/'candidate-v44-owner.o'),root_words=132,root_frame=200,source_callees=providers,original_programs=records,whole_ROM_literal_JAL_sites=original_sites,whole_ROM_literal_pointer_occurrences=0,computed_callers_not_excluded=True,constructor_registered_as_callback_not_claimed=True,actual_link_provider_uses_three_arguments=True,original_incoming_a3_overwritten_before_any_read_at_word3=True,actual_SDK_matrix_pointer_type='struct255*',matrix_stride=64,SDK_unknown_list_padding_unchanged=True,list_cell_type_matches_actual_provider='GameListNode*',copied_payload_bytes=96,factory_request_bytes=28,preset_stride_bytes=64,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('source_callees','original_programs')}),flush=True)
if __name__=='__main__':main()
