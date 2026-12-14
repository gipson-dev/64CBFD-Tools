from tools.experiments.game_actor_sound_spray_151d22b0_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'selected-v31-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x151D22B0
BEFORE_GUARDS=B/'conker/retail_word_patches.us.csv';GUARDS=O/'selected-guards-v11.csv'
def assemble(text,label):
    src=O/(label+'.s');obj=O/(label+'.o')
    assert not src.exists() and not obj.exists()
    src.write_text(text)
    cmd=['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',obj.relative_to(C).as_posix(),src.relative_to(C).as_posix()]
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True)
    (O/(label+'-assembly.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj

def identities(p):
    text,fs,rs=parse_object(p)
    return {n:dict(body=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),size=f['size'],refs={str(at-f['value']):[list(v)for v in rows]for at,rows in rs.items()if f['value']<=at<f['value']+f['size']})for n,f in fs.items()}



from collections import Counter
def main():
    dest=O/'qualification-v31.json';assert not dest.exists()
    assert json.loads((O/'map-v2.json').read_bytes())['passed']
    paths=evaluate(O/'selected-v29.c','selected-v31',True)
    text=(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN)
    original=assemble(text,'original-v31')
    truth,trefs=payload(original,FN);padded=paths['padded'];data,refs=payload(RAW,FN)
    assert (truth,trefs)==payload(padded,FN)
    assert (data,refs)==(truth,trefs) and len(refs)==35 and all(len(v)==1 for v in refs.values())
    assert len(data)==1036
    assert tuple(bound_blob(truth,trefs,SYMBOLS))==struct.unpack('>259I',(O/'original-target.bin').read_bytes())
    assert sum(items[0][0]=='R_MIPS_26' for items in refs.values())==7
    def emit(obj,override=None,guard=GUARDS):
        return pg.emit_padded_assembly(obj,B/'conker/asm/1FA770.s',filename=OWNER,word_patches_path=guard,function_objects=override)
    ref=assemble(emit(BEFORE,{FN:original},BEFORE_GUARDS),'reference-v31')
    fit=assemble(emit(RAW),'selected-v31-generated')
    assert ref.read_bytes()==fit.read_bytes()==padded.read_bytes()
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'layout-v31')
    assert identities(layout)==identities(fit)
    assert same_functions(BEFORE,RAW,(FN,))==51
    assert same_functions(B/('conker/build/'+SOURCE+'.o'),ref,(FN,))==51
    assert normalized_pools(ref)==normalized_pools(O/'baseline-v4-padded.o')
    out,fs,_=parse_object(fit)
    assert fs[FN]['size']==1036 and fs[FN]['value']+1040==len(out) and out[-4:]==bytes(4),(fs[FN],len(out))
    old=list(csv.DictReader(BEFORE_GUARDS.read_text().splitlines()));assert not any(r['function']==FN for r in old)
    assert GUARDS.read_bytes()==BEFORE_GUARDS.read_bytes()
    for i in (1,2):assert not (O/f'selected-v31-stage{i}.log').read_bytes()
    def warnings(name):
        s=(O/(name+'-stage0.log')).read_text()
        lines=[v for v in s.splitlines()if v.startswith('cfe:')]
        assert all(('Warning 712:' in v or ('Warning 513:' in v and name=='baseline-v4'))for v in lines)
        return [v.split(', line ')[-1]for v in lines if 'Warning 712:' in v]
    assert len(warnings('selected-v31'))==6 and warnings('baseline-v4')==warnings('selected-v31')
    row=dict(passed=True,original_substitution_whole_object_equal=True,both_padders_checked=True,owner_functions=52,unchanged_neighbors=51,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=0,direct=259,normalized_words=259,frame=408,alignment_words=1,exact_original_binding_count=len(trefs),all_7_JALs_verified=True,preexisting_pointer_warnings=6,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
