"""Select only the qualified source and check both complete object padders."""
from tools.experiments.game_timed_palette_overlay_1517f564_match import *
import csv,io
from tools.experiments import game_timed_palette_overlay_1517f564_match as owner
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_actor_state_tick_integration import symbol_rows
OWNER='generated_1AC2F0'

def assemble(text,label):
    src,obj=O/(label+'.s'),O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True)
    (O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj

def emit(obj,kind,rules,**kwargs):
    if kind=='generated':return pg.emit_padded_assembly(obj,B/'conker/asm/1AC2F0.s',filename=OWNER,rodata_symbol='D_800A7280',word_patches_path=rules,**kwargs)
    return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',filename=OWNER,rodata_symbol='D_800A7280',word_patches_path=rules,**kwargs)
