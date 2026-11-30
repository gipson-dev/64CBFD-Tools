from tools.experiments import game_ground_effect_dispatch_151925c4_packet as target_packet
"""Complete owner, four neighbors, original target, both padders and actual Make."""
import hashlib,json,shlex,struct,subprocess,re
from tools.experiments import game_ground_effect_dispatch_151925c4_compile as m
from tools import pad_generated_object as generated
m.sys.modules['pad_generated_object']=generated
from tools import pad_c_object as generic
O=m.O;B=m.B;R=m.R;C=m.C;FN=m.FN;OWNER='generated_1BF090'
def assemble(text,path):
    s=path.with_suffix('.s');s.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(path),str(s)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
def symbols(refs):return{n:m.symbol_table[n]for rows in refs.values()for _,n in rows}
def bound(path,name):
    data,refs=m.payload(path,name);return struct.pack('>'+str(len(data)//4)+'I',*m.bound_blob(data,refs,symbols(refs)))
def emit(path,kind,guards,function_objects=None):
    return generic.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',OWNER,rodata_symbol="jtbl_800A811C",word_patches_path=guards,function_objects=function_objects)if kind=='generic'else generated.emit_padded_assembly(path,O/'original-owner.s',filename=OWNER,rodata_symbol="jtbl_800A811C",word_patches_path=guards,function_objects=function_objects)
def main():
    target_packet.prepare()
    before=O/'before-raw-owner.o';raw=O/'qualified-owner.o';neighbors=m.same_functions(before,raw,{FN});assert neighbors==7
    pools=m.normalized_pools(raw);assert m.normalized_pools(before)=={'.rodata':None,'.data':None}and pools['.data']is None
    data,refs=pools['.rodata'];assert data==bytes(80)and len(refs)==17
    table=struct.unpack_from('>17I',(O/'original-tables.bin').read_bytes(),0xEC);assert refs==tuple((4*i,FN,va-0x151925C4)for i,va in enumerate(table))
    target=O/'replay-independent-original-target.o';s=(O/'original-function.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN)
    s=re.sub(r'(?m)^(\s*)jlabel (\S+)',r'\1\2:',s)
    assemble(s,target);assert bound(target,FN)==(O/'original-function.bin').read_bytes()
    normalize_refs=lambda refs:{at:[(kind,'jtbl_800A811C'if name=='.rodata'else name)for kind,name in rows]for at,rows in refs.items()}
    assert normalize_refs(m.payload(raw,FN)[1])==m.payload(target,FN)[1]
    objects={}
    for phase,path in[('before',before),('proposed',raw)]:
        guards=B/'conker/retail_word_patches.us.csv'if phase=='before'else O/'replay-proposed-guards.csv'
        for kind in('generic','generated'):
            obj=O/('replay-'+phase+'-'+kind+'.o');assemble(emit(path,kind,guards),obj);objects[phase,kind]=obj
            if phase=='before'and kind=='generic':
                # The generic emitter omits retail-only jlabel definitions.
                # Audit that finite metadata difference; do not exclude code.
                from tools.experiments.game_actor_classifier_candidates import sections
                from tools.tests.test_game_one_shot_timer_match import canonical_symbols
                frozen=B/'conker/build/src/game/generated_1BF090.c.o';old,new=sections(frozen),sections(obj)
                assert old.keys()==new.keys()
                assert {n for n in old if old[n]!=new[n]}=={'.strtab','.symtab','.rel.text'}
                assert m.parse_object(frozen)==m.parse_object(obj)
                removed=canonical_symbols(frozen.read_bytes())-canonical_symbols(obj.read_bytes());added=canonical_symbols(obj.read_bytes())-canonical_symbols(frozen.read_bytes())
                assert not added and sum(removed.values())==3
                retail_labels=set(re.findall(r'jlabel (\S+)',(O/'original-owner.s').read_text()))
                assert all(row[0]in retail_labels and row[2:]==(0,16,0,1)for row in removed)
            if phase=='before'and kind=='generated':assert obj.read_bytes()==(B/'conker/build/src/game/generated_1BF090.c.o').read_bytes()
            if phase=='proposed':assert m.payload(obj,FN)==m.payload(target,FN);assert m.same_functions(objects['before',kind],obj,{FN})==7
        a,af,ar=m.parse_object(objects[phase,'generic']);b,bf,br=m.parse_object(objects[phase,'generated']);assert(a,ar)==(b,br)and{n:(f['value'],f['size'])for n,f in af.items()}=={n:(f['value'],f['size'])for n,f in bf.items()}
    for kind in('generic','generated'):
        obj=O/('replay-independent-original-'+kind+'-owner.o');assemble(emit(raw,kind,B/'conker/retail_word_patches.us.csv',{FN:target}),obj);assert obj.read_bytes()==objects['proposed',kind].read_bytes()
    recipe=m.commands('replay-actual');lines=[]
    for args in recipe:
        args=[(O/'qualified-source.c').relative_to(C).as_posix()if x==m.SOURCE else (O/'replay-proposed-guards.csv').relative_to(C).as_posix()if x=='retail_word_patches.us.csv'else x for x in args];lines.append(' '.join('>'if x=='>'else shlex.quote(x)for x in args))
    mk=O/'replay-actual-recipe.mk';mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+s+'\n'for s in lines));q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/'replay-actual-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    normalize=lambda s:re.sub(r'(cfe: Warning [0-9]+: )[^,\n]+, line [0-9]+:',r'\1<source>:',s)
    assert normalize(q.stderr)==normalize((O/'selected-diagnostics.txt').read_text()),'Actual Make diagnostics differ from selected compile'
    final=O/'replay-actual-make/src/game/generated_1BF090.c.o';assert final.read_bytes()==objects['proposed','generated'].read_bytes();compact=final.with_suffix('.o.compact');assert m.parse_object(raw)==m.parse_object(compact)and m.normalized_pools(raw)==m.normalized_pools(compact)
    report=dict(raw_C_words=110,retail_words=110,frame=80,direct_words=110,guards=0,alignment_words=0,unchanged_raw_and_padded_neighbors=7,new_symbolic_jump_table_entries=17,both_padders_code_refs_extents_equal=True,independent_original_owner_equal=True,actual_Make_commands=3,actual_Make_redirects=['qualified source','qualified Makefile / original table anchor'],compiler_flags_unchanged=True,padded_SHA256=m.sha(final),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-owner.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
