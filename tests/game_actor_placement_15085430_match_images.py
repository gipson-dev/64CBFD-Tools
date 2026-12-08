"""Actual Make for all three owners and strict independently predicted full ELF."""
from tools.experiments.game_actor_placement_15085430_match import *
import tools.experiments.game_actor_placement_15085430_match as context
from collections import Counter,defaultdict,deque
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_composite_preset_150b5a3c_image import headers,token
from tools.check_game_data_layout import audit_layout
import csv,re
ENTRY=0x15085430
def link(objects,label):
    text=(B/'conker/build/conker.ld').read_text();paths=sorted(set(re.findall(r'build/[A-Za-z0-9_./-]+\.o',text)),key=len,reverse=True);assert len(paths)==1454
    pins=json.loads((B/'fingerprints.json').read_text());resolved={}
    for key in paths:
        name='conker/'+key;frozen=B/name;assert name in pins['inputs']
        st=frozen.stat();identity=(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns)
        if _checked_link_inputs.get(name)!=identity:
            assert sha(frozen)==pins['inputs'][name],name;_checked_link_inputs[name]=identity
        obj=objects.get(key,frozen);assert obj.exists();resolved[name]=dict(path=obj.relative_to(R).as_posix(),sha256=pins['inputs'][name]if obj==frozen else sha(obj));text=text.replace(key,obj.relative_to(C).as_posix())
    if not objects:(O/'all-link-baseline-inputs-v30.json').write_text(json.dumps(resolved,indent=2)+'\n')
    script,elf,mapfile=O/(label+'.ld'),O/(label+'.elf'),O/(label+'.map');assert not script.exists()and not elf.exists();script.write_text(text)
    command=['mips-linux-gnu-ld','-T',script.relative_to(C).as_posix(),'-Map',mapfile.relative_to(C).as_posix()]
    command+=['-T'+(B/('conker/'+n)).relative_to(C).as_posix()for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')]
    command+=['--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(C).as_posix()]
    q=subprocess.run(command,cwd=C,capture_output=True,text=True);(O/(label+'-link.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:];return elf,mapfile

def predict(before,reference):
    expected=bytearray(before);at=elf_slot_offset(before,ENTRY,736);target=(O/'original-target.bin').read_bytes();assert len(target)==736
    d,refs=payload(B/('conker/build/'+SOURCE+'.o'),FN);assert not refs and len(d)==12 and before[at:at+12]==d and before[at+12:at+736]==bytes(724)
    expected[at:at+736]=target
    hits=[(pos,row)for pos,n,row,_ in symbol_rows(before)if n==FN];assert len(hits)==1;pos,row=hits[0];assert row[1:3]==(ENTRY,12)and row[5]==5;struct.pack_into('>I',expected,pos+8,736)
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
_checked_link_inputs={}

def actual():
    info=json.loads((O/'source-v6.json').read_bytes())['companions']
    sources={SOURCE:O/'selected-source-v16.c',**{n.removeprefix('conker/'):O/v['candidate']for n,v in info.items()}}
    rows=[];objects={}
    for index,(source,selected)in enumerate(sources.items()):
        label='actual-v30-'+str(index)
        try:context.SOURCE=source;commands=context.commands(label)
        finally:context.SOURCE=SOURCE
        assert len(commands)==3 and commands[0][0].endswith('/cc')
        assert ('pad_generated_object.py'in commands[1][1])if '/game/'in source else('pad_c_object.py'in commands[1][1])
        swaps={source:selected.relative_to(C).as_posix(),'retail_word_patches.us.csv':(O/'selected-guards-v20.csv').relative_to(C).as_posix(),
          'retail_layout.us.txt':(B/'conker/retail_layout.us.txt').relative_to(C).as_posix()}
        rows.extend([[swaps.get(x,x)for x in row]for row in commands]);objects['build/'+source+'.o']=O/(label+'-make')/(source+'.o')
    def shell(row):
        if '>'in row:assert row[-2]=='>';return shlex.join(row[:-2])+' > '+shlex.quote(row[-1])
        return shlex.join(row)
    wrapper=O/'actual-v30.mk';assert not wrapper.exists();wrapper.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+shell(row)+'\n'for row in rows))
    q=subprocess.run(['make','--no-print-directory','-f',str(wrapper),'all'],cwd=C,capture_output=True,text=True);(O/'actual-v30.log').write_text(q.stdout+q.stderr)
    assert q.returncode==0,q.stderr[-4000:]
    for source,obj in objects.items():
        expected=O/'selected-v20-generic.o'if source=='build/'+SOURCE+'.o'else B/('conker/'+source)
        assert obj.read_bytes()==expected.read_bytes(),source
    (O/'actual-v30-recipes.json').write_text(json.dumps(rows,indent=2)+'\n');return objects

def canonical_map(data,objects):
    prefix=(B/'conker/build').relative_to(C).as_posix().encode();assert data.count(prefix)>0;data=data.replace(prefix,b'build')
    for key,obj in objects.items():data=data.replace(obj.relative_to(C).as_posix().encode(),key.encode())
    return data

def main():
    dest=O/'images-v30.json';assert not dest.exists()
    for n in('selection-v20','companions-v12','transfer-v19','guest-v23','native-v28','objects-v27'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    objects=actual();before,bmap=link({},'independent-baseline-v30');a=before.read_bytes();assert a==(B/'conker/build/conker.us.elf').read_bytes()
    reference,_=link({'build/'+SOURCE+'.o':O/'original-substitution-v20-generic.o'},'independent-original-v30')
    selected,smap=link(objects,'candidate-v30');b=selected.read_bytes();assert b==reference.read_bytes()
    expected,moved=predict(a,b);predicted=O/'predicted-v30.elf';assert not predicted.exists();predicted.write_bytes(expected)
    after={n:r for _,n,r,_ in symbol_rows(b)if r[3]&15==2 and r[2]and r[5]};fixed=0
    for _,n,r,_ in symbol_rows(a):
        if n==FN or r[3]&15!=2 or not r[2]or not r[5]:continue
        assert after[n][1:]==r[1:];p=elf_slot_offset(a,r[1],r[2]);q=elf_slot_offset(b,r[1],r[2]);assert a[p:p+r[2]]==b[q:q+r[2]],n;fixed+=1
    protected=audit_layout(predicted,C);assert protected['exact']and protected['different_bytes']==0
    for label,mapfile in(('before',bmap),('selected',smap)):
        mp=O/(label+'-canonical-v30.map');mp.write_bytes(canonical_map(mapfile.read_bytes(),objects))
        for section in('init','game','debugger'):
            q=subprocess.run(['python3','-B',str(B/'tools/progress.py'),str(C),str(mp),'.'+section,'--version','us'],cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr
            p=O/(label+'-progress-'+section+'-v30.csv');p.write_bytes(q.stdout.encode());assert p.read_bytes()==(B/('conker/progress.'+section+'.csv')).read_bytes(),(label,section)
    combined=O/'selected-progress-v30.csv';combined.write_bytes(b''.join((O/('selected-progress-'+s+'-v30.csv')).read_bytes()for s in('init','game','debugger')));assert combined.read_bytes()==(B/'conker/progress.csv').read_bytes()
    q=subprocess.run(['python3','-B',str(TOOLROOT/'match_progress.py'),str(combined),str(predicted),'conker/conker.us.bin','--version','us','--objdump','mips-linux-gnu-objdump','--list'],cwd=R,capture_output=True,text=True)
    (O/'selected-recount-v30.txt').write_text(q.stdout+q.stderr);assert q.returncode==0 and '4910 / 5527 (88.84%)'in q.stdout and '4237 / 4854 (87.29%)'in q.stdout
    code=elf_slot_offset(a,ENTRY,736);changes=[i for i,(x,y)in enumerate(zip(a,b))if x!=y];code_changes=sum(code<=i<code+736 for i in changes)
    result=dict(passed=True,all_1454_link_inputs_frozen=True,actual_owner_recipes=3,actual_owner_stages=9,both_ABI_companion_objects_identical=True,
      seven_target_owner_neighbors_fixed=True,independent_baseline_identical=True,original_substitution_and_candidate_identical=True,
      complete_ELF_prediction_identical=True,whole_image_exclusions=0,ELF_growth=0,changed_bytes=len(changes),target_changed_code_bytes=code_changes,
      metadata_changed_bytes=len(changes)-code_changes,exact_named_symbol_permutations=moved,other_named_functions_fixed=fixed,protected_data=protected,
      all_progress_rows_identical=True,expected_production_total='4910/5527 (88.84%)',expected_production_Game='4237/4854 (87.29%)',remaining_to_90=65,
      caller_production_documentation_pending=True,source_installed=False,matching_credit=0,ELF_SHA256=sha(selected),
      actual_objects={k:v.relative_to(R).as_posix()for k,v in objects.items()})
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('protected_data','actual_objects')}),flush=True)
if __name__=='__main__':main()
