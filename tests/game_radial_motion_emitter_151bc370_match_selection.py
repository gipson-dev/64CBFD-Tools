"""Private full-owner scheduling normalization, independently assembled reference."""
from tools.experiments.game_radial_motion_emitter_151bc370_match import *
from tools import pad_generated_object as pg
import csv, io

def assemble(text, label):
    s=O/(label+'.s'); p=O/(label+'.o')
    assert not s.exists() and not p.exists()
    s.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(p),str(s)],cwd=C,capture_output=True,text=True)
    (O/(label+'-assembly.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0,q.stderr
    return p

def emit(raw, guards, overrides=None):
    return pg.emit_padded_assembly(raw,B/'conker/asm/1E73B0.s',function_objects=overrides,word_patches_path=guards,filename=OWNER)

def spec(rows):
    return ';'.join(kind+':'+name for kind,name in rows) if rows else '-'

def main():
    dest=O/'normalization-v21.json'; assert not dest.exists()
    raw=O/'candidate-v19-owner.o'; baseline=O/'baseline-v9-owner.o'
    original=assemble((O/'original-target.s').read_text()+'\n.type '+FN+', @function\n.size '+FN+', .-'+FN+'\n','original-v21')
    data,ar=payload(raw,FN); truth,br=payload(original,FN)
    assert len(data)==len(truth)==528
    assert tuple(bound_blob(truth,br,SYMBOLS))==struct.unpack('>132I',(O/'original-target.bin').read_bytes())
    a,b=struct.unpack('>132I',data),struct.unpack('>132I',truth)
    head=(B/'conker/retail_word_patches.us.csv').read_bytes()
    fields=next(csv.reader(io.StringIO(head.decode())))
    out=io.StringIO(newline=''); writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\r\n' if head.endswith(b'\r\n') else '\n'); rows=[]
    for i,(v,t) in enumerate(zip(a,b)):
        if v!=t or ar.get(i*4,[])!=br.get(i*4,[]):
            row=dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(v),replacement=hex(t),expected_relocations=spec(ar.get(i*4,[])),replacement_relocations=spec(br.get(i*4,[])),
                note='Normalize independent radial-motion emitter load and floating-point scheduling',insert_after='',insert_after_relocations='',omit='false')
            writer.writerow(row); rows.append(row)
    assert len(rows)==20
    guards=O/'trial-guards-v21.csv'; suffix=O/'trial-guard-suffix-v21.csv'
    assert not guards.exists() and not suffix.exists()
    suffix.write_bytes(out.getvalue().encode()); guards.write_bytes(head+suffix.read_bytes())
    normalized=assemble(emit(raw,guards),'normalized-v21')
    substitution=assemble(emit(baseline,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v21')
    assert normalized.read_bytes()==substitution.read_bytes()
    assert payload(normalized,FN)==(truth,br)
    before=B/'conker/build/src/game/generated_1E73B0.c.o'
    assert same_functions(before,normalized,[FN])==56
    assert normalized_pools(normalized)==normalized_pools(before)
    result=dict(passed=True,private_only=True,raw_words=132,frame=144,direct_words=112,guard_rows=20,insertions=0,omissions=0,
        full_padded_owner_equals_independent_original_substitution=True,unchanged_neighbors=56,pools_identical=True,prior_owner_guards=332,
        complete_guard_prefix_preserved=guards.read_bytes().startswith(head),source_installed=False,matching_credit=0,goal_status='active',
        files={p.name:sha(p) for p in (original,raw,normalized,substitution,guards,suffix)})
    dest.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__': main()
