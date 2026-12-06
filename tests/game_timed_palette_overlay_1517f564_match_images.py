"""Actual Make stages, independent original substitution and every-byte image prediction."""
from tools.experiments.game_timed_palette_overlay_1517f564_match import *
from tools.tests.game_timed_palette_overlay_1517f564_match_helpers import assemble
from collections import Counter,defaultdict,deque
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_composite_preset_150b5a3c_image import headers,token
from tools.check_game_data_layout import audit_layout
from tools.experiments.game_player_status_accessor_match import alloc_pools

def actual(source_key,source,label,expected):
    from tools.experiments import game_timed_palette_overlay_1517f564_match as p
    before=p.SOURCE;p.SOURCE=source_key
    has_asm=source_key==SOURCE;rows=commands(label,has_asm);p.SOURCE=before
    assert len(rows)==(5 if has_asm else 3)
    target=C/rows[-1][rows[-1].index('-o')+1]
    swaps={source_key:source.relative_to(C).as_posix(),'asm/1AC2F0.s':(B/'conker/asm/1AC2F0.s').relative_to(C).as_posix(),'retail_layout.us.txt':(B/'conker/retail_layout.us.txt').relative_to(C).as_posix(),'retail_word_patches.us.csv':(O/'selected-guards-v8.csv').relative_to(C).as_posix()}
    rows=[[swaps.get(x,x)for x in row]for row in rows]
    def shell(row):
        if '>'in row:assert row[-2]=='>';return shlex.join(row[:-2])+' > '+shlex.quote(row[-1])
        return shlex.join(row)
    wrapper=O/(label+'.mk');assert not wrapper.exists();wrapper.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+shell(row)+'\n'for row in rows))
    q=subprocess.run(['make','--no-print-directory','-f',str(wrapper),'all'],cwd=C,capture_output=True,text=True);(O/(label+'-Make.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0,q.stderr[-3000:];assert target.read_bytes()==expected.read_bytes()
    (O/(label+'-recipe.json')).write_text(json.dumps(rows,indent=2)+'\n');return target

def link(objects,label):
    text=(B/'conker/build/conker.ld').read_text()
    for key,obj in objects.items():assert text.count(key)==1;text=text.replace(key,obj.relative_to(C).as_posix())
    script,elf=O/(label+'.ld'),O/(label+'.elf');assert not script.exists()and not elf.exists();script.write_text(text)
    command=['mips-linux-gnu-ld','-T',script.relative_to(C).as_posix(),*['-T'+n for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(C).as_posix()]
    q=subprocess.run(command,cwd=C,capture_output=True,text=True);(O/(label+'-link.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-3000:];return elf

def predict(before,reference):
    expected=bytearray(before);at=elf_slot_offset(before,0x1517f564,444);target=(O/'original-target.bin').read_bytes()
    assert len(target)==444 and before[at:at+444]==bytes.fromhex('0000102503e0000800000000')+bytes(432)
    expected[at:at+444]=target
    hits=[(pos,row)for pos,n,row,_ in symbol_rows(before)if n==FN];assert len(hits)==1
    pos,row=hits[0];assert row[1:3]==(0x1517f564,12);struct.pack_into('>I',expected,pos+8,444)
    h,hr=headers(expected),headers(reference);assert h==hr and expected[:52]==reference[:52]and len(expected)==len(reference)
    old,new=list(symbol_rows(expected)),list(symbol_rows(reference));assert Counter(token(n,r)for _,n,r,_ in old)==Counter(token(n,r)for _,n,r,_ in new)
    moved=sum(a[1]!=b[1]for a,b in zip(old,new));definitions=defaultdict(deque)
    for _,n,r,_ in old:definitions[token(n,r)].append(r)
    pool=bytearray(h['.strtab'][5]);covered=bytearray(len(pool));covered[0]=1
    for pos,n,r,_ in new:
        prior=definitions[token(n,r)].popleft();struct.pack_into('>IIIBBH',expected,pos,r[0],*prior[1:])
        encoded=n.encode()+b'\0';start=r[0];assert start+len(encoded)<=len(pool)
        for i,value in enumerate(encoded):assert not covered[start+i]or pool[start+i]==value;pool[start+i]=value;covered[start+i]=1
    assert not any(definitions.values())and all(covered)
    start=h['.strtab'][4];expected[start:start+len(pool)]=pool
    assert expected==reference,'Full ELF prediction mismatch'
    return bytes(expected),moved

def main():
    assert not(O/'image-qualification-v13.json').exists()
    for name in('symbolic-qualification-v7.json','objects-qualification-v10.json','guest-progress-v11.json','native-progress-v12.json'):assert json.loads((O/name).read_bytes())['passed']
    selected=actual(SOURCE,O/'selected-source-v8.c','actual-target-v13',O/'selected-v10-generated.o')
    caller=actual('src/game_45B80.c',O/'selected-caller-v10.c','actual-caller-v13',O/'selected-caller-v10-padded.o')
    key='build/src/game/generated_1AC2F0.c.o';ckey='build/src/game_45B80.c.o'
    before=link({key:B/('conker/'+key)},'independent-baseline-v13');before_data=before.read_bytes();assert before_data==(B/'conker/build/conker.us.elf').read_bytes()
    reference=link({key:O/'original-substitution-v10-generated.o'},'independent-original-v13')
    candidate=link({key:selected,ckey:caller},'candidate-link-v13');assert candidate.read_bytes()==reference.read_bytes()
    expected,moved=predict(before_data,reference.read_bytes());out=O/'predicted-v13.elf';out.write_bytes(expected)
    after={n:r for _,n,r,_ in symbol_rows(expected)if r[3]&15==2 and r[2]and r[5]};fixed=0
    for _,n,r,_ in symbol_rows(before_data):
        if n==FN or r[3]&15!=2 or not r[2]or not r[5]:continue
        assert after[n][1:3]==r[1:3],n;address,size=r[1:3];a=elf_slot_offset(before_data,address,size);b=elf_slot_offset(expected,address,size)
        assert before_data[a:a+size]==expected[b:b+size],n;fixed+=1
    protected=audit_layout(out,C);assert protected['exact']and protected['different_bytes']==0
    at=elf_slot_offset(before_data,0x1517f564,444);code_changes=sum(a!=b for a,b in zip(before_data[at:at+444],expected[at:at+444]));changes=sum(a!=b for a,b in zip(before_data,expected))
    controls=[]
    for name,offset in(('target',at),('protected-data',elf_slot_offset(expected,0x80088f78,4)),('string-table',headers(expected)['.strtab'][4]+1),('section-header',struct.unpack_from('>I',expected,32)[0]+20)):
        bad=bytearray(expected);bad[offset]^=1;assert bytes(bad)!=expected;controls.append(name)
    row=dict(passed=True,actual_target_Make_stages=5,actual_caller_Make_stages=3,private_IDO_compiles=2,baseline_full_ELF_reproduced=True,independent_original_substitution_equal=True,whole_image_exclusions=0,ELF_growth=0,code_changed_bytes=code_changes,metadata_changed_bytes=changes-code_changes,changed_bytes=changes,symbol_string_permutation_positions=moved,only_extent_change=[FN,12,444],other_named_functions_fixed=fixed,protected_data=protected,effective_image_controls=controls,predicted_ELF_SHA256=sha(out),source_installed=False,matching_credit=0)
    (O/'image-qualification-v13.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
