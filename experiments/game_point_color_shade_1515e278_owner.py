from tools.experiments import game_point_color_shade_1515e278_packet as target_packet
"""Private eighteen-word guard proposal; prove both complete owner padders."""
import csv,hashlib,io,json,struct,subprocess,sys
from tools.experiments import game_point_color_shade_1515e278_compile as r
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
OWNER='generated_18A8F0';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
LAYOUT=r.O/'replay-generic-owner-bounded-layout.csv'
def assemble(text,label):
    label='replay-'+label
    src=r.O/(label+'.s');obj=src.with_suffix('.o');src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj
def emit(raw,kind,guards,override=None):
    if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,LAYOUT,OWNER,word_patches_path=guards,function_objects=override),r.O/'original-owner.s')
    return pg.emit_padded_assembly(raw,r.O/'original-owner.s',filename=OWNER,word_patches_path=guards,function_objects=override)
def main():
    target_packet.prepare()
    proof=json.loads((r.O/'replay-block-proof.json').read_bytes());assert proof['checked_words']==18 and len(proof['effective_controls'])==5
    # The historical global layout merges the last slot with the omitted first
    # progress row of the next owner. Bound this private generic-padder fixture
    # to the actual original ASM owner; production uses that ASM extent already.
    begin,end,_,_=pg.parse_retail_slice(r.O/'original-owner.s')
    layout_rows=list(csv.DictReader((r.B/'conker/retail_layout.us.txt').read_text().splitlines()));changed=[]
    for row in layout_rows:
        if row['filename']!=OWNER:continue
        assert begin<=int(row['address'],0)<end
        if int(row['end'],0)>end:
            assert row['function']=='func_1515FC60'and int(row['end'],0)==0x1515FF74 and end==0x1515FDA0
            before=dict(row);row['end']=f'0x{end:X}';changed.append(dict(before=before,after=dict(row)))
    assert len(changed)==1
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=layout_rows[0].keys(),lineterminator='\n');writer.writeheader();writer.writerows(layout_rows);LAYOUT.write_text(stream.getvalue())
    (r.O/'replay-generic-owner-boundary.json').write_text(json.dumps(dict(original_owner_begin=hex(begin),original_owner_end=hex(end),owned_bytes=end-begin,inherited_global_row_excess_bytes=0x1515FF74-end,private_fixture_row_changes=changed,production_registry_unchanged=True,production_generated_padder_already_uses_original_ASM_extent=True),indent=2)+'\n')
    raw=r.O/'selected-owner.o';before=r.O/'baseline-recipe-owner.o';original=r.O/'replay-original-target.o';old=r.B/'conker/retail_word_patches.us.csv';prior=old.read_bytes();assert prior==(r.R/'conker/retail_word_patches.us.csv').read_bytes()
    a,ar=r.payload(raw,r.FN);b,br=r.payload(original,r.FN);assert len(a)==len(b)==452
    fields=next(csv.reader(io.StringIO(prior.decode())));rows=[]
    refs=lambda d,off:'|'.join(k+':'+n for k,n in d.get(off,[]))or'-'
    for off in range(0,452,4):
        av,bv=struct.unpack_from('>I',a,off)[0],struct.unpack_from('>I',b,off)[0];x,y=refs(ar,off),refs(br,off)
        if av==bv and x==y:continue
        group='independent input-load schedule'if off//4 in(6,7,8)else'dead found-path output register'if 16<=off//4<=25 else'independent address-completion schedule'if off//4 in(34,35)else'closed A2/A3 loop-temporary renaming'
        rows.append(dict(filename=OWNER,function=r.FN,offset=hex(off),expected=f'0x{av:08X}',replacement=f'0x{bv:08X}',expected_relocations=x,replacement_relocations=y,note='Normalize proved '+group+'; preserve complete integer logic and private objects',insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==18;out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows);guards=r.O/'replay-proposed-guards.csv';guards.write_bytes(prior+out.getvalue().encode());results={}
    for phase,obj,manifest in(('before',before,old),('selected',raw,guards)):
        for kind in('generic','generated'):
            result=assemble(emit(obj,kind,manifest),phase+'-'+kind+'-owner');results[phase,kind]=result
            if phase=='before':assert result.read_bytes()==(r.O/'before-owner.o').read_bytes(),(phase,kind)
            else:
                assert r.payload(result,r.FN)==(b,br),(phase,kind)
                assert r.same_functions(r.O/'before-owner.o',result,{r.FN})==34
                assert r.normalized_pools(result)==r.normalized_pools(r.O/'before-owner.o')
                independent=assemble(emit(obj,kind,old,{r.FN:original}),'independent-original-'+kind+'-owner');assert independent.read_bytes()==result.read_bytes(),kind
    assert results['selected','generic'].read_bytes()==results['selected','generated'].read_bytes()
    bad=[dict(x)for x in rows];bad[0]['expected']=hex(int(bad[0]['expected'],0)^1);stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\n').writerows(bad);path=r.O/'replay-wrong-expected-guards.csv';path.write_bytes(prior+stream.getvalue().encode())
    for kind in('generic','generated'):
        try:emit(raw,kind,path)
        except ValueError:pass
        else:raise AssertionError(('Wrong expected word did not fail closed',kind))
    q=dict(function=r.FN,raw_and_retail_body_words=113,slot_words=113,alignment_words=0,raw_and_retail_frame=96,direct_words_and_bindings=95,checked_words=18,binding_only_words=0,insertions=0,omissions=0,both_padders_and_all_relocations_exact=True,generic_fixture_bounded_to_verified_original_owner_extent=True,independent_original_substitution_whole_owner_every_byte_equal=True,raw_and_padded_neighbors=34,literal_pools_unchanged=True,prior_guard_prefix_unchanged=True,wrong_expected_word_control_failed_closed_both_padders=True,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(results['selected','generated']),guard_SHA256=sha(guards),proposed_Makefile_SHA256=sha(r.O/'proposed-Makefile'),source_installed=target_packet.installed(),matching_credit=0,phase='private padder qualification; guest/native/image gates remain')
    (r.O/'replay-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
