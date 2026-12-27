from pathlib import Path
import csv,json,re,struct,subprocess,os
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools import pad_generated_object as pg
r=Path(os.environ.get('CBFD_CONSUMER_ROOT',Path.cwd())).resolve();c=r/'conker';o=c/'build/game-attached-direction-151a87f8-screen';name='func_151A87F8'
assembly=(c/'asm/1D4E00.s').read_text();m=re.search(r'^glabel '+name+r'\n.*?^endlabel '+name+r'\s*$',assembly,re.M|re.S);assert m
(o/'retail.s').write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+m.group()+'\n.size '+name+',.-'+name+'\n')
subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(o/'retail.o'),str(o/'retail.s')],cwd=c,capture_output=True,check=True)
raw,refs=payload(o/'selected.o',name);assert len(raw)==552
assert len(refs) == 5
assert (raw, refs) == payload(o/'retail.o', name)
installed = c/'build/src/game/generated_1D4E00.c.o'
assert (raw, refs) == payload(installed, name)
manifest = c/'retail_word_patches.us.csv'
with manifest.open(newline='') as stream:
    assert all(row['function'] != name for row in csv.DictReader(stream))
(o/'padded.s').write_text(pg.emit_padded_assembly(
    o/'selected.o', c/'asm/1D4E00.s', filename='generated_1D4E00', word_patches_path=manifest))
subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(o/'padded.o'),str(o/'padded.s')],cwd=c,capture_output=True,check=True)
symbols={a[1]:a[2][1] for a in symbol_rows((c/'build/conker.us.elf').read_bytes())};words=bound_blob(*payload(o/'padded.o',name),symbols);truth=struct.unpack_from('>138I',(c/'conker.us.bin').read_bytes(),0x1d5ca8);assert tuple(words)==truth
elf = (c/'build/conker.us.elf').read_bytes()
start = elf_slot_offset(elf, 0x151A87F8, 552)
assert struct.unpack_from('>138I', elf, start) == truth
assert normalized_pools(o/'baseline.o')==normalized_pools(o/'selected.o')
neighbors=same_functions(c/'build/src/game/generated_1D4E00.c.o',o/'padded.o',(name,));assert neighbors==22
print(json.dumps(dict(raw_words=138,padded_words=138,guards=0,insertions=0,omissions=0,neighbors=neighbors,installed=True)),flush=True)
