from pathlib import Path
import csv,io,json,struct,subprocess,os
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools import pad_generated_object as pg
r=Path(os.environ.get('CBFD_CONSUMER_ROOT',Path.cwd())).resolve();c=r/'conker';o=c/'build/game-direction-subdivide-151a8340-screen';name='func_151A8340'
assembly=(c/'asm/1D4E00.s').read_text();a=assembly.index('glabel '+name+'\n');z=assembly.index('endlabel '+name,a)+len('endlabel '+name)
(o/'retail.s').write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+assembly[a:z]+'\n.size '+name+',.-'+name+'\n')
subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(o/'retail.o'),str(o/'retail.s')],cwd=c,capture_output=True,check=True)
raw,refs=payload(o/'selected.o',name)
assert len(raw)==544 and len(refs)==3
assert (raw,refs)==payload(o/'retail.o',name)==payload(c/'build/src/game/generated_1D4E00.c.o',name)
words=struct.unpack('>136I',raw)
assert words[0]==0x27bdff88 and words[56:59]==(0x46128781,0x0c000000,0)
assert refs[0xe4]==[('R_MIPS_26','func_150ADA68')]
original=(c/'retail_word_patches.us.csv').read_bytes()
assert not any(x['function']==name for x in csv.DictReader(io.StringIO(original.decode())))
(o/'proposed-guards.csv').write_bytes(original)
(o/'guarded.s').write_text(pg.emit_padded_assembly(o/'selected.o',c/'asm/1D4E00.s',filename='generated_1D4E00',word_patches_path=o/'proposed-guards.csv'))
subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(o/'guarded.o'),str(o/'guarded.s')],cwd=c,capture_output=True,check=True)
sy={a[1]:a[2][1] for a in symbol_rows((c/'build/conker.us.elf').read_bytes())};truth=struct.unpack_from('>136I',(c/'conker.us.bin').read_bytes(),0x1d57f0);assert tuple(bound_blob(*payload(o/'guarded.o',name),sy))==truth
assert normalized_pools(o/'baseline.o')==normalized_pools(o/'selected.o');assert same_functions(c/'build/src/game/generated_1D4E00.c.o',o/'guarded.o',(name,))==22
assert payload(o/'baseline.o','func_151A7A90')==payload(o/'selected.o','func_151A7A90')
print(json.dumps(dict(raw_words=136,padded_words=136,guards=0,inserted_noops=0,omissions=0,neighbors=22,parent_unchanged=True,installed=True)),flush=True)
