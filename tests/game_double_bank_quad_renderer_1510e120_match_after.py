"""Account exactly for the native-only Mtx extern-size metadata correction."""
from tools.experiments.game_double_bank_quad_renderer_1510e120_match import *
from tools.experiments.game_actor_classifier_candidates import sections
def main():
    dest=O/'after-address-view-v37.json';assert not dest.exists();a=O/'candidate-v13-owner.o'
    text=(O/'candidate-v13.c').read_text();assert text.count('extern u8 D_80089470[];')==text.count('(u32) D_80089470;')==1
    text=text.replace('extern u8 D_80089470[];','extern Mtx D_80089470;').replace('(u32) D_80089470;','(u32) &D_80089470;')
    p=O/'native-after-view-v35.c';assert not p.exists();p.write_bytes(text.encode());b=evaluate(p,'native-after-view-v35')
    assert sha(p)==MANIFEST['native_after_source_SHA256']
    for fn in parse_object(a)[1]:assert payload(a,fn)==payload(b,fn),fn
    old={n:r[1:]for _,n,r,_ in symbol_rows(a.read_bytes())if n};new={n:r[1:]for _,n,r,_ in symbol_rows(b.read_bytes())if n}
    changes={n:(old.get(n),new.get(n))for n in old.keys()|new.keys()if old.get(n)!=new.get(n)}
    assert changes=={'D_80089470':((0,0,17,0,0),(0,64,17,0,0))},changes
    sa,sb=sections(a),sections(b);assert set(sa)==set(sb)
    for n in sa:
        if n not in('.mdebug','.symtab'):assert sa[n]==sb[n],n
    aa,bb=sa['.symtab'][1],sb['.symtab'][1];assert len(aa)==len(bb);positions=[p for p,n,r,_ in symbol_rows(a.read_bytes())if n=='D_80089470'];assert len(positions)==1
    # Verify the complete serialized symtab differs in exactly the low size byte.
    ds=[i for i,(x,y)in enumerate(zip(aa,bb))if x!=y];assert len(ds)==1 and aa[ds[0]]==0 and bb[ds[0]]==64
    row=dict(passed=True,production_source_and_objects_unchanged=True,all5_MIPS_bodies_and_bindings_identical=True,all_non_debug_sections_accounted_for=True,only_named_symtab_change='Undefined D_80089470 size 0 to SDK Mtx size64',symtab_changed_bytes=1,all_other_symtab_bytes_fixed=True,native_fixture_address_only_view=True,native_source_SHA256=sha(O/'native-after-view-v35.c'),production_source_SHA256=sha(O/'candidate-v13.c'),native_raw_SHA256=sha(b),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
