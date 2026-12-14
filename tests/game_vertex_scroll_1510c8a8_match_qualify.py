from tools.experiments.game_vertex_scroll_1510c8a8_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'selected-v12-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x1510C8A8
GUARDS=B/'conker/retail_word_patches.us.csv';TABLE='D_800A2CC0'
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
    dest=O/'qualification-v12.json';assert not dest.exists()
    assert json.loads((O/'baseline-qualified-v4.json').read_bytes())['passed']
    paths=evaluate(O/'selected-v12.c','selected-v12',True)
    text=(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN)
    original=assemble(text,'original-v12')
    truth,trefs=payload(original,FN);padded=paths['padded'];data,refs=payload(RAW,FN)
    assert (truth,trefs)==payload(padded,FN)
    assert truth==data and trefs=={k:[(t,TABLE if n=='.rodata'else n)for t,n in v]for k,v in refs.items()}
    assert {k for k,v in refs.items()if v[0][1]=='.rodata'}=={80,100}
    assert tuple(bound_blob(truth,trefs,SYMBOLS))==tuple(bound_blob(data,refs,{**SYMBOLS,'.rodata':SYMBOLS[TABLE]}))==struct.unpack('>151I',(O/'original-target.bin').read_bytes())
    def emit(obj,override=None,sym=None):
        return pg.emit_padded_assembly(obj,B/'conker/asm/138520.s',filename=OWNER,rodata_symbol=sym,word_patches_path=GUARDS,function_objects=override)
    ref=assemble(emit(BEFORE,{FN:original}),'reference-v12')
    fit=assemble(emit(RAW,sym=TABLE),'selected-v12-generated')
    assert ref.read_bytes()==fit.read_bytes()==padded.read_bytes()
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,rodata_symbol=TABLE,word_patches_path=GUARDS),'layout-v12')
    assert identities(layout)==identities(fit)
    assert same_functions(BEFORE,RAW,(FN,))==13
    assert same_functions(B/('conker/build/'+SOURCE+'.o'),ref,(FN,))==13
    assert normalized_pools(ref)==normalized_pools(O/'baseline-v4-padded.o') and normalized_pools(ref)['.rodata'] is None
    out,fs,_=parse_object(fit)
    assert fs[FN]['size']==604 and len(out)==fs[FN]['value']+616 and out[-12:]==bytes(12)
    old=list(csv.DictReader(GUARDS.read_text().splitlines()));assert not any(r['function']==FN for r in old)
    assert not (O/'selected-v12-stage0.log').read_bytes()
    row=dict(passed=True,original_substitution_whole_object_equal=True,both_padders_checked=True,owner_functions=14,unchanged_neighbors=13,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=0,direct=151,frame=104,alignment_words=3,exact_original_binding_count=len(trefs),float_at_original_address=True,duplicated_float=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
