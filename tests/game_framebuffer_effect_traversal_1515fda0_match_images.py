"""Actual Make and independently predicted, exclusion-free complete retail ELF."""
from tools.tests.game_framebuffer_effect_traversal_1515fda0_match_objects import *
from collections import Counter,defaultdict,deque
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_composite_preset_150b5a3c_image import headers,token
from tools.check_game_data_layout import audit_layout

def actual(source_key,source,label,expected):
    previous=owner.SOURCE;owner.SOURCE=source_key;rows=commands(label,False);owner.SOURCE=previous
    assert len(rows)==3;target=C/rows[-1][rows[-1].index('-o')+1]
    swaps={source_key:source.relative_to(C).as_posix(),'retail_layout.us.txt':(B/'conker/retail_layout.us.txt').relative_to(C).as_posix(),'retail_word_patches.us.csv':(O/'selected-guards-v30.csv').relative_to(C).as_posix(),'asm/18D250.s':(B/'conker/asm/18D250.s').relative_to(C).as_posix()}
    rows=[[swaps.get(x,x)for x in row]for row in rows]
    def shell(row):
        if '>'in row:assert row[-2]=='>';return shlex.join(row[:-2])+' > '+shlex.quote(row[-1])
        return shlex.join(row)
    wrapper=O/(label+'.mk');wrapper_text='SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+shell(row)+'\n'for row in rows)
    if wrapper.exists():
        # The prior invocation completed both Makes before its link-count
        # precondition failed. Preserve and verify those successful artifacts.
        assert wrapper.read_text()==wrapper_text
        assert json.loads((O/(label+'-recipe.json')).read_bytes())==rows
        assert target.read_bytes()==expected.read_bytes()
        return target
    wrapper.write_text(wrapper_text)
    q=subprocess.run(['make','--no-print-directory','-f',str(wrapper),'all'],cwd=C,capture_output=True,text=True);(O/(label+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:]
    assert target.read_bytes()==expected.read_bytes();(O/(label+'-recipe.json')).write_text(json.dumps(rows,indent=2)+'\n');return target

def link(objects,label):
    text=(B/'conker/build/conker.ld').read_text();paths=sorted(set(re.findall(r'build/[A-Za-z0-9_./-]+\.o',text)),key=len,reverse=True)
    assert len(paths)==1454,len(paths)
    pins=json.loads((B/'fingerprints.json').read_bytes())
    def frozen(key):
        direct=B/('conker/'+key)
        if direct.exists():return direct
        name='conker/'+key
        bank=ARTIFACTS/'supplemental-link-inputs-v32'/name
        if bank.exists():
            assert sha(bank)==MANIFEST['supplemental_link_inputs'][name]
            return bank
        dst=O/'supplemental-link-inputs-v32'/name
        if name not in pins['inputs']:
            # These data/assembly objects were outside the earlier C-object
            # snapshot. Freeze them independently now, then require their
            # complete linked baseline to equal the previously frozen ELF.
            assert key.startswith(('build/asm/','build/assets/')),('Unexpected unpinned C object',name)
            src=R/name
            if dst.exists():assert sha(dst)==sha(src);return dst
            data=src.read_bytes();digest=hashlib.sha256(data).hexdigest()
            dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
            assert sha(dst)==sha(src)==digest;return dst
        if dst.exists():assert sha(dst)==pins['inputs'][name];return dst
        archive=pins['archived_copies'].get(name)
        if archive:
            import gzip
            src=B/archive['path'];assert sha(src)==archive['archive_sha256'];data=gzip.decompress(src.read_bytes())
        else:
            src=R/name;assert sha(src)==pins['inputs'][name];data=src.read_bytes()
        assert hashlib.sha256(data).hexdigest()==pins['inputs'][name]
        dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data);assert sha(dst)==pins['inputs'][name];return dst
    resolved={}
    for key in paths:
        obj=objects[key]if key in objects else frozen(key);assert obj.exists(),key
        resolved['conker/'+key]=dict(path=obj.relative_to(R).as_posix(),sha256=sha(obj))
        text=text.replace(key,obj.relative_to(C).as_posix())
    if not objects:
        receipt=O/'all-link-baseline-inputs-v32.json'
        if receipt.exists():assert json.loads(receipt.read_bytes())==resolved
        else:receipt.write_text(json.dumps(resolved,indent=2)+'\n')
    script,elf,mapfile=O/(label+'.ld'),O/(label+'.elf'),O/(label+'.map');assert not script.exists()and not elf.exists();script.write_text(text)
    command=['mips-linux-gnu-ld','-T',script.relative_to(C).as_posix(),'-Map',mapfile.relative_to(C).as_posix()]
    command+=['-T'+(B/('conker/'+n)).relative_to(C).as_posix()for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')]
    command+=['--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(C).as_posix()]
    q=subprocess.run(command,cwd=C,capture_output=True,text=True);(O/(label+'-link.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:];return elf,mapfile

def predict(before,reference):
    expected=bytearray(before);at=elf_slot_offset(before,ENTRY,468);target=(O/'original-target.bin').read_bytes();assert len(target)==468
    d,refs=payload(B/'conker/build/src/game/generated_18D250.c.o',FN);assert not refs and before[at:at+len(d)]==d
    assert len(d)==12 and before[at+12:at+468]==bytes(456)
    expected[at:at+468]=target
    hits=[(pos,row)for pos,n,row,_ in symbol_rows(before)if n==FN];assert len(hits)==1;pos,row=hits[0];assert row[1:3]==(ENTRY,12)and row[5]==5,row
    struct.pack_into('>I',expected,pos+8,468)
    h,hr=headers(expected),headers(reference);assert h==hr and expected[:52]==reference[:52]and len(expected)==len(reference)
    old,new=list(symbol_rows(expected)),list(symbol_rows(reference));assert Counter(token(n,r)for _,n,r,_ in old)==Counter(token(n,r)for _,n,r,_ in new)
    moved=sum(a[1]!=b[1]for a,b in zip(old,new));definitions=defaultdict(deque)
    for _,n,r,_ in old:definitions[token(n,r)].append(r)
    pool=bytearray(h['.strtab'][5]);covered=bytearray(len(pool));covered[0]=1
    for pos,n,r,_ in new:
        prior=definitions[token(n,r)].popleft();struct.pack_into('>IIIBBH',expected,pos,r[0],*prior[1:]);encoded=n.encode()+b'\0';start=r[0];assert start+len(encoded)<=len(pool)
        for i,value in enumerate(encoded):assert not covered[start+i]or pool[start+i]==value;pool[start+i]=value;covered[start+i]=1
    assert not any(definitions.values())and all(covered);start=h['.strtab'][4];expected[start:start+len(pool)]=pool
    assert expected==reference,'Full ELF prediction mismatch';return bytes(expected),moved

def canonical_map(data):
    frozen=(B/'conker/build').relative_to(C).as_posix().encode();assert data.count(frozen)>0;data=data.replace(frozen,b'build')
    supplemental=(O/'supplemental-link-inputs-v32/conker/build').relative_to(C).as_posix().encode();data=data.replace(supplemental,b'build')
    shared=(ARTIFACTS/'supplemental-link-inputs-v32/conker/build').relative_to(C).as_posix().encode();data=data.replace(shared,b'build')
    counts={}
    for source,label in ((SOURCE,'actual-target-v32'),('src/init_49E0.c','actual-caller-v32')):
        private=(O/(label+'-make')/(source+'.o')).relative_to(C).as_posix().encode();public=('build/'+source+'.o').encode()
        counts[source]=data.count(private)
        if counts[source]:data=data.replace(private,public)
    return data,counts

def main():
    assert not(O/'image-progress-v32.json').exists()
    for name in('objects-progress-v30.json','rebases-progress-v31.json'):assert json.loads((O/name).read_bytes())['passed']
    target=actual(SOURCE,O/'selected-source-v23.c','actual-target-v32',O/'selected-v30-generated.o')
    caller=actual('src/init_49E0.c',O/'selected-caller-v30.c','actual-caller-v32',O/'selected-caller-v30-padded.o')
    key='build/'+SOURCE+'.o';ckey='build/src/init_49E0.c.o'
    before,bmap=link({},'independent-baseline-v32');a=before.read_bytes();assert a==(B/'conker/build/conker.us.elf').read_bytes()
    reference,_=link({key:O/'original-substitution-v30-generated.o'},'independent-original-v32')
    candidate,cmap=link({key:target,ckey:caller},'candidate-link-v32');b=candidate.read_bytes();assert b==reference.read_bytes()
    expected,moved=predict(a,b);out=O/'predicted-v32.elf';assert not out.exists();out.write_bytes(expected)
    fixed=0;after={n:r for _,n,r,_ in symbol_rows(b)if r[3]&15==2 and r[2]and r[5]}
    for _,n,r,_ in symbol_rows(a):
        if n==FN or r[3]&15!=2 or not r[2]or not r[5]:continue
        assert after[n][1:]==r[1:],n;address,size=r[1:3];x=elf_slot_offset(a,address,size);y=elf_slot_offset(b,address,size);assert a[x:x+size]==b[y:y+size],n;fixed+=1
    protected=audit_layout(out,C);assert protected['exact']and protected['different_bytes']==0
    for label,mapfile in(('before',bmap),('selected',cmap)):
        canonical,counts=canonical_map(mapfile.read_bytes());mp=O/(label+'-canonical-map-v32.map');mp.write_bytes(canonical)
        for section in('init','game','debugger'):
            q=subprocess.run(['python3','-B',str(B/'tools/progress.py'),str(C),str(mp),'.'+section,'--version','us'],cwd=R,capture_output=True,text=True);assert q.returncode==0,q.stderr
            path=O/(label+'-progress-'+section+'-v32.csv');path.write_bytes(q.stdout.encode());assert path.read_bytes()==(B/('conker/progress.'+section+'.csv')).read_bytes(),(label,section)
    combined=O/'selected-progress-v32.csv';combined.write_bytes(b''.join((O/('selected-progress-'+s+'-v32.csv')).read_bytes()for s in('init','game','debugger')))
    assert combined.read_bytes()==(B/'conker/progress.csv').read_bytes()
    q=subprocess.run(['python3','tools/match_progress.py',str(combined),str(out),'conker/conker.us.bin','--version','us','--objdump','mips-linux-gnu-objdump','--list'],cwd=R,capture_output=True,text=True);(O/'selected-recount-v32.txt').write_text(q.stdout+q.stderr);assert q.returncode==0 and '4890 / 5527'in q.stdout,q.stdout[:1000]
    at=elf_slot_offset(a,ENTRY,468);codechanges=sum(x!=y for x,y in zip(a[at:at+468],b[at:at+468]));changes=sum(x!=y for x,y in zip(a,b))
    result=dict(passed=True,actual_target_Make_stages=3,actual_caller_Make_stages=3,fresh_actual_Makes_verified_by_entire_object_identity=True,all_1454_linked_objects_from_frozen_baseline_or_explicit_substitution=True,baseline_ELF_and_all_three_progress_files_reproduced=True,independent_original_substitution_equal=True,whole_image_exclusions=0,ELF_growth=0,code_changed_bytes=codechanges,metadata_changed_bytes=changes-codechanges,changed_bytes=changes,symbol_string_permutation_positions=moved,only_extent_change=[FN,12,468],all_function_addresses_fixed=True,other_named_functions_fixed=fixed,protected_data=protected,all_progress_rows_and_denominator_fixed=True,proposed_total='4890/5527',proposed_Game='4217/4854',more_to_90=85,predicted_ELF_SHA256=sha(out),source_installed=False,matching_credit=0)
    (O/'image-progress-v32.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
