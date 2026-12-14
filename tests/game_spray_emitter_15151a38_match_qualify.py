from tools.experiments.game_spray_emitter_15151a38_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'selected-v41-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x15151A38
PRIOR=B/'conker/retail_word_patches.us.csv';GUARDS=O/'selected-guards-v19.csv'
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
    dest=O/'qualification-v41.json';assert not dest.exists()
    assert json.loads((O/'baseline-qualified-v4.json').read_bytes())['passed']
    paths=evaluate(O/'selected-v19.c','selected-v41',True)
    text=(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN)
    original=assemble(text,'original-v41')
    truth,trefs=payload(original,FN);padded=paths['padded'];data,refs=payload(RAW,FN)
    assert (truth,trefs)==payload(padded,FN)
    assert (truth,trefs)==(data,refs)==payload(paths['compiler'],FN)
    assert len(refs)==14 and all(len(items)==1 and items[0][0]=='R_MIPS_26' for items in refs.values())
    assert tuple(bound_blob(truth,trefs,SYMBOLS))==struct.unpack('>205I',(O/'original-target.bin').read_bytes())
    def emit(obj,override=None,sym=None):
        return pg.emit_padded_assembly(obj,B/'conker/asm/17CAF0.s',filename=OWNER,rodata_symbol=sym,word_patches_path=PRIOR if override else GUARDS,function_objects=override)
    ref=assemble(emit(BEFORE,{FN:original}),'reference-v41')
    fit=assemble(emit(RAW),'selected-v41-generated')
    assert ref.read_bytes()==fit.read_bytes()==padded.read_bytes()
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'layout-v41')
    assert identities(layout)==identities(fit)
    assert same_functions(BEFORE,RAW,(FN,PEER))==39
    assert same_functions(B/('conker/build/'+SOURCE+'.o'),ref,(FN,))==40
    assert normalized_pools(ref)==normalized_pools(O/'baseline-v4-padded.o')
    out,fs,_=parse_object(fit)
    assert fs[FN]['size']==820 and fs['func_15151D6C']['value']==fs[FN]['value']+820
    old=list(csv.DictReader(PRIOR.read_text().splitlines()));assert not any(r['function']==FN for r in old)
    prior=PRIOR.read_bytes().splitlines(True)
    cut=[x for x in prior if x.startswith((OWNER+','+PEER+',').encode())]
    assert len(cut)==37 and GUARDS.read_bytes()==b''.join(x for x in prior if x not in cut)
    before,br=payload(BEFORE,PEER);after,ar=payload(RAW,PEER)
    assert len(after)==len(before)==808 and ar==br and len(ar)==13
    assert (after,ar)==payload(paths['compiler'],PEER)==payload(padded,PEER)==payload(B/('conker/build/'+SOURCE+'.o'),PEER)
    delta={i for i in range(0,808,4)if after[i:i+4]!=before[i:i+4]}
    assert delta=={int(line.split(b',')[2],16)for line in cut}
    for line in cut:
        values=line.split(b',');i=int(values[2],16)
        assert i not in ar and struct.unpack_from('>I',before,i)[0]==int(values[3],16)and struct.unpack_from('>I',after,i)[0]==int(values[4],16)
    rom=(C/'conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    assert tuple(bound_blob(after,ar,SYMBOLS))==struct.unpack_from('>202I',rom,0x180420)
    assert not (O/'selected-v41-stage1.log').read_bytes()
    row=dict(passed=True,original_substitution_whole_object_equal=True,both_padders_checked=True,owner_functions=41,unchanged_neighbors=40,removed_neighbor_guards=37,direct_neighbor_words=202,unchanged_raw_neighbors=39,remaining_owner_guards=449,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=0,direct=205,frame=248,alignment_words=0,exact_original_binding_count=len(trefs),all_14_JALs_verified=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
