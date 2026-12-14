from tools.experiments.game_preset_emitter_15150400_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'selected-v31-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x15150400
BEFORE_GUARDS=B/'conker/retail_word_patches.us.csv';GUARDS=O/'selected-guards-v19.csv'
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
    assert (data,refs)==payload(paths['compiler'],FN) and trefs==refs
    assert len(data)==len(truth)==1036 and data[:128]==truth[:128] and data[132:]==truth[132:]
    assert data[128:132]==bytes.fromhex('30b8ffff') and truth[128:132]==bytes.fromhex('00a0c025') and 128 not in refs
    assert truth[92:128]==bytes.fromhex('920e0058 3c010001 240900ff 31cf0001 11e00003 240a0002 10000002 24050800 00002825')
    for flag in range(256):
        mode=0x800 if flag&1 else 0
        assert (mode&65535)==(mode|0)==mode
    assert ((0x10000&65535)!=(0x10000|0))
    assert len(refs)==19 and all(len(items)==1 for items in refs.values())
    assert sum(items[0][0]=='R_MIPS_26' for items in refs.values())==19
    assert tuple(bound_blob(truth,trefs,SYMBOLS))==struct.unpack('>259I',(O/'original-target.bin').read_bytes())
    def emit(obj,override=None,sym=None):
        return pg.emit_padded_assembly(obj,B/'conker/asm/17CAF0.s',filename=OWNER,rodata_symbol=sym,word_patches_path=BEFORE_GUARDS if override else GUARDS,function_objects=override)
    ref=assemble(emit(BEFORE,{FN:original}),'reference-v31')
    fit=assemble(emit(RAW),'selected-v31-generated')
    assert ref.read_bytes()==fit.read_bytes()==padded.read_bytes()
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'layout-v31')
    assert identities(layout)==identities(fit)
    assert same_functions(BEFORE,RAW,(FN,))==40
    assert same_functions(B/('conker/build/'+SOURCE+'.o'),ref,(FN,))==40
    assert normalized_pools(ref)==normalized_pools(O/'baseline-v4-padded.o')
    out,fs,_=parse_object(fit)
    assert fs[FN]['size']==1036 and fs['func_1515080C']['value']==fs[FN]['value']+1036
    old=list(csv.DictReader(BEFORE_GUARDS.read_text().splitlines()));assert not any(r['function']==FN for r in old)
    assert not (O/'selected-v31-stage1.log').read_bytes()
    row=dict(passed=True,original_substitution_whole_object_equal=True,both_padders_checked=True,owner_functions=41,unchanged_neighbors=40,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=1,direct=258,normalized_words=259,flag_values_verified=256,frame=240,alignment_words=0,exact_original_binding_count=len(trefs),all_19_JALs_verified=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
