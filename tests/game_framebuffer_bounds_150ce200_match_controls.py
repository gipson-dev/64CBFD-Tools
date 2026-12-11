"""Fire relocation and ELF-pool ownership rejects before exposing the build gate."""
from tools.tests.game_framebuffer_bounds_150ce200_match_objects import *

def main():
    dest=O/'guard-controls-v58.json';assert not dest.exists()
    assert json.loads((O/'native-v57.json').read_bytes())['passed']
    raw=RAW.read_bytes();ss,chunk=pool._sections(raw)
    text_index=next(i for i,n,s in ss if n=='.text')
    rels=[s for i,n,s in ss if s[1]==9 and s[7]==text_index]
    assert len(rels)==1
    _,fs,refs=parse_object(RAW);root=fs[FN];sites=[a for a,v in refs.items()if any(n=='.rodata'for k,n in v)]
    assert len(sites)==2 and all(root['value']<=a<root['value']+root['size']for a in sites)
    failures=0;pool_rejects=0
    for at in sites:
        matches=[p for p in range(rels[0][4],rels[0][4]+rels[0][5],8)if struct.unpack_from('>I',raw,p)[0]==at];assert len(matches)==1
        p=matches[0];info=struct.unpack_from('>I',raw,p+4)[0];assert info&255 in(5,6)
        changed=bytearray(raw);struct.pack_into('>I',changed,p+4,(info&~255)|(11-(info&255)))
        bad=O/('bad-relocation-v58-%x.o'%at);assert not bad.exists();bad.write_bytes(changed)
        for route in('generated','generic'):
            reject(lambda:emit(bad,route,O/'proposed-guards-v20.csv',check_pool=False));failures+=1
        reject(lambda:pool.verify(bad,O/'pool-manifest-v20.json'));pool_rejects+=1
    shoff=struct.unpack_from('>I',raw,32)[0];shentsize=struct.unpack_from('>H',raw,46)[0];assert shentsize==40
    for label,name,flags in(('writable-literal','.rodata',3),('unexpected-allocated-debug','.mdebug',2)):
        idx,s=next((i,s)for i,n,s in ss if n==name);assert s[5]
        changed=bytearray(raw);struct.pack_into('>I',changed,shoff+idx*shentsize+8,flags)
        bad=O/('bad-pool-ownership-v58-'+label+'.o');assert not bad.exists();bad.write_bytes(changed)
        reject(lambda:pool.verify(bad,O/'pool-manifest-v20.json'));pool_rejects+=1
    result=dict(passed=True,effective_expected_relocation_rejects_both_padders=failures,effective_pool_relocation_and_ownership_rejects=pool_rejects,unchanged_all_sanitizer_native_gate=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
