"""Derive the closed join/counter schedules and qualify both complete padders."""
from tools.experiments.game_transformed_quad_150cd59c_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
import io
RAW=O/'candidate-v8-fresh-home-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x150CD59C
OLD_GUARDS=B/'conker/retail_word_patches.us.csv';GUARDS=O/'proposed-guards-v12.csv'

def rename(w,m):
    op=w>>26
    if op in (2,3):return w
    if op==17:
        fields=[16]if w>>21&31 in (0,4)else[]
    elif op in (49,53,57,61):fields=[21]
    elif op==0:fields=[21,16,11]
    else:
        assert op in (1,4,5,6,7,8,9,10,11,12,13,14,15,32,33,35,36,37,40,41,43),hex(w)
        fields=[21]if op in (1,6,7)else[21,16]
    for shift in fields:
        reg=w>>shift&31
        if reg in m:w=(w&~(31<<shift))|(m[reg]<<shift)
    return w

def normalized(words):
    assert len(words)==151 and words[0]==0x27BDFF28 and words[-1]==0x27BD00D8
    assert words[40]==words[43]==0xC604002C and words[44]==0x4480A000
    assert words[45]==0x27B4008C and words[49]==0x02802025
    out=list(words)
    # Two mutually exclusive width loads join after the floating zero. Derive
    # both path-local zero initializations from the one actual source MTC1.
    out[40]=out[43]=words[44]
    for a,b in ((44,45),(45,40),(46,49),(47,46),(48,47),(49,48)):out[a]=words[b]
    # The early S1 counter becomes S0 only after the actor's last use. Split
    # its one source clear across the false-delay and true fallthrough paths.
    assert words[75]==0x00008825 and words[76]==0x2413000C and words[80]==0x27B2005C
    assert words[87]==0x4500000C and words[88]==0 and 87+1+(words[87]&65535)==100
    out[75]=words[76];out[76]=words[80]
    out[80:86]=words[81:87]
    out[86]=(words[87]&0xFFFF0000)|0x20000|(100-(86+1))
    clear=rename(words[75],{17:16});assert clear==0x00008025
    out[87]=out[99]=clear;out[88:99]=words[89:100]
    # Within the closed vertex loop only, exchange point/counter saved roles.
    # Entry/exit saves, physical homes and every FPR number remain untouched.
    swap={16:17,17:16}
    for i in range(100,141):out[i]=rename(words[i],swap)
    # Move the source counter commit to the branch delay; its old delay store
    # runs before that branch on both paths. No memory event changes order.
    assert words[125]==0x01C08825 and words[139]==0x1420FFD8 and words[140]==0xAFAD00D0
    out[125:138]=[rename(w,swap)for w in words[126:139]]
    out[138]=rename(words[140],swap);out[139]=words[139];out[140]=rename(words[125],swap)
    return tuple(out)

def assemble(text,label):
    src=O/(label+'.s');obj=O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',obj.relative_to(C).as_posix(),src.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-assembly.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj

def identities(p):
    text,fs,rs=parse_object(p)
    return {n:dict(body=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),size=f['size'],refs={str(at-f['value']):[list(v)for v in rows]for at,rows in rs.items()if f['value']<=at<f['value']+f['size']})for n,f in fs.items()}

def main():
    dest=O/'qualification-v12.json';assert not dest.exists()
    record=json.loads((O/'candidate-v8-fresh-home.json').read_bytes());assert(record['words'],record['frame'],record['direct_words'],record['unchanged_raw_neighbors'])==(151,216,95,4)
    original=assemble((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-v12')
    data,refs=payload(RAW,FN);truth,original_refs=payload(original,FN);words=struct.unpack('>151I',data);expected=struct.unpack('>151I',truth)
    actual=normalized(words)
    assert refs==original_refs and actual==expected,[(i,'%08X'%a,'%08X'%b)for i,(a,b)in enumerate(zip(actual,expected))if a!=b]
    assert tuple(bound_blob(truth,original_refs,SYMBOLS))==struct.unpack('>151I',(O/'original-target.bin').read_bytes())
    assert same_functions(BEFORE,RAW,(FN,))==4 and normalized_pools(BEFORE)==normalized_pools(RAW)
    old=OLD_GUARDS.read_bytes();fields=next(csv.reader(old.decode().splitlines()));prior=list(csv.DictReader(old.decode().splitlines()))
    assert sum(r['filename']==OWNER for r in prior)==7 and not any(r['function']==FN for r in prior)
    spec=lambda r:'|'.join(k+':'+n for k,n in r)or'-';rows=[]
    for i,(a,b)in enumerate(zip(words,actual)):
        if a!=b:rows.append(dict(filename=OWNER,function=FN,offset='0x%03X'%(4*i),expected='0x%08X'%a,replacement='0x%08X'%b,expected_relocations=spec(refs.get(4*i,())),replacement_relocations=spec(original_refs.get(4*i,())),note='Normalize closed quad join schedules and actor-to-loop saved-role lifetime',insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==56
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\r\n'if b'\r\n'in old else'\n');writer.writerows(rows)
    assert old.endswith(b'\n')and not GUARDS.exists();GUARDS.write_bytes(old+stream.getvalue().encode());assert GUARDS.read_bytes().startswith(old)
    emit=lambda raw,guards,overrides=None:pg.emit_padded_assembly(raw,B/'conker/asm/FA360.s',function_objects=overrides,word_patches_path=guards,filename=OWNER)
    before=assemble(emit(BEFORE,OLD_GUARDS),'before-v12-generated');reference=assemble(emit(BEFORE,OLD_GUARDS,{FN:original}),'reference-v12-generated');fitted=assemble(emit(RAW,GUARDS),'selected-v12-generated')
    assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()and reference.read_bytes()==fitted.read_bytes()
    assert same_functions(before,fitted,(FN,))==4 and normalized_pools(before)==normalized_pools(fitted)
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'selected-v12-layout');assert identities(layout)==identities(fitted)
    controls=0
    for i in (0,40,44,75,87,88,125,140,148):
        bad=list(words);bad[i]^=0x04000000
        try:assert normalized(tuple(bad))==expected
        except AssertionError:controls+=1
        else:raise AssertionError('Ineffective source/ABI scheduling control')
    assert controls==9
    (O/'selected-v12.c').write_bytes((O/'candidate-v8-fresh-home.c').read_bytes())
    report=dict(passed=True,raw_words=151,frame=216,direct_words=95,new_guards=56,source_derived_three_closed_schedules_and_loop_role_exchange=True,conditional_clones_derived_from_existing_initializations=True,false_branch_annul_and_counter_delay_commit_explicit=True,all_FP_arithmetic_operand_order_and_bindings_fixed=True,physical_stack_homes_and_all_entry_exit_saves_fixed=True,whole_generated_owner_equals_independent_original_substitution=True,layout_all_function_payloads_and_bindings_equal=True,other4_raw_padded_functions_fixed=True,prior7_owner_guards_and_all_old_rows_fixed=True,net_insertions=0,net_omissions=0,alignment_words=0,effective_controls=controls,source_SHA256=sha(O/'selected-v12.c'),padded_SHA256=sha(fitted),guard_SHA256=sha(GUARDS),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
