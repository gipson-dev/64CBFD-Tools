from pathlib import Path
import csv,re,struct,subprocess,json
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools import pad_generated_object as pg
root=Path(__import__('os').environ.get('CBFD_CONSUMER_ROOT',Path(__file__).resolve().parents[2])).resolve();out=root/'conker/build/game-random-emitter-151a91ac-screen';conker=root/'conker';name='func_151A91AC';asm=(conker/'asm/1D4E00.s').read_text();m=re.search(r'^glabel '+name+r'\n.*?^endlabel '+name+r'\s*$',asm,re.M|re.S);assert m
retail=out/'retail.s';obj=out/'retail.o';retail.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+m.group()+'\n.size '+name+',.-'+name+'\n')
p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj.relative_to(conker)),str(retail.relative_to(conker))],cwd=conker,capture_output=True,text=True);assert p.returncode==0,p.stderr
raw,refs=payload(out/'selected.o',name);desired,drefs=payload(obj,name);assert len(raw)==len(desired)==368
assert raw == desired and refs == drefs, 'Emitter must match before padding'
guards = conker / 'retail_word_patches.us.csv'
with guards.open() as stream:
    assert not any(row['function'] == name for row in csv.DictReader(stream))
padded=out/'guarded.s';padded.write_text(pg.emit_padded_assembly(out/'selected.o',conker/'asm/1D4E00.s',filename='generated_1D4E00',word_patches_path=guards));paddedobj=out/'guarded.o'
p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(paddedobj.relative_to(conker)),str(padded.relative_to(conker))],cwd=conker,capture_output=True,text=True);assert p.returncode==0,p.stderr
symbols={r[1]:r[2][1] for r in symbol_rows((conker/'build/conker.us.elf').read_bytes())};words=bound_blob(*payload(paddedobj,name),symbols);truth=struct.unpack_from('>92I',(conker/'conker.us.bin').read_bytes(),0x1d665c);assert tuple(words)==truth
base=conker/'build/src/game/generated_1D4E00.c.o';neighbors=same_functions(base,paddedobj,(name,));assert normalized_pools(out/'baseline.o')==normalized_pools(out/'selected.o');print(json.dumps(dict(guard_rows=0,raw_words=92,padded_neighbors=neighbors,words=len(words),compiler_only=True)),flush=True)
