"""Derive ten register words and four relocation-alias rows, then fit the owner.

The reset's two array ends have fixed retail aliases. Independent rebase checks
must transport each alias group together, rather than pretending the objects
are unrelated addresses. The conventional array loops stay within their types.
"""
from tools.experiments.game_player_reset_150006e0_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
import io,re
RAW=O/'candidate-v8-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x150006e0
OLD_GUARDS=B/'conker/retail_word_patches.us.csv';GUARDS=O/'proposed-guards-v13.csv'
REGIONS=((115,126,{9:12,12:9,10:13,13:10}),(132,135,{11:14,14:11,12:15,15:12}))
ALIASES={39:('D_800D9B78','D_800D9B84',12),40:('D_800D9B78','D_800D9B84',12),59:('D_800D9B88','D_800D9B8B',3),60:('D_800D9B88','D_800D9B8B',3)}
def rename(w,mapping):
    op=w>>26
    if op==0:shifts=(21,16,11)
    elif op in (49,57):shifts=(21,)
    elif op==17:shifts=(16,) if (w>>21&31) in (0,4) else ()
    else:
        assert op in (4,5,8,9,15,32,33,35,36,37,40,41,43),hex(w);shifts=(21,16)
    for shift in shifts:
        reg=w>>shift&31
        if reg in mapping:w=(w&~(31<<shift))|(mapping[reg]<<shift)
    return w
def normalized(words,refs):
    assert len(words)==150 and words[0]==0x27bdffd0 and words[148:]==(0x03e00008,0x27bd0030)
    out=list(words);bindings={p:list(v) for p,v in refs.items()}
    for low,high,mapping in REGIONS:
        assert set(mapping)==set(mapping.values())
        for i in range(low,high+1):out[i]=rename(out[i],mapping)
    for i,(old,new,addend) in ALIASES.items():
        assert SYMBOLS[old]+addend==SYMBOLS[new]
        kind='R_MIPS_HI16' if i in (39,59) else 'R_MIPS_LO16'
        assert bindings[4*i]==[(kind,old)]
        assert (out[i]&65535)==(0 if kind=='R_MIPS_HI16' else addend)
        if kind=='R_MIPS_LO16':out[i]=(out[i]&0xffff0000)|((out[i]-addend)&65535)
        bindings[4*i]=[(kind,new)]
    return tuple(out),bindings
def assemble(text,label):
    src=O/(label+'.s');obj=O/(label+'.o');assert not src.exists() and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',obj.relative_to(C).as_posix(),src.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-assembly.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def identities(p):
    text,fs,rs=parse_object(p)
    return {n:dict(body=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),size=f['size'],refs={str(at-f['value']):[list(v) for v in rows] for at,rows in rs.items() if f['value']<=at<f['value']+f['size']}) for n,f in fs.items()}
