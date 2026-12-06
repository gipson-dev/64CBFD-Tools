"""Literal C/assembly binding equality and both complete owner padders, without guards."""
from tools.experiments.game_sampled_sprite_emitter_15109c20_match import *
import shutil
from tools import pad_generated_object as pg
sys.modules['pad_generated_object'] = pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools

def assemble(text,label):
    src,obj=O/(label+'.s'),O/(label+'.o')
    assert not src.exists() and not obj.exists()
    src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True)
    (O/(label+'-as.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj

def original():
    obj=O/'original-qualified-v9.o'
    if not obj.exists():
        text='.include "macro.inc"\n.set noat\n.set noreorder\n.text\n.type '+FN+',@function\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n'
        obj=assemble(text,'original-qualified-v9')
    return obj

def emit(obj,kind,**kw):
    args=dict(filename=OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv',**kw)
    return (pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**args) if kind=='generic'
            else pg.emit_padded_assembly(obj,B/'conker/asm/1368C0.s',**args))

def main():
    report=json.loads((O/'candidate-v6-report.json').read_bytes())
    assert report['raw_byte_exact'] and not report['changed_raw_neighbors']
    source=O/'candidate-v6-source.c'; selected=O/'selected-owner-v9.o'
    assert not selected.exists()
    shutil.copyfile(R/report['raw_object'],selected)
    shutil.copyfile(source,O/'selected-source-v9.c')
    before=O/'before-owner.o'; names=parse_object(before)[1]
    assert len(names)==10 and set(names)==set(parse_object(selected)[1])
    assert payload(selected,FN)==payload(original(),FN)
    blob,refs=payload(selected,FN)
    assert len(blob)==692 and len(refs)==37
    assert struct.pack('>173I',*bound_blob(blob,refs,SYMBOLS))==(O/'original-target.bin').read_bytes()
    assert all(payload(before,n)==payload(selected,n) for n in names if n!=FN)
    assert alloc_pools(before)==alloc_pools(selected), 'Unexpected raw allocation/metadata delta'
    ri=struct.unpack('>6I',alloc_pools(selected)['.reginfo'][4])
    for kind in ('generic','generated'):
        a=assemble(emit(before,kind),'before-v9-'+kind)
        b=assemble(emit(selected,kind),'selected-v9-'+kind)
        ref=assemble(emit(before,kind,function_objects={FN:original()}),'original-v9-substitution-'+kind)
        assert b.read_bytes()==ref.read_bytes()
        assert all(payload(a,n)==payload(b,n) for n in names if n!=FN)
        assert alloc_pools(a)==alloc_pools(b)
        if kind=='generated': assert a.read_bytes()==(B/'conker/build/src/game/generated_1368C0.c.o').read_bytes()
    row=dict(function=FN,raw_words=173,retail_words=173,frame=168,direct_words=173,guards=0,
             all_raw_words_bindings_and_37_relocation_positions_equal_original=True,
             raw_and_padded_allocatable_nontext_and_register_metadata_fixed=True,
             raw_reginfo=list(map(hex,ri)),whole_raw_and_padded_neighbors_fixed=9,
             both_complete_padders_equal_independent_original_substitution=True,
             source_sha256=sha(O/'selected-source-v9.c'),padded_owner_sha256=sha(O/'selected-v9-generated.o'),
             guard_manifest_sha256=sha(B/'conker/retail_word_patches.us.csv'),
             no_guard_manifest_change=True,source_installed=False,matching_credit=0)
    (O/'objects-qualification-v9.json').write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps(row),flush=True)

if __name__=='__main__': main()
