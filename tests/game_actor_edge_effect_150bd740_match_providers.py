"""Pin the actual callback table, constructor and current caller before connection."""
from tools.experiments.game_actor_edge_effect_150bd740_match import *
import re
def main():
    dest=O/'providers-v16.json';folder=O/'providers-v16';assert not dest.exists()and not folder.exists();folder.mkdir()
    rom=(C/'conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes()
    assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    layout={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())};captures={}
    for row in csv.DictReader((B/'conker/progress.csv').open()):
        if row['function']=='function' or row['function']in layout:continue
        start=int(row['offset']);layout[row['function']]=dict(section=row['section'],filename=row['filename'],address=hex(start),end=hex(start+int(row['length'])))
    for name in ('func_150BD954','func_15171BF4','func_150ADA20'):
        row=layout[name];start,end=int(row['address'],0),int(row['end'],0)
        delta=0x15000000-0x2d4b0 if row['section']=='game' else 0x10000000
        blob=rom[start-delta:end-delta];p=folder/(name+'.bin');p.write_bytes(blob);at=elf_slot_offset(elf,start,len(blob))
        captures[name]=dict(address=hex(start),words=len(blob)//4,SHA256=sha(p),current_complete_slot_retail_exact=elf[at:at+len(blob)]==blob)
    table=rom[0x22f4c0:0x22f530];assert len(table)==112 and struct.unpack_from('>I',table,13*4)[0]==0x150bd954
    at=elf_slot_offset(elf,0x8008aa00,len(table));assert elf[at:at+len(table)]==table
    (folder/'constructor-table.bin').write_bytes(table)
    path=B/'conker/asm/data/22EF80.rodata.s';from_baseline=path.exists()
    if not from_baseline:path=R/'conker/asm/data/22EF80.rodata.s'
    source=path.read_text();block=source.split('dlabel D_8008AA00\n',1)[1].split('enddlabel D_8008AA00',1)[0]
    rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]{8}) ([0-9A-F]{8}) \*/',block);assert len(rows)==28
    assert struct.pack('>28I',*(int(w,16)for a,b,w in rows))==table
    snapshot=folder/'original-22EF80-rodata.s';snapshot.write_bytes(path.read_bytes())
    prior=B/'tools/tests/game_line_dispatch_1514c470_match_guest.py'
    text=prior.read_text();tree=ast.parse(text)
    names=('fp','Case','context','public','snapshot','effect','reference','Machine');parts=[]
    for name in names:
        node=next(n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name)
        part=ast.get_source_segment(text,node)
        if name=='Case':part='@dataclass(frozen=True)\n'+part.replace('index_seed:int=0','index_seed:int=0;context_address:int=0')
        if name=='context':part=part.replace('def context(c):return','def context(c):\n    if c.context_address:return c.context_address\n    return',1)
        parts.append(part)
    helper='''"""Pinned line oracle with an explicit current-parent context address."""
from tools.experiments.game_actor_edge_effect_150bd740_match import *
from dataclasses import dataclass,replace
import math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
ENTRY=0x1514c470;TABLE=0x8008aa00;CB=0x19010000;ALT=0x19010004;CTX=0x50000;MARK=0x60000
U=lambda v:v&0xffffffff
half=lambda v:((v&65535)^32768)-32768
'''+ '\n\n'.join(parts)+'\n'
    ast.parse(helper);p=O/'line_oracle_v16.py';assert not p.exists();p.write_text(helper)
    result=dict(passed=True,captures=captures,table_words=28,table_address='8008AA00',table_ROM='22F4C0',selected_index=13,selected_constructor='func_150BD954',table_SHA256=hashlib.sha256(table).hexdigest(),ASM_snapshot_SHA256=sha(snapshot),ASM_source_was_in_frozen_baseline=from_baseline,original_ROM_frozen_ELF_and_ASM_table_identical=True,
        pinned_unchanged_line_oracle_SHA256=sha(prior),derived_oracle_SHA256=sha(p),derived_change='explicit parent context address; selected existing reference and machine nodes only',source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
