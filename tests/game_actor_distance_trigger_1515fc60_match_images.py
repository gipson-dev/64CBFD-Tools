"""Actual five-stage Make and an independent complete-image prediction."""
from tools.tests.game_actor_distance_trigger_1515fc60_match_objects import *
from collections import Counter,defaultdict,deque
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_composite_preset_150b5a3c_image import headers,token
from tools.check_game_data_layout import audit_layout
import re
ENTRY=0x1515fc60

def actual():
    rows=commands('fc60-actual-v27',True);assert len(rows)==5
    target=C/rows[-1][rows[-1].index('-o')+1]
    swaps={SOURCE:(O/'selected-fc60-v35.c').relative_to(C).as_posix(),'retail_word_patches.us.csv':(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix(),'asm/18A8F0.s':(B/'conker/asm/18A8F0.s').relative_to(C).as_posix()}
    rows=[[swaps.get(x,x)for x in row]for row in rows]
    def shell(row):
        if '>'in row:assert row[-2]=='>';return shlex.join(row[:-2])+' > '+shlex.quote(row[-1])
        return shlex.join(row)
    wrapper=O/'fc60-actual-v27.mk'
    wrapper_text='SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+shell(row)+'\n'for row in rows)
    if wrapper.exists():
        # The first complete Make succeeded before the link fixture's missing
        # re import. Reuse only that exact completed recipe and whole object.
        assert wrapper.read_text()==wrapper_text
        assert json.loads((O/'fc60-actual-v27-recipe.json').read_bytes())==rows
        assert target.read_bytes()==(O/'fc60-selected-v25-generated.o').read_bytes()
        return target
    wrapper.write_text(wrapper_text)
    q=subprocess.run(['make','--no-print-directory','-f',str(wrapper),'all'],cwd=C,capture_output=True,text=True);(O/'fc60-actual-v27-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:]
    assert target.read_bytes()==(O/'fc60-selected-v25-generated.o').read_bytes();(O/'fc60-actual-v27-recipe.json').write_text(json.dumps(rows,indent=2)+'\n');return target

def link(objects,label):
    text=(B/'conker/build/conker.ld').read_text();paths=sorted(set(re.findall(r'build/[A-Za-z0-9_./-]+\.o',text)),key=len,reverse=True);assert len(paths)==1454,len(paths)
    pins=json.loads((B/'fingerprints.json').read_bytes());resolved={}
    for key in paths:
        name='conker/'+key;assert name in pins['inputs'];frozen=B/name;assert frozen.exists()and sha(frozen)==pins['inputs'][name],name
        obj=objects.get(key,frozen);assert obj.exists();resolved[name]=dict(path=obj.relative_to(R).as_posix(),sha256=sha(obj));text=text.replace(key,obj.relative_to(C).as_posix())
    if not objects:(O/'fc60-all-link-baseline-inputs-v27.json').write_text(json.dumps(resolved,indent=2)+'\n')
    script,elf,mapfile=O/(label+'.ld'),O/(label+'.elf'),O/(label+'.map');assert not script.exists()and not elf.exists();script.write_text(text)
    command=['mips-linux-gnu-ld','-T',script.relative_to(C).as_posix(),'-Map',mapfile.relative_to(C).as_posix()]
    command+=['-T'+(B/('conker/'+n)).relative_to(C).as_posix()for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')]
    command+=['--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(C).as_posix()]
    q=subprocess.run(command,cwd=C,capture_output=True,text=True);(O/(label+'-link.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:];return elf,mapfile

def predict(before,reference):
    expected=bytearray(before);at=elf_slot_offset(before,ENTRY,312);target=(O/'original-fc60-v8.bin').read_bytes();assert len(target)==312
    d,refs=payload(B/'conker/build/src/game/generated_18A8F0.c.o',FN);assert not refs and before[at:at+len(d)]==d
    assert len(d)==12 and before[at+12:at+312]==bytes(300)
    expected[at:at+312]=target
    hits=[(pos,row)for pos,n,row,_ in symbol_rows(before)if n==FN];assert len(hits)==1;pos,row=hits[0];assert row[1:3]==(ENTRY,12)and row[5]==5,row
    struct.pack_into('>I',expected,pos+8,312)
    h,hr=headers(expected),headers(reference);assert h==hr and expected[:52]==reference[:52]and len(expected)==len(reference)
    old,new=list(symbol_rows(expected)),list(symbol_rows(reference));assert Counter(token(n,r)for _,n,r,_ in old)==Counter(token(n,r)for _,n,r,_ in new)
    moved=sum(a[1]!=b[1]for a,b in zip(old,new));definitions=defaultdict(deque)
    for _,n,r,_ in old:definitions[token(n,r)].append(r)
    pool=bytearray(h['.strtab'][5]);covered=bytearray(len(pool));covered[0]=1
    for pos,n,r,_ in new:
        prior=definitions[token(n,r)].popleft();struct.pack_into('>IIIBBH',expected,pos,r[0],*prior[1:]);encoded=n.encode()+b'\0';start=r[0];assert start+len(encoded)<=len(pool)
        for i,value in enumerate(encoded):assert not covered[start+i]or pool[start+i]==value;pool[start+i]=value;covered[start+i]=1
    assert not any(definitions.values())and all(covered);start=h['.strtab'][4];expected[start:start+len(pool)]=pool
    assert expected==reference,'Whole ELF prediction mismatch';return bytes(expected),moved

def canonical_map(data):
    prefix=(B/'conker/build').relative_to(C).as_posix().encode();assert data.count(prefix)>0;data=data.replace(prefix,b'build')
    private=(O/'fc60-actual-v27-make'/(SOURCE+'.o')).relative_to(C).as_posix().encode();public=('build/'+SOURCE+'.o').encode();data=data.replace(private,public);return data

def main():
    assert not(O/'fc60-images-v27.json').exists()
    for n in('fc60-objects-v25.json','fc60-rebases-v26.json','fc60-connected-v24.json','fc60-native-v20.json','fc60-guest-v19.json'):assert json.loads((O/n).read_bytes())['passed'],n
    target=actual();key='build/'+SOURCE+'.o'
    before,bmap=link({},'fc60-independent-baseline-v27');a=before.read_bytes();assert a==(B/'conker/build/conker.us.elf').read_bytes()
    reference,_=link({key:O/'fc60-original-substitution-v13-generated.o'},'fc60-independent-original-v27')
    candidate,cmap=link({key:target},'fc60-candidate-v27');b=candidate.read_bytes();assert b==reference.read_bytes()
    expected,moved=predict(a,b);out=O/'fc60-predicted-v27.elf';assert not out.exists();out.write_bytes(expected)
    fixed=0;after={n:r for _,n,r,_ in symbol_rows(b)if r[3]&15==2 and r[2]and r[5]}
    for _,n,r,_ in symbol_rows(a):
        if n==FN or r[3]&15!=2 or not r[2]or not r[5]:continue
        assert after[n][1:]==r[1:],n;address,size=r[1:3];x=elf_slot_offset(a,address,size);y=elf_slot_offset(b,address,size);assert a[x:x+size]==b[y:y+size],n;fixed+=1
    protected=audit_layout(out,C);assert protected['exact']and protected['different_bytes']==0
    for label,mapfile in(('before',bmap),('selected',cmap)):
        mp=O/(label+'-fc60-canonical-v27.map');mp.write_bytes(canonical_map(mapfile.read_bytes()))
        for section in('init','game','debugger'):
            q=subprocess.run(['python3','-B',str(B/'tools/progress.py'),str(C),str(mp),'.'+section,'--version','us'],cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr
            p=O/(label+'-fc60-progress-'+section+'-v27.csv');p.write_bytes(q.stdout.encode());assert p.read_bytes()==(B/('conker/progress.'+section+'.csv')).read_bytes(),(label,section)
    combined=O/'fc60-selected-progress-v27.csv';combined.write_bytes(b''.join((O/('selected-fc60-progress-'+s+'-v27.csv')).read_bytes()for s in('init','game','debugger')));assert combined.read_bytes()==(B/'conker/progress.csv').read_bytes()
    q=subprocess.run(['python3','tools/match_progress.py',str(combined),str(out),'conker/conker.us.bin','--version','us','--objdump','mips-linux-gnu-objdump','--list'],cwd=R,capture_output=True,text=True);(O/'fc60-selected-recount-v27.txt').write_text(q.stdout+q.stderr);assert q.returncode==0 and '4891 / 5527'in q.stdout and '4218 / 4854'in q.stdout,q.stdout[:1000]
    at=elf_slot_offset(a,ENTRY,312);codechanges=sum(x!=y for x,y in zip(a[at:at+312],b[at:at+312]));changes=sum(x!=y for x,y in zip(a,b))
    result=dict(passed=True,actual_target_Make_stages=5,actual_GLOBAL_ASM_pre_and_postprocessing=True,all_1454_linked_objects_frozen_and_audited=True,baseline_ELF_and_all_three_progress_files_reproduced=True,independent_original_substitution_equal=True,whole_image_exclusions=0,ELF_growth=0,code_changed_bytes=codechanges,metadata_changed_bytes=changes-codechanges,changed_bytes=changes,symbol_string_permutation_positions=moved,only_extent_change=[FN,12,312],all_function_addresses_fixed=True,other_named_functions_fixed=fixed,protected_data=protected,all_progress_rows_and_denominator_fixed=True,proposed_total='4891/5527',proposed_Game='4218/4854',more_to_90=84,predicted_ELF_SHA256=sha(out),source_installed=False,matching_credit=0)
    (O/'fc60-images-v27.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
