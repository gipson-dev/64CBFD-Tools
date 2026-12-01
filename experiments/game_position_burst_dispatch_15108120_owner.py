from tools.experiments import game_position_burst_dispatch_15108120_packet as target_packet
"""Guard only proved FP names/schedule/bindings, preserving all 108 slot words."""
import csv,hashlib,io,json,shutil,struct,subprocess,sys
from tools.experiments import game_position_burst_dispatch_15108120_compile as r
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
OWNER='generated_1355D0';LABEL='range-first-early';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
    label='replay-'+label
    src=r.O/(label+'.s');obj=src.with_suffix('.o');src.write_text(text);p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=r.R,capture_output=True,text=True);assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr;return obj
def emit(raw,kind,guards,override=None):
    if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,r.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=override),r.O/'original-owner.s')
    return pg.emit_padded_assembly(raw,r.O/'original-owner.s',filename=OWNER,word_patches_path=guards,function_objects=override)
def main():
    target_packet.prepare()
    assert json.loads((r.O/'replay-block-proof.json').read_bytes())['checked_words']==42
    assert json.loads((r.O/'replay-guest-screen.json').read_bytes())['executions']==692
    assert json.loads((r.O/'replay-native-screen.json').read_bytes())['executions']==867
    original=assemble((r.O/'original-target.s').read_text(),'original-target');raw=r.O/(LABEL+'-owner.o');before=r.O/'baseline-recipe-owner.o';old=r.B/'conker/retail_word_patches.us.csv';prior=old.read_bytes();assert prior==(r.R/'conker/retail_word_patches.us.csv').read_bytes()
    a,ar=r.payload(raw,r.FN);b,br=r.payload(original,r.FN);assert len(a)==len(b)==420
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};assert struct.pack('>105I',*r.bound_blob(b,br,syms))==(r.O/'original-function.bin').read_bytes()
    fields=next(csv.reader(io.StringIO(prior.decode())));rows=[]
    def refs(values,off):return'|'.join(k+':'+n for k,n in values.get(off,[]))or'-'
    for off in range(0,420,4):
        av,bv=struct.unpack_from('>I',a,off)[0],struct.unpack_from('>I',b,off)[0];x,y=refs(ar,off),refs(br,off)
        if av==bv and x==y:continue
        rows.append(dict(filename=OWNER,function=r.FN,offset=hex(off),expected=f'0x{av:08X}',replacement=f'0x{bv:08X}',expected_relocations=x,replacement_relocations=y,note='Normalize proved packet-store schedule and dead caller-saved FP names; retain exact global bindings',insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==42;out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows);guards=r.O/'replay-proposed-guards.csv';guards.write_bytes(prior+out.getvalue().encode());results={}
    for phase,obj,manifest in(('before',before,old),('selected',raw,guards)):
        for kind in('generic','generated'):
            result=assemble(emit(obj,kind,manifest),phase+'-'+kind+'-owner');results[phase,kind]=result
            if phase=='before':assert result.read_bytes()==(r.O/'before-owner.o').read_bytes(),(phase,kind)
            else:
                assert r.payload(result,r.FN)==(b,br),(phase,kind)
                assert r.same_functions(r.O/'before-owner.o',result,{r.FN})==0
                assert r.normalized_pools(result)==r.normalized_pools(r.O/'before-owner.o')
                independent=assemble(emit(obj,kind,old,{r.FN:original}),'independent-original-'+kind+'-owner');assert independent.read_bytes()==result.read_bytes(),kind
    assert results['selected','generic'].read_bytes()==results['selected','generated'].read_bytes()
    bad=[dict(x)for x in rows];bad[0]['expected']=hex(int(bad[0]['expected'],0)^1);stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\n').writerows(bad);path=r.O/'replay-wrong-expected-guards.csv';path.write_bytes(prior+stream.getvalue().encode())
    try:emit(raw,'generated',path)
    except ValueError:pass
    else:raise AssertionError('Wrong expected word did not fail closed')
    q=dict(function=r.FN,raw_and_retail_body_words=105,slot_words=108,alignment_words=3,raw_and_retail_frame=136,current_binding_direct_words=65,direct_words_and_bindings=63,checked_words=42,binding_only_words=2,insertions=0,omissions=0,both_padders_and_all_relocations_exact=True,independent_original_substitution_whole_owner_every_byte_equal=True,single_function_owner_and_literal_pools_qualified=True,prior_guard_prefix_unchanged=True,wrong_expected_word_control_failed_closed=True,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(results['selected','generated']),guard_SHA256=sha(guards),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
