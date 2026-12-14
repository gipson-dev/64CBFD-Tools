"""Derive one closed ten-register scratch cycle and qualify the complete owner."""
from tools.experiments.game_attached_owner_effect_150f0bec_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
import io
RAW=O/('candidate-v10b-actual-owner'+'-owner.o');BEFORE=O/'baseline-v4-owner.o';ENTRY=0x150F0BEC
OLD_GUARDS=B/'conker/retail_word_patches.us.csv';GUARDS=O/'proposed-guards-v12.csv'
CYCLE={11:14,14:13,13:12,12:15,15:24,24:25,25:10,10:9,9:8,8:11}
def rename(w):
    op=w>>26
    if op in(2,3):return w
    if op==17:shifts=[16]if w>>21&31 in(0,4)else[]
    elif op in(49,53,57,61):shifts=[21]
    elif op==0:shifts=[21,16,11]
    else:
        assert op in(4,5,8,9,12,13,15,32,33,35,36,37,40,41,43),hex(w);shifts=[21,16]
    for shift in shifts:
        r=w>>shift&31
        if r in CYCLE:w=(w&~(31<<shift))|(CYCLE[r]<<shift)
    return w
def normalized(words):
    assert len(words)==151 and words[0]==0x3c01437a and words[1]==0x27bdff50 and words[148:]==(0x27bd00b0,0x03e00008,0)
    assert set(CYCLE)==set(CYCLE.values())==set(range(8,16))|{24,25}
    return tuple(rename(w)if 88<=i<=135 else w for i,w in enumerate(words))
def assemble(text,label):
    src=O/(label+'.s');obj=O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    x=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',obj.relative_to(C).as_posix(),src.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-assembly.log')).write_text(x.stdout+x.stderr);assert x.returncode==0 and not(x.stdout or x.stderr),x.stderr;return obj
def identities(p):
    text,fs,rs=parse_object(p)
    return {n:dict(body=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),size=f['size'],refs={str(at-f['value']):[list(v)for v in rows]for at,rows in rs.items()if f['value']<=at<f['value']+f['size']})for n,f in fs.items()}
def main():
    dest=O/'qualification-v12.json';assert not dest.exists();record=json.loads((O/'candidate-v10b-actual-owner.json').read_bytes());assert(record['words'],record['frame'],record['direct_words'],record['unchanged_raw_neighbors'])==(151,176,127,43)
    original=assemble((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-v12');data,refs=payload(RAW,FN);truth,trefs=payload(original,FN);words=struct.unpack('>151I',data);expected=struct.unpack('>151I',truth);actual=normalized(words)
    assert actual==expected and refs==trefs and normalized(tuple(bound_blob(data,refs,SYMBOLS)))==tuple(bound_blob(truth,trefs,SYMBOLS))==struct.unpack('>151I',(O/'original-target.bin').read_bytes())
    assert same_functions(BEFORE,RAW,(FN,))==43 and normalized_pools(BEFORE)==normalized_pools(RAW)
    old=OLD_GUARDS.read_bytes();fields=next(csv.reader(old.decode().splitlines()));prior=list(csv.DictReader(old.decode().splitlines()));assert sum(r['filename']==OWNER for r in prior)==273 and not any(r['function']==FN for r in prior)
    spec=lambda rows:'|'.join(k+':'+n for k,n in rows)or'-';rows=[]
    for i,(a,b)in enumerate(zip(words,actual)):
        if a!=b:rows.append(dict(filename=OWNER,function=FN,offset='0x%03X'%(4*i),expected='0x%08X'%a,replacement='0x%08X'%b,expected_relocations=spec(refs.get(4*i,())),replacement_relocations=spec(trefs.get(4*i,())),note='Normalize closed attached-effect scratch register allocation',insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==24;stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\r\n'if b'\r\n'in old else'\n');writer.writerows(rows);assert old.endswith(b'\n')and not GUARDS.exists();GUARDS.write_bytes(old+stream.getvalue().encode());assert GUARDS.read_bytes().startswith(old)
    emit=lambda obj,guards,override=None:pg.emit_padded_assembly(obj,B/'conker/asm/11C2B0.s',function_objects=override,word_patches_path=guards,filename=OWNER)
    before=assemble(emit(BEFORE,OLD_GUARDS),'before-v12-generated');reference=assemble(emit(BEFORE,OLD_GUARDS,{FN:original}),'reference-v12-generated');fitted=assemble(emit(RAW,GUARDS),'selected-v12-generated')
    assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()and reference.read_bytes()==fitted.read_bytes()and same_functions(before,fitted,(FN,))==43 and normalized_pools(before)==normalized_pools(fitted)
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'selected-v12-layout');assert identities(layout)==identities(fitted)
    controls=0
    for i in(0,1,78,88,100,113,115,131,148):
        bad=list(words);bad[i]^=0x04000000
        try:assert normalized(tuple(bad))==expected
        except AssertionError:controls+=1
        else:raise AssertionError('Ineffective source/ABI control')
    (O/'selected-v12.c').write_bytes((O/'candidate-v10b-actual-owner.c').read_bytes())
    report=dict(passed=True,raw_words=151,frame=176,direct_words=127,new_guards=24,one_closed_ten_GPR_scratch_cycle_only=True,all_opcodes_immediates_branches_delay_effects_and_FP_registers_fixed=True,all_physical_stack_homes_and_entry_exit_saves_fixed=True,whole_generated_owner_equals_independent_original_substitution=True,layout_all_function_payloads_and_bindings_equal=True,other43_raw_padded_functions_fixed=True,prior273_owner_guards_and_all_old_rows_fixed=True,net_insertions=0,net_omissions=0,alignment_words=0,effective_controls=controls,actual_caller_struct127_type_reused=True,source_SHA256=sha(O/'selected-v12.c'),padded_SHA256=sha(fitted),guard_SHA256=sha(GUARDS),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
