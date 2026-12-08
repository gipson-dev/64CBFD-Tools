from tools.experiments.game_animation_event_walker_1506ad30_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
import io,csv
def assemble(text,label):
    s=O/(label+'.s');p=O/(label+'.o');assert not s.exists()and not p.exists();s.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(p),str(s)],cwd=C,capture_output=True,text=True)
    (O/(label+'-assembly.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr;return p
def emit(raw,guards,overrides=None):
    return pc.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=overrides)
def spec(rows):return ';'.join(kind+':'+name for kind,name in rows)if rows else '-'
def main():
    dest=O/'normalization-trial-v34.json';assert not dest.exists()
    raw=O/'candidate-v32-owner.o';baseline=O/'baseline-v19-owner.o'
    original=O/'original-v33.o';assert original.exists()
    data,ar=payload(raw,FN);truth,br=payload(original,FN);assert len(data)==len(truth)==580
    assert tuple(bound_blob(truth,br,SYMBOLS))==struct.unpack('>145I',(O/'original-target.bin').read_bytes())
    a,b=struct.unpack('>145I',data),struct.unpack('>145I',truth);head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())))
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\r\n'if head.endswith(b'\r\n')else'\n');rows=[]
    for i,(v,t)in enumerate(zip(a,b)):
        if v!=t or ar.get(i*4,[])!=br.get(i*4,[]):
            row=dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(v),replacement=hex(t),expected_relocations=spec(ar.get(i*4,[])),replacement_relocations=spec(br.get(i*4,[])),
              note='Private animation-event normalization trial; semantic and adoption gates pending',insert_after='',insert_after_relocations='',omit='false')
            writer.writerow(row);rows.append(row)
    assert len(rows)==62
    guards=O/'trial-guards-v34.csv';suffix=O/'trial-guard-suffix-v34.csv';assert not guards.exists()and not suffix.exists();suffix.write_bytes(out.getvalue().encode());guards.write_bytes(head+suffix.read_bytes())
    normalized=assemble(emit(raw,guards),'trial-normalized-v34')
    substitution=assemble(emit(baseline,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v34')
    assert normalized.read_bytes()==substitution.read_bytes();assert payload(normalized,FN)==(truth,br)
    n=same_functions(B/'conker/build/src/game_981E0.c.o',normalized,[FN]);assert n==327
    assert normalized_pools(normalized)==normalized_pools(B/'conker/build/src/game_981E0.c.o')
    result=dict(passed=True,exploratory_private_normalization_only=True,raw_words=145,frame=80,direct_words=83,guard_rows=62,insertions=0,omissions=0,
      full_padded_owner_equals_independent_original_substitution=True,unchanged_neighbors=n,pools_identical=True,prior_425_owner_guards_and_complete_prefix_preserved=guards.read_bytes().startswith(head),
      semantic_guest_native_caller_guard_rebase_image_and_production_validation_pending=True,prototype_and_SDK_alias_adoption_pending=True,
      source_installed=False,matching_credit=0,goal_status='active',files={p.name:sha(p)for p in(original,raw,normalized,substitution,guards,suffix)})
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='files'}),flush=True)
if __name__=='__main__':main()