def main():
    dest=O/'qualification-v13.json';assert not dest.exists()
    record=json.loads((O/'candidate-v8.json').read_bytes());assert(record['words'],record['frame'],record['direct_words'],record['unchanged_raw_neighbors'])==(150,48,140,3)
    original=assemble((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-v13c')
    data,refs=payload(RAW,FN);truth,trefs=payload(original,FN);words=struct.unpack('>150I',data);expected=struct.unpack('>150I',truth);actual,bindings=normalized(words,refs)
    assert actual==expected and bindings==trefs
    assert tuple(bound_blob(data,refs,SYMBOLS))[:115]==tuple(bound_blob(truth,trefs,SYMBOLS))[:115]
    assert tuple(bound_blob(struct.pack('>150I',*actual),bindings,SYMBOLS))==struct.unpack('>150I',(O/'original-target.bin').read_bytes())
    assert same_functions(BEFORE,RAW,(FN,))==3 and normalized_pools(BEFORE)==normalized_pools(RAW)
    old=OLD_GUARDS.read_bytes();fields=next(csv.reader(old.decode().splitlines()));prior=list(csv.DictReader(old.decode().splitlines()));assert not any(r['filename']==OWNER or r['function']==FN for r in prior)
    spec=lambda rows:'|'.join(k+':'+n for k,n in rows) or '-';rows=[]
    for i,(a,b) in enumerate(zip(words,actual)):
        if a!=b or refs.get(4*i,[])!=bindings.get(4*i,[]):
            note='Canonicalize fixed retail reset-array end alias' if i in ALIASES else 'Normalize closed reset-loop scratch register allocation'
            rows.append(dict(filename=OWNER,function=FN,offset='0x%03X'%(4*i),expected='0x%08X'%a,replacement='0x%08X'%b,expected_relocations=spec(refs.get(4*i,())),replacement_relocations=spec(bindings.get(4*i,())),note=note,insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==14 and sum(r['note'].startswith('Canonicalize') for r in rows)==4
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\r\n' if b'\r\n' in old else '\n').writerows(rows);assert old.endswith(b'\n');proposed=old+stream.getvalue().encode()
    if GUARDS.exists():assert GUARDS.read_bytes()==proposed
    else:GUARDS.write_bytes(proposed)
    emit=lambda obj,guards,override=None:pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=override)
    before=assemble(emit(BEFORE,OLD_GUARDS),'before-v13c-layout')
    reference=assemble(emit(BEFORE,OLD_GUARDS,{FN:original}),'reference-v13c-layout')
    fitted=assemble(emit(RAW,GUARDS),'selected-v13c-layout')
    assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
    assert reference.read_bytes()==fitted.read_bytes() and same_functions(before,fitted,(FN,))==3 and normalized_pools(before)==normalized_pools(fitted)
    # Independently supply the generated padder with the four frozen original
    # routines' address inventory; its output must carry identical functions.
    ownerasm=O/'owner-retail-v13.s';assert not ownerasm.exists();texts=[];rom=(R/'conker/conker.us.bin').read_bytes()
    assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    layout=list(csv.reader((B/'conker/retail_layout.us.txt').read_text().splitlines()))[1:]
    for row in layout:
        if row[1]!=OWNER:continue
        name=row[2];start,end=map(lambda v:int(v,16),row[3:5]);lines=['glabel '+name]
        for va in range(start,end,4):
            offset=0x2d4b0+va-0x15000000;word=struct.unpack_from('>I',rom,offset)[0];lines.append('/* %X %X %08X */ .word 0x%08X'%(offset,va,word,word))
        lines.append('endlabel '+name);texts.append('\n'.join(lines))
    assert len(texts)==4;ownerasm.write_text('\n'.join(texts))
    generated=assemble(pg.emit_padded_assembly(RAW,ownerasm,word_patches_path=GUARDS,filename=OWNER),'selected-v13-generated')
    assert identities(generated)==identities(fitted)
    controls=0
    for i in (0,11,39,40,59,60,115,120,132,149):
        bad=list(words);bad[i]^=0x04000000
        try:a,b=normalized(tuple(bad),refs);assert a==expected and b==trefs
        except AssertionError:controls+=1
        else:raise AssertionError('Ineffective source/binding/ABI control')
    (O/'selected-v13.c').write_bytes((O/'candidate-v8.c').read_bytes())
    report=dict(passed=True,body_words=150,slot_words=152,frame=48,bound_raw_exact_words=140,unguarded_words=136,new_guards=14,scratch_register_guards=10,alias_relocation_rows=4,fixed_alias_groups=[['D_800D9B78','D_800D9B84',12],['D_800D9B88','D_800D9B8B',3]],all_physical_stack_homes_and_entry_exit_saves_fixed=True,whole_padded_owner_equals_independent_original_substitution=True,both_padders_all_functions_and_bindings_equal=True,other3_raw_padded_functions_fixed=True,prior_owner_guards=0,all_old_guard_rows_fixed=True,net_insertions=0,net_omissions=0,alignment_words=2,effective_controls=controls,API='void(s32)',category_forwarded_to_existing_void_s32_helper=True,existing_allocator_API='u8 *(s32)',source_SHA256=sha(O/'selected-v13.c'),padded_SHA256=sha(fitted),guard_SHA256=sha(GUARDS),source_installed=False,new_matching_credit=0,remaining_gates=['structural live-range proof','guest/native and actual caller qualification','independent linked rebases preserving alias groups','actual Make and complete-image prediction','both tool namespaces','production/recount/docs/graph/commits'])
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
