from tools.experiments.game_point_selector_1515080c_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'selected-v31-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x1515080C
GUARDS=B/'conker/retail_word_patches.us.csv'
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



def main():
    dest=O/'qualification-v31.json';assert not dest.exists()
    assert json.loads((O/'baseline-qualified-v4.json').read_bytes())['passed']
    paths=evaluate(O/'selected-v29.c','selected-v31',True)
    text=(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN)
    original=assemble(text,'original-v31')
    truth,trefs=payload(original,FN);padded=paths['padded'];data,refs=payload(RAW,FN)
    assert (truth,trefs)==payload(padded,FN)
    assert (truth,trefs)==(data,refs)==payload(paths['compiler'],FN)
    assert len(refs)==21 and all(len(items)==1 for items in refs.values())
    assert sum(items[0][0]=='R_MIPS_26' for items in refs.values())==19
    assert refs[188]==[('R_MIPS_HI16','D_800A5FF8')]and refs[192]==[('R_MIPS_LO16','D_800A5FF8')]
    assert tuple(bound_blob(truth,trefs,SYMBOLS))==struct.unpack('>324I',(O/'original-target.bin').read_bytes())
    def emit(obj,override=None,sym=None):
        return pg.emit_padded_assembly(obj,B/'conker/asm/17CAF0.s',filename=OWNER,rodata_symbol=sym,word_patches_path=GUARDS,function_objects=override)
    ref=assemble(emit(BEFORE,{FN:original}),'reference-v31')
    fit=assemble(emit(RAW),'selected-v31-generated')
    assert ref.read_bytes()==fit.read_bytes()==padded.read_bytes()
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'layout-v31')
    assert identities(layout)==identities(fit)
    assert same_functions(BEFORE,RAW,(FN,))==40
    assert same_functions(B/('conker/build/'+SOURCE+'.o'),ref,(FN,))==40
    assert normalized_pools(ref)==normalized_pools(O/'baseline-v4-padded.o')
    out,fs,_=parse_object(fit)
    assert fs[FN]['size']==1296 and fs['func_15150D1C']['value']==fs[FN]['value']+1296
    old=list(csv.DictReader(GUARDS.read_text().splitlines()));assert not any(r['function']==FN for r in old)
    assert not (O/'selected-v31-stage1.log').read_bytes()
    row=dict(passed=True,original_substitution_whole_object_equal=True,both_padders_checked=True,owner_functions=41,unchanged_neighbors=40,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=0,direct=324,frame=288,alignment_words=0,exact_original_binding_count=len(trefs),all_19_JALs_verified=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
