from tools.experiments.game_elevated_effect_bursts_150f1d10_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'selected-v31-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x150F1D10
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
    assert len(trefs)==35 and data[:356]==truth[:356] and data[364:]==truth[364:]
    assert trefs==refs and all(len(v)==1 for v in refs.values())
    assert len(data)==len(truth)==992
    assert tuple(bound_blob(truth,trefs,SYMBOLS))==struct.unpack('>248I',(O/'original-target.bin').read_bytes())
    for m,expected in ((data,0x5c),(truth,0x58)):
        w=struct.unpack('>248I',m)
        assert w[0]==0x27bdff10 and w[-1]==0x27bd00f0
        assert refs[88*4]==[('R_MIPS_26','func_150ADA20')]
        assert w[89:91]==(0xe7a00000|expected,0xc7b20000|expected)
        stack=[(i,v>>26,v&65535)for i,v in enumerate(w) if (v>>21)&31==29]
        assert [(i,d)for i,op,d in stack if 0x58<=d<0x60]==[(89,expected),(90,expected)]
        assert all(op in (9,35,43,49,57,41,40)for i,op,d in stack),stack
        assert [d for i,op,d in stack if op==9 and i not in (0,247)]==[0xe4,0xa4,0x9c,0x68,0x60]
    assert [i for i,(a,b) in enumerate(zip(data,truth)) if a!=b]==[359,363]
    assert sum(items[0][0]=='R_MIPS_26' for items in refs.values())==11
    def emit(obj,override=None,guard=GUARDS):
        return pg.emit_padded_assembly(obj,B/'conker/asm/11C2B0.s',filename=OWNER,word_patches_path=guard,function_objects=override)
    ref=assemble(emit(BEFORE,{FN:original},BEFORE_GUARDS),'reference-v31')
    fit=assemble(emit(RAW),'selected-v31-generated')
    assert ref.read_bytes()==fit.read_bytes()==padded.read_bytes()
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'layout-v31')
    assert identities(layout)==identities(fit)
    assert same_functions(BEFORE,RAW,(FN,))==43
    assert same_functions(B/('conker/build/'+SOURCE+'.o'),ref,(FN,))==43
    assert normalized_pools(ref)==normalized_pools(O/'baseline-v4-padded.o')
    out,fs,_=parse_object(fit)
    assert fs[FN]['size']==992 and fs['func_150F20F0']['value']==fs[FN]['value']+992
    old=list(csv.DictReader(BEFORE_GUARDS.read_text().splitlines()));assert not any(r['function']==FN for r in old)
    assert GUARDS.read_bytes().startswith(BEFORE_GUARDS.read_bytes())
    stale=[]
    for offset in (356,360):
        wrong=O/f'stale-v11-{offset}.csv'
        exp=struct.unpack_from('>I',data,offset)[0]
        orig=GUARDS.read_bytes()
        token=f'{FN},0x{offset:X},0x{exp:08x},'.encode();assert orig.count(token)==1
        with wrong.open('xb')as f:f.write(orig.replace(token,f'{FN},0x{offset:X},0x{exp^1:08x},'.encode()))
        try:emit(RAW,guard=wrong)
        except ValueError as e:
            assert 'stale word patch for '+FN in str(e)
            stale.append(str(e))
        else:raise AssertionError('accepted wrong guard')
    for i in range(3):assert not (O/f'selected-v31-stage{i}.log').read_bytes()
    row=dict(passed=True,original_substitution_whole_object_equal=True,both_padders_checked=True,owner_functions=44,unchanged_neighbors=43,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=2,direct=246,normalized_words=248,frame=240,alignment_words=0,exact_original_binding_count=len(trefs),all_11_JALs_verified=True,stale_controls=stale,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
