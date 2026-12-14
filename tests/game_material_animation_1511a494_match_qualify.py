"""Check the two independent LO16 moves and every payload of the five-stage owner."""
from tools.experiments.game_material_animation_1511a494_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
import io
LABEL='candidate-v38-04'
RAW=O/(LABEL+'-owner.o')
BEFORE=O/'baseline-v4-owner.o'
ENTRY=0x1511A494
OLD_GUARDS=B/'conker/retail_word_patches.us.csv'
GUARDS=O/'proposed-guards-v40.csv'

def permute(words,refs):
    # The two ADDIUs consume their own distinct LUI definitions. No load,
    # branch, call, faulting arithmetic or observation lies between them.
    assert len(words)==154 and tuple(words[6:13])==(0x3c070000,0x3c080000,0x3c060000,0x4825,0x24e70000,0x25080000,0x24c60000)
    for i,j,name in [(6,10,'D_80089324'),(7,11,'D_80089444'),(8,12,'D_800BE9F0')]:
        assert list(refs[4*i])==[('R_MIPS_HI16',name)] and list(refs[4*j])==[('R_MIPS_LO16',name)]
    result=list(words)
    result[10],result[12]=words[12],words[10]
    bindings=dict(refs)
    bindings[40],bindings[48]=refs[48],refs[40]
    return struct.pack('>154I',*result),bindings

def assemble(text,label):
    src=O/(label+'.s');obj=O/(label+'.o')
    assert not src.exists() and not obj.exists()
    src.write_text(text)
    cmd=['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',obj.relative_to(C).as_posix(),src.relative_to(C).as_posix()]
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True)
    (O/(label+'-assembly.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj

def identities(p):
    text,fs,rs=parse_object(p)
    return {n:dict(body=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),size=f['size'],refs={str(at-f['value']):[list(v)for v in rows]for at,rows in rs.items()if f['value']<=at<f['value']+f['size']})for n,f in fs.items()}

def main():
    dest=O/'qualification-v40.json'
    assert not dest.exists()
    record=json.loads((O/(LABEL+'.json')).read_bytes())
    assert (record['words'],record['frame'],record['direct_words'],record['unchanged_raw_neighbors'])==(154,104,152,83)
    data,refs=payload(RAW,FN)
    words=struct.unpack('>154I',data)
    chosen,bindings=permute(words,refs)
    original=assemble((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-v40')
    truth,trefs=payload(original,FN)
    assert chosen==truth and bindings==trefs
    expected=struct.unpack('>154I',(O/'original-target.bin').read_bytes())
    assert tuple(bound_blob(chosen,bindings,SYMBOLS))==expected
    assert same_functions(BEFORE,RAW,(FN,))==83 and normalized_pools(BEFORE)==normalized_pools(RAW)
    old=OLD_GUARDS.read_bytes()
    fields=next(csv.reader(old.decode().splitlines()))
    prior=list(csv.DictReader(old.decode().splitlines()))
    assert sum(r['filename']==OWNER for r in prior)==790 and not any(r['function']==FN for r in prior)
    spec=lambda rows:'|'.join(k+':'+n for k,n in rows)or'-'
    rows=[]
    for i in (10,12):
        rows.append(dict(filename=OWNER,function=FN,offset='0x%03X'%(4*i),expected='0x%08X'%words[i],replacement='0x%08X'%words[22-i],expected_relocations=spec(refs[4*i]),replacement_relocations=spec(bindings[4*i]),note='Schedule independent animation table and category address additions',insert_after='',insert_after_relocations='',omit='false'))
    stream=io.StringIO(newline='')
    csv.DictWriter(stream,fieldnames=fields,lineterminator='\r\n'if b'\r\n'in old else'\n').writerows(rows)
    assert old.endswith(b'\n')and not GUARDS.exists()
    GUARDS.write_bytes(old+stream.getvalue().encode())
    emit=lambda obj,guards,override=None:pg.emit_padded_assembly(obj,B/'conker/asm/142560.s',function_objects=override,word_patches_path=guards,filename=OWNER)
    before=assemble(emit(BEFORE,OLD_GUARDS),'before-v40-generated')
    reference=assemble(emit(BEFORE,OLD_GUARDS,{FN:original}),'reference-v40-generated')
    fitted=assemble(emit(RAW,GUARDS),'selected-v40-generated')
    assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
    assert reference.read_bytes()==fitted.read_bytes() and normalized_pools(before)==normalized_pools(fitted)
    assert same_functions(before,fitted,(FN,))==83
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'selected-v40-layout')
    assert identities(layout)==identities(fitted)
    assert tuple(bound_blob(*payload(fitted,FN),SYMBOLS))==expected
    assert parse_object(fitted)[1][FN]['size']==616
    controls=0
    for i in(0,6,7,8,9,10,11,12,42,43,44,133,152):
        bad=list(words);bad[i]^=0x04000000
        try:assert permute(bad,refs)==(truth,trefs)
        except AssertionError:controls+=1
        else:raise AssertionError('Ineffective control')
    (O/'selected-v40.c').write_bytes((O/(LABEL+'.c')).read_bytes())
    row=dict(passed=True,raw_words=154,slot_words=154,frame=104,direct_words=152,new_guards=2,LO16_order_only=[10,12],whole_generated_owner_equals_independent_original_substitution=True,layout_all_payloads_and_bindings_equal=True,owner_functions=84,unchanged_neighbors=83,prior_owner_guards=790,all_old_guard_bytes_fixed=True,net_insertions=0,net_omissions=0,alignment_words=0,effective_controls=controls,source_SHA256=sha(O/'selected-v40.c'),padded_SHA256=sha(fitted),guard_SHA256=sha(GUARDS),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
