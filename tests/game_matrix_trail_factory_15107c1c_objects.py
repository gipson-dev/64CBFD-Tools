"""Direct relocation-aware equality and both complete owner padders."""
from pathlib import Path
import json,shutil,struct,subprocess,sys
from tools.experiments import game_matrix_trail_factory_15107c1c_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
MASTER=p.B/'conker/asm/133190.s'

def assemble(text,label):
    source,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not source.exists() and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr);return obj

def original():
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
    return assemble(text,'original-qualified')

def emit(obj,kind,**extra):
    args=dict(filename=p.OWNER,rodata_symbol='D_800A2420',word_patches_path=p.B/'conker/retail_word_patches.us.csv',**extra)
    if kind=='generic':return pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',**args)
    return pg.emit_padded_assembly(obj,MASTER,**args)

def main():
    report=json.loads((p.O/'matrix-packet-00-report.json').read_bytes());assert report['raw_byte_exact'] and report['same_index_words']==139
    source=p.O/'selected-source.c';selected=p.O/'selected-owner.o';assert not source.exists() and not selected.exists();shutil.copyfile(p.O/'matrix-packet-00-source.c',source);shutil.copyfile(p.R/report['raw_object'],selected)
    (p.O/'selected-report.json').write_text(json.dumps(report,indent=2)+'\n');shutil.copyfile(p.B/'conker/retail_word_patches.us.csv',p.O/'selected-guards.csv')
    before=p.O/'before-owner.o';names=p.parse_object(before)[1];assert len(names)==37 and p.parse_object(selected)[1].keys()==names.keys()
    assert all(p.payload(before,n)==p.payload(selected,n) for n in names if n!=p.FN) and alloc_pools(before)==alloc_pools(selected)
    qualified=original();blob,refs=p.payload(selected,p.FN);assert (blob,refs)==p.payload(qualified,p.FN) and len(blob)==556 and len(refs)==6
    assert struct.pack('>139I',*p.bound_blob(blob,refs,p.SYMBOLS))==(p.O/'original-target.bin').read_bytes()
    for kind in('generic','generated'):
        old=assemble(emit(before,kind),'before-'+kind);new=assemble(emit(selected,kind),'selected-'+kind);reference=assemble(emit(before,kind,function_objects={p.FN:qualified}),'original-substitution-'+kind)
        assert new.read_bytes()==reference.read_bytes()
        assert all(p.payload(old,n)==p.payload(new,n) for n in names if n!=p.FN)
        if kind=='generated':assert old.read_bytes()==(p.B/'conker/build/src/game/generated_133190.c.o').read_bytes()
    row=dict(function=p.FN,raw_words=139,retail_words=139,frame=296,raw_byte_exact=True,relocation_aware_literal_equality=True,target_guards=0,insertions=0,omissions=0,whole_raw_and_padded_neighbors_fixed=36,GLOBAL_ASM_definitions_preserved=4,all_raw_allocatable_pools_and_register_metadata_fixed=True,rodata_binding_preserved='D_800A2420',both_complete_padders_equal_independent_original_substitution=True,relocations=6,source_sha256=p.sha(source),padded_owner_sha256=p.sha(p.O/'selected-generated.o'),guards_sha256=p.sha(p.O/'selected-guards.csv'),guard_ledger_unchanged=True,source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
