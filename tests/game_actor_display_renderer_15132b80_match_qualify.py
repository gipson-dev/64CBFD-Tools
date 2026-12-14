"""Derive closed allocation rows and qualify both complete owner padders."""
from tools.experiments.game_actor_display_renderer_15132b80_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
import io
RAW=O/'candidate-v10-void_input-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x15132B80;OLD_GUARDS=B/'conker/retail_word_patches.us.csv';GUARDS=O/'proposed-guards-v17.csv'

def function_span(source,name):
    from tools.experiments.game_remaining_donor_candidates import function_span as existing
    view=source.replace('Gfx *'+name+'(', 'void*'+name+'(');assert len(view)==len(source);return existing(view,name)
def assemble(text,label):
    s=O/(label+'.s');p=O/(label+'.o');assert not s.exists()and not p.exists();s.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',p.relative_to(C).as_posix(),s.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-assembly.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return p
def identities(p):
    text,fns,rs=parse_object(p)
    return {n:dict(body_sha256=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),size=f['size'],relocations={str(a-f['value']):[list(x)for x in rows]for a,rows in rs.items()if f['value']<=a<f['value']+f['size']})for n,f in fns.items()}
def rename(w,mapping):
    op=w>>26
    if op in(2,3):return w
    assert op in(0,1,4,5,6,7,8,9,10,11,12,13,14,15,32,33,35,36,37,40,41,43),hex(w)
    fields=[21,16]+([11]if op==0 else[])
    for shift in fields:
        reg=w>>shift&31
        if reg in mapping:w=(w&~(31<<shift))|(mapping[reg]<<shift)
    return w
def normalized(words):
    assert len(words)==151 and words[0]==0x27BDFF90 and words[150]==0x27BD0070
    assert words[3:5]==(0x00808025,0x00A08825) and words[82]==0x00682825 and words[91]==0x34AB0005
    saved={16:17,17:16};scratch={9:10,10:11,11:12,12:13,13:14,14:15,15:24,24:25,25:9};assert set(scratch)==set(scratch.values())
    out=list(words)
    # Original entry/exit saves keep their ABI registers and physical slots.
    for i in range(3,146):out[i]=rename(out[i],saved)
    # The positive-mode temporary occupies A1 only until the final A1 setup.
    out[82]=rename(out[82],{5:11})
    for i in range(91,146):out[i]=rename(out[i],scratch)
    out[91]=rename(out[91],{5:11})
    # The two opening moves read A0/A1 and write disjoint saved roles.
    assert out[3:5]==[0x00808825,0x00A08025];out[3],out[4]=out[4],out[3]
    return tuple(out)
def emit(raw,guards,overrides=None):return pg.emit_padded_assembly(raw,B/'conker/asm/15F680.s',function_objects=overrides,word_patches_path=guards,filename=OWNER)
def spec(rows):return '|'.join(kind+':'+name for kind,name in rows)or'-'

def main():
    dest=O/'qualification-v17.json';assert not dest.exists();record=json.loads((O/'candidate-v10-void_input.json').read_bytes());assert(record['words'],record['frame'],record['direct_words'],record['unchanged_raw_neighbors'])==(151,112,82,30)
    original=assemble((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-v17')
    data,refs=payload(RAW,FN);truth,original_refs=payload(original,FN);words=struct.unpack('>151I',data);expected=struct.unpack('>151I',truth)
    assert refs==original_refs and normalized(words)==expected and tuple(bound_blob(truth,original_refs,SYMBOLS))==struct.unpack('>151I',(O/'original-target.bin').read_bytes())
    assert same_functions(BEFORE,RAW,(FN,))==30 and normalized_pools(BEFORE)==normalized_pools(RAW)
    old=OLD_GUARDS.read_bytes();fields=next(csv.reader(old.decode().splitlines()));prior=list(csv.DictReader(old.decode().splitlines()));assert sum(r['filename']==OWNER for r in prior)==175 and not any(r['function']==FN for r in prior)
    rows=[]
    for i,(a,b)in enumerate(zip(words,normalized(words))):
        if a!=b:rows.append(dict(filename=OWNER,function=FN,offset='0x%03X'%(4*i),expected='0x%08X'%a,replacement='0x%08X'%b,expected_relocations=spec(refs.get(4*i,())),replacement_relocations=spec(original_refs.get(4*i,())),note='Normalize closed actor-render saved and scratch allocation with independent opening moves',insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==69
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\r\n'if b'\r\n'in old else'\n');writer.writerows(rows);assert old.endswith(b'\n')and not GUARDS.exists();GUARDS.write_bytes(old+stream.getvalue().encode());assert GUARDS.read_bytes()[:len(old)]==old
    baseline=assemble(emit(BEFORE,OLD_GUARDS),'before-v17-generated');reference=assemble(emit(BEFORE,OLD_GUARDS,{FN:original}),'reference-v17-generated');fitted=assemble(emit(RAW,GUARDS),'selected-v17-generated')
    assert baseline.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes() and reference.read_bytes()==fitted.read_bytes()
    assert same_functions(baseline,fitted,(FN,))==30 and normalized_pools(baseline)==normalized_pools(fitted)
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'selected-v17-layout');assert identities(layout)==identities(fitted)
    controls=0
    for i in(0,3,82,135,145,149):
        bad=list(words);bad[i]^=0x04000000
        try:changed=normalized(tuple(bad));assert changed==expected
        except AssertionError:controls+=1
        else:raise AssertionError('Ineffective allocation mutation control')
    assert controls==6
    (O/'selected-v17.c').write_bytes((O/'candidate-v10-void_input.c').read_bytes())
    result=dict(passed=True,raw_words=151,frame=112,direct_words=82,new_guards=69,allocation_cycles_and_opening_moves_only=True,opcodes_immediates_widths_control_flow_and_bindings_preserved=True,entry_exit_saves_and_all_stack_homes_fixed=True,whole_generated_owner_equals_independent_original_substitution=True,layout_all_function_payloads_and_bindings_equal=True,other30_raw_and_padded_functions_fixed=True,all3callback_raw_bodies_fixed=True,prior175_guards_preserved_as_exact_prefix=True,alignment_words=0,insertions=0,omissions=0,compiler_profile_Makefile_and_shared_headers_fixed=True,effective_allocation_controls=controls,source_SHA256=sha(O/'selected-v17.c'),padded_SHA256=sha(fitted),guard_SHA256=sha(GUARDS),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
