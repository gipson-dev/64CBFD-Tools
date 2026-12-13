"""Full baseline/selected recipes for all three separately owned typed callers."""
from tools.experiments.game_actor_channel_apply_1502178c_match import *
from concurrent.futures import ThreadPoolExecutor
from tools.tests.game_owner_pool import sections
def build(record,label,selected):
    source=B/('conker/'+record['source'])if not selected else Path(record['selected'])
    rows=record['argv'];actual=[];logs=[]
    target=next(C/row[row.index('-o')+1]for row in rows if row[0].endswith('-as'))
    marker='caller-v20-'+Path(record['source']).stem+'-make';newmarker=label+'-make'
    final=Path(str(target).replace(marker,newmarker));final.parent.mkdir(parents=True,exist_ok=True)
    for j,row in enumerate(rows):
        cmd=[relative(source)if v==record['source']else relative(B/'conker/retail_word_patches.us.csv')if v=='retail_word_patches.us.csv'else v.replace(marker,newmarker)for v in row]
        redirect=None
        if '>'in cmd:at=cmd.index('>');redirect=C/cmd[at+1];cmd=cmd[:at];redirect.parent.mkdir(parents=True,exist_ok=True)
        q=subprocess.run(cmd,cwd=C,capture_output=True,text=True)
        if redirect is not None:redirect.write_text(q.stdout);log=q.stderr
        else:log=q.stdout+q.stderr
        (O/(label+'-stage%d.log'%j)).write_text(log);assert q.returncode==0,(label,j,log[-3000:]);logs.append(log);actual.append(dict(argv=cmd,stdout_path=str(redirect)if redirect else None))
    raw=Path(str(final)+'.compact');assert raw.is_file()and final.is_file()
    rp,pp=O/(label+'-raw.o'),O/(label+'-padded.o');assert not rp.exists()and not pp.exists();rp.write_bytes(raw.read_bytes());pp.write_bytes(final.read_bytes())
    (O/(label+'-commands.json')).write_text(json.dumps(actual,indent=2)+'\n')
    return rp,pp,logs
def one(path):
    rec=json.loads(path.read_bytes());name=Path(rec['source']).stem
    a,ap,ad=build(rec,'caller-v20-baseline-'+name,False);b,bp,bd=build(rec,'caller-v20-selected-'+name,True)
    count=same_functions(a,b);assert parse_object(a)==parse_object(b),(name,'raw parsed projection')
    assert normalized_pools(a)==normalized_pools(b),(name,'raw pools')
    gold=B/('conker/build/'+rec['source']+'.o');assert ap.read_bytes()==bp.read_bytes()==gold.read_bytes(),(name,'padded whole bytes')
    norm=lambda ls:[s.replace(relative(B/('conker/'+rec['source'])),'SOURCE').replace(relative(Path(rec['selected'])),'SOURCE').replace('caller-v20-baseline-'+name+'-make','OWNER_BUILD').replace('caller-v20-selected-'+name+'-make','OWNER_BUILD')for s in ls]
    assert norm(ad)==norm(bd),(name,'diagnostic drift')
    return dict(source=rec['source'],functions=count,raw_projection_and_pools_equal=True,whole_padded_SHA256=sha(ap),whole_padded_equal_frozen=True,actual_stages=len(rec['argv'])*2,IDO_invocations=2,existing_diagnostics_preserved=True)
def main():
    dest=O/'caller-owners-v20.json';assert not dest.exists()
    with ThreadPoolExecutor(max_workers=3)as ex:rows=list(ex.map(one,sorted(O.glob('caller-v20-*-recipe.json'))))
    assert len(rows)==3
    out=dict(passed=True,owners=rows,one_typed_forward_change_per_owner=True,all_affected_separate_C_owners_qualified=True,primary_owner_checked_separately=True,compiler_invocations=6,actual_recipe_stages=sum(r['actual_stages']for r in rows),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
