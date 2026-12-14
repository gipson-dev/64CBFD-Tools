from tools.experiments.game_actor_effect_bursts_150be494_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'selected-v31-owner.o';BEFORE=O/'baseline-v9-owner.o';ENTRY=0x150BE494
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



from collections import Counter
FLOAT='func_150BE2E8'
def emit(obj,guards,flt,replacement=None,layout=False):
    overrides={FLOAT:flt}
    if replacement:overrides[FN]=replacement
    if layout:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=overrides)
    return pg.emit_padded_assembly(obj,B/'conker/asm/EB340.s',filename=OWNER,word_patches_path=guards,function_objects=overrides)
def rows(pair):
    data,rs=pair
    assert len(data)==952 and len(rs)==43 and all(len(r)==1 for r in rs.values())
    return [(w,tuple(rs.get(i*4,())))for i,w in enumerate(struct.unpack('>238I',data))]
def schedule(raw,original):
    a,b=rows(original),rows(raw)
    assert Counter(a)==Counter(b)
    order=list(range(238))
    for dst,src in [(152,154),(156,158),(160,162),(164,183),(205,206)]:order.insert(dst,order.pop(src))
    assert a==[b[i] for i in order]
    delta=[i for i in range(238)if a[i]!=b[i]]
    assert len(delta)==31 and sum(bool(a[i][1])for i in delta)==12
    def reloc(r):return ':'.join(r[0]) if r else '-'
    return ''.join(f'{OWNER},{FN},0x{i*4:X},0x{b[i][0]:08x},0x{a[i][0]:08x},{reloc(b[i][1])},{reloc(a[i][1])},Restore independent argument setup order for the actor effect trails,,,false\n' for i in delta).encode()
def main():
    dest=O/'qualification-v31.json';assert not dest.exists()
    assert json.loads((O/'baseline-qualified-v9.json').read_bytes())['passed']
    paths=evaluate(O/'selected-v29.c','selected-v31',True)
    text=(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN)
    original=assemble(text,'original-v31')
    truth,trefs=payload(original,FN);padded=paths['padded'];data,refs=payload(RAW,FN)
    assert (truth,trefs)==payload(padded,FN)
    assert BEFORE_GUARDS.read_bytes()+schedule((data,refs),(truth,trefs))==GUARDS.read_bytes()
    assert sum(items[0][0]=='R_MIPS_26' for items in refs.values())==7
    assert tuple(bound_blob(truth,trefs,SYMBOLS))==struct.unpack('>238I',(O/'original-target.bin').read_bytes())
    ref=assemble(emit(BEFORE,BEFORE_GUARDS,O/'baseline-v9-float.o',original),'reference-v31')
    fit=assemble(emit(RAW,GUARDS,paths['float']),'selected-v31-generated')
    assert ref.read_bytes()==fit.read_bytes()==padded.read_bytes()
    layout=assemble(emit(RAW,GUARDS,paths['float'],layout=True),'layout-v31')
    assert identities(layout)==identities(fit)
    assert same_functions(BEFORE,RAW,(FN,))==7 and same_functions(O/'baseline-v9-float.o',paths['float'],(FN,))==7
    assert same_functions(B/('conker/build/'+SOURCE+'.o'),ref,(FN,))==7
    assert normalized_pools(ref)==normalized_pools(O/'baseline-v9-padded.o')
    out,fs,_=parse_object(fit)
    assert fs[FN]['size']==952 and out[fs[FN]['value']+952:]==bytes(4),(len(out),fs[FN])
    old=list(csv.DictReader(BEFORE_GUARDS.read_text().splitlines()));assert not any(r['function']==FN for r in old)
    for i in range(4):assert not (O/f'selected-v31-stage{i}.log').read_bytes()
    row=dict(passed=True,original_substitution_whole_object_equal=True,both_padders_checked=True,owner_functions=8,unchanged_neighbors=7,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=31,direct=207,normalized_words=238,frame=352,alignment_words=1,exact_original_binding_count=len(trefs),all_7_JALs_verified=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
