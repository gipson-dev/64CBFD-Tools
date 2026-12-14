"""Derive two equality-branch commutations and qualify the complete 152-word slot."""
from tools.experiments.game_actor_water_script_flags_15103430_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
import io
RAW=O/'candidate-v10-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x15103430
OLD_GUARDS=B/'conker/retail_word_patches.us.csv';GUARDS=O/'proposed-guards-v12.csv'
def normalized(words):
    assert len(words)==149 and words[0]==0x27bdffd8 and words[145:]==(0x8fb00018,0x27bd0028,0x03e00008,0)
    out=list(words)
    for i,immediate in((25,15),(127,16)):
        w=words[i];assert w>>26==5 and w>>21&31==2 and w>>16&31==3 and w&65535==immediate
        out[i]=(w&~0x03ff0000)|(3<<21)|(2<<16)
    return tuple(out)
def assemble(text,label):
    src=O/(label+'.s');obj=O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',obj.relative_to(C).as_posix(),src.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-assembly.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def identities(p):
    text,fs,rs=parse_object(p)
    return {n:dict(body=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),size=f['size'],refs={str(at-f['value']):[list(v)for v in rows]for at,rows in rs.items()if f['value']<=at<f['value']+f['size']})for n,f in fs.items()}
def main():
    dest=O/'qualification-v12.json';assert not dest.exists();record=json.loads((O/'candidate-v10.json').read_bytes());assert(record['words'],record['frame'],record['direct_words'],record['unchanged_raw_neighbors'])==(149,40,147,0)
    original=assemble((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-v12');data,refs=payload(RAW,FN);truth,trefs=payload(original,FN);words=struct.unpack('>149I',data);expected=struct.unpack('>149I',truth);actual=normalized(words)
    assert actual==expected and refs==trefs and normalized(tuple(bound_blob(data,refs,SYMBOLS)))==tuple(bound_blob(truth,trefs,SYMBOLS))==struct.unpack('>149I',(O/'original-target.bin').read_bytes())
    assert same_functions(BEFORE,RAW,(FN,))==0 and normalized_pools(BEFORE)==normalized_pools(RAW)
    old=OLD_GUARDS.read_bytes();fields=next(csv.reader(old.decode().splitlines()));prior=list(csv.DictReader(old.decode().splitlines()));assert not any(r['filename']==OWNER or r['function']==FN for r in prior)
    spec=lambda rows:'|'.join(k+':'+n for k,n in rows)or'-';rows=[]
    for i,(a,b)in enumerate(zip(words,actual)):
        if a!=b:rows.append(dict(filename=OWNER,function=FN,offset='0x%03X'%(4*i),expected='0x%08X'%a,replacement='0x%08X'%b,expected_relocations=spec(refs.get(4*i,())),replacement_relocations=spec(trefs.get(4*i,())),note='Normalize symmetric category equality branch operand order',insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==2;stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\r\n'if b'\r\n'in old else'\n').writerows(rows);assert old.endswith(b'\n')and not GUARDS.exists();GUARDS.write_bytes(old+stream.getvalue().encode());assert GUARDS.read_bytes().startswith(old)
    emit=lambda obj,guards,override=None:pg.emit_padded_assembly(obj,B/'conker/asm/1308E0.s',function_objects=override,word_patches_path=guards,filename=OWNER)
    before=assemble(emit(BEFORE,OLD_GUARDS),'before-v12-generated');reference=assemble(emit(BEFORE,OLD_GUARDS,{FN:original}),'reference-v12-generated');fitted=assemble(emit(RAW,GUARDS),'selected-v12-generated')
    assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()and reference.read_bytes()==fitted.read_bytes()and normalized_pools(before)==normalized_pools(fitted)
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'selected-v12-layout');assert identities(layout)==identities(fitted)
    padded=tuple(bound_blob(*payload(fitted,FN),SYMBOLS));assert padded==struct.unpack('>149I',(O/'original-target.bin').read_bytes());text,fs,_=parse_object(fitted);assert len(text)==608 and text[-12:]==bytes(12)and fs[FN]['size']==596
    controls=0
    for i in(0,4,7,25,46,48,127,147):
        bad=list(words);bad[i]^=0x04000000
        try:assert normalized(tuple(bad))==expected
        except AssertionError:controls+=1
        else:raise AssertionError('Ineffective source/ABI control')
    (O/'selected-v12.c').write_bytes((O/'candidate-v10.c').read_bytes())
    row=dict(passed=True,raw_words=149,slot_words=152,frame=40,direct_words=147,new_guards=2,two_symmetric_BNE_operand_swaps_only=True,all_register_values_stack_homes_and_access_order_fixed=True,whole_generated_owner_equals_independent_original_substitution=True,layout_all_payloads_and_bindings_equal=True,owner_functions=1,prior_owner_guards=0,all_old_guard_bytes_fixed=True,net_insertions=0,net_omissions=0,alignment_words=3,effective_controls=controls,actual_callback_interface='void(s32)',actor_SDK_type='struct108',helper_interface='s32(s32,...)',source_SHA256=sha(O/'selected-v12.c'),padded_SHA256=sha(fitted),guard_SHA256=sha(GUARDS),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
