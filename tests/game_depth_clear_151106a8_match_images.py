"""Actual Make and an independently accounted complete linked-image change."""
from tools.tests.game_depth_clear_151106a8_match_objects import *
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from collections import Counter,defaultdict,deque
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_composite_preset_150b5a3c_image import headers,token
from tools.check_game_data_layout import audit_layout
def actual():
    rows=commands('actual-v9',True);assert len(rows)==5;target=C/rows[-1][rows[-1].index('-o')+1]
    swaps={SOURCE:(O/'flow-v3-nested.c').relative_to(C).as_posix(),'retail_word_patches.us.csv':(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix(),'asm/13D350.s':(B/'conker/asm/13D350.s').relative_to(C).as_posix()}
    rows=[[swaps.get(x,x)for x in row]for row in rows]
    def shell(row):
        if '>'in row:assert row[-2]=='>';return shlex.join(row[:-2])+' > '+shlex.quote(row[-1])
        return shlex.join(row)
    wrapper=O/'actual-v9.mk';assert not wrapper.exists();wrapper.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+shell(row)+'\n'for row in rows))
    q=subprocess.run(['make','--no-print-directory','-f',str(wrapper),'all'],cwd=C,capture_output=True,text=True);(O/'actual-v9.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:]
    assert target.read_bytes()==(O/'selected-v8b-generated.o').read_bytes();(O/'actual-v9-recipe.json').write_text(json.dumps(rows,indent=2)+'\n');return target
_checked_link_inputs={}
def link(objects,label):
    text=(B/'conker/build/conker.ld').read_text();paths=sorted(set(re.findall(r'build/[A-Za-z0-9_./-]+\.o',text)),key=len,reverse=True);assert len(paths)==1454
    pins=json.loads((B/'fingerprints.json').read_text());resolved={}
    for key in paths:
        name='conker/'+key;frozen=B/name;assert name in pins['inputs']
        state=frozen.stat();identity=(state.st_dev,state.st_ino,state.st_size,state.st_mtime_ns)
        if _checked_link_inputs.get(name)!=identity:
            assert sha(frozen)==pins['inputs'][name],name;_checked_link_inputs[name]=identity
        obj=objects.get(key,frozen);assert obj.exists();resolved[name]=dict(path=obj.relative_to(R).as_posix(),sha256=sha(obj));text=text.replace(key,obj.relative_to(C).as_posix())
    if not objects:(O/'all-link-baseline-inputs-v9.json').write_text(json.dumps(resolved,indent=2)+'\n')
    script,elf,mapfile=O/(label+'.ld'),O/(label+'.elf'),O/(label+'.map');assert not script.exists()and not elf.exists();script.write_text(text)
    command=['mips-linux-gnu-ld','-T',script.relative_to(C).as_posix(),'-Map',mapfile.relative_to(C).as_posix()]
    command+=['-T'+(B/('conker/'+n)).relative_to(C).as_posix()for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')]
    command+=['--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(C).as_posix()]
    q=subprocess.run(command,cwd=C,capture_output=True,text=True);(O/(label+'-link.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:];return elf,mapfile
def predict(before,reference):
    expected=bytearray(before);at=elf_slot_offset(before,ENTRY,540);target=(O/'original-target.bin').read_bytes();assert len(target)==540
    d,refs=payload(B/('conker/build/'+SOURCE+'.o'),FN);assert not refs and len(d)==12 and before[at:at+12]==d and before[at+12:at+540]==bytes(528)
    expected[at:at+540]=target
    hits=[(pos,row)for pos,n,row,_ in symbol_rows(before)if n==FN];assert len(hits)==1;pos,row=hits[0];assert row[1:3]==(ENTRY,12)and row[5]==5;struct.pack_into('>I',expected,pos+8,540)
    h,hr=headers(expected),headers(reference);assert h==hr and expected[:52]==reference[:52]and len(expected)==len(reference)
    old,new=list(symbol_rows(expected)),list(symbol_rows(reference));assert Counter(token(n,r)for _,n,r,_ in old)==Counter(token(n,r)for _,n,r,_ in new)
    moved=sum(a[1]!=b[1]for a,b in zip(old,new));definitions=defaultdict(deque)
    for _,n,r,_ in old:definitions[token(n,r)].append(r)
    pool=bytearray(h['.strtab'][5]);covered=bytearray(len(pool));covered[0]=1
    for pos,n,r,_ in new:
        prior=definitions[token(n,r)].popleft();struct.pack_into('>IIIBBH',expected,pos,r[0],*prior[1:]);encoded=n.encode()+b'\0';start=r[0];assert start+len(encoded)<=len(pool)
        for i,value in enumerate(encoded):assert not covered[start+i]or pool[start+i]==value;pool[start+i]=value;covered[start+i]=1
    assert not any(definitions.values())and all(covered);start=h['.strtab'][4];expected[start:start+len(pool)]=pool
    assert expected==reference,'Unaccounted whole-image delta';return bytes(expected),moved
def canonical_map(data):
    prefix=(B/'conker/build').relative_to(C).as_posix().encode();assert data.count(prefix)>0;data=data.replace(prefix,b'build')
    private=(O/'actual-v9-make'/(SOURCE+'.o')).relative_to(C).as_posix().encode();return data.replace(private,('build/'+SOURCE+'.o').encode())
def main():
    assert not(O/'images-v9.json').exists()
    for n in('guest-v5.json','native-v7.json','objects-v8b.json'):assert json.loads((O/n).read_text())['passed']
    target=actual();key='build/'+SOURCE+'.o'
    before,bmap=link({},'independent-baseline-v9');a=before.read_bytes();assert a==(B/'conker/build/conker.us.elf').read_bytes()
    reference,_=link({key:O/'original-substitution-v8b-generated.o'},'independent-original-v9')
    selected,smap=link({key:target},'candidate-v9');b=selected.read_bytes();assert b==reference.read_bytes()
    finish(before,bmap,reference,selected,smap)

def finish(before,bmap,reference,selected,smap):
    a=before.read_bytes();b=selected.read_bytes()
    assert a==(B/'conker/build/conker.us.elf').read_bytes() and b==reference.read_bytes()
    expected,moved=predict(a,b);predicted=O/'predicted-v9.elf';assert not predicted.exists();predicted.write_bytes(expected)
    after={n:r for _,n,r,_ in symbol_rows(b)if r[3]&15==2 and r[2]and r[5]};fixed=0
    for _,n,r,_ in symbol_rows(a):
        if n==FN or r[3]&15!=2 or not r[2]or not r[5]:continue
        assert after[n][1:]==r[1:];p=elf_slot_offset(a,r[1],r[2]);q=elf_slot_offset(b,r[1],r[2]);assert a[p:p+r[2]]==b[q:q+r[2]],n;fixed+=1
    protected=audit_layout(predicted,C);assert protected['exact']and protected['different_bytes']==0
    for label,mapfile in(('before',bmap),('selected',smap)):
        mp=O/(label+'-canonical-v9.map');mp.write_bytes(canonical_map(mapfile.read_bytes()))
        for section in('init','game','debugger'):
            q=subprocess.run(['python3','-B',str(B/'tools/progress.py'),str(C),str(mp),'.'+section,'--version','us'],cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr
            p=O/(label+'-progress-'+section+'-v9.csv');p.write_bytes(q.stdout.encode());assert p.read_bytes()==(B/('conker/progress.'+section+'.csv')).read_bytes(),(label,section)
    combined=O/'selected-progress-v9.csv';combined.write_bytes(b''.join((O/('selected-progress-'+s+'-v9.csv')).read_bytes()for s in('init','game','debugger')));assert combined.read_bytes()==(B/'conker/progress.csv').read_bytes()
    q=subprocess.run(['python3','-B','tools/match_progress.py',str(combined),str(predicted),'conker/conker.us.bin','--version','us','--objdump','mips-linux-gnu-objdump','--list'],cwd=R,capture_output=True,text=True);(O/'selected-recount-v9.txt').write_text(q.stdout+q.stderr);assert q.returncode==0 and '4893 / 5527'in q.stdout and '4220 / 4854'in q.stdout
    code=elf_slot_offset(a,ENTRY,540);changes=[i for i,(x,y)in enumerate(zip(a,b))if x!=y];code_changes=sum(code<=i<code+540 for i in changes)
    result=dict(passed=True,all_1454_link_inputs_frozen=True,actual_target_stages=5,independent_baseline_identical=True,original_substitution_and_candidate_identical=True,complete_ELF_prediction_identical=True,whole_image_exclusions=0,ELF_growth=0,changed_bytes=len(changes),target_changed_code_bytes=code_changes,metadata_changed_bytes=len(changes)-code_changes,exact_named_symbol_permutations=moved,other_named_functions_fixed=fixed,protected_data=protected,all_progress_rows_identical=True,expected_production_total='4893/5527 (88.53%)',expected_production_Game='4220/4854 (86.94%)',remaining_to_current_90=82,source_installed=False,matching_credit=0,ELF_SHA256=sha(selected))
    (O/'images-v9.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='protected_data'}),flush=True)
if __name__=='__main__':main()
