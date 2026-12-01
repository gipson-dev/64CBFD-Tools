from tools.experiments import game_angle_spring_step_151172d8_packet as target_packet
"""Thirty-six guarded temporary/private-float-cell words, both complete owners."""
import csv,hashlib,io,json,struct,subprocess,sys
from tools.experiments import game_angle_spring_step_151172d8_compile as r
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
OWNER='generated_142560';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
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
    proof=json.loads((r.O/'replay-block-proof.json').read_bytes());assert proof['checked_words']==36 and len(proof['effective_controls'])==5
    begin,end,_,_=pg.parse_retail_slice(r.O/'original-owner.s')
    layout=list(csv.DictReader((r.B/'conker/retail_layout.us.txt').read_text().splitlines()));changes=[]
    owned=[row for row in layout if row['filename']==OWNER];assert owned and all(begin<=int(row['address'],0)<end for row in owned)
    terminal=max(owned,key=lambda x:int(x['address'],0))
    for row in owned:
        if int(row['end'],0)>end:
            assert row is terminal;before=dict(row);row['end']=f'0x{end:X}';changes.append(dict(before=before,after=dict(row)))
    s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=layout[0].keys(),lineterminator='\n');w.writeheader();w.writerows(layout);LAYOUT.write_text(s.getvalue())
    (r.O/'replay-generic-owner-boundary.json').write_text(json.dumps(dict(original_owner_begin=hex(begin),original_owner_end=hex(end),private_fixture_row_changes=changes,production_registry_unchanged=True),indent=2)+'\n')
    raw=r.O/'selected-owner.o';before=r.O/'baseline-recipe-owner.o';original=r.O/'replay-original-target.o';old=r.B/'conker/retail_word_patches.us.csv';prior=old.read_bytes();assert prior==(r.R/'conker/retail_word_patches.us.csv').read_bytes()
    a,ar=r.payload(raw,r.FN);b,br=r.payload(original,r.FN);assert len(a)==len(b)==456
    fields=next(csv.reader(io.StringIO(prior.decode())));rows=[]
    refs=lambda d,off:'|'.join(k+':'+n for k,n in d.get(off,[]))or'-'
    for off in range(0,456,4):
        av,bv=struct.unpack_from('>I',a,off)[0],struct.unpack_from('>I',b,off)[0];x,y=refs(ar,off),refs(br,off)
        if av==bv and x==y:continue
        rows.append(dict(filename=OWNER,function=r.FN,offset=hex(off),expected=f'0x{av:08X}',replacement=f'0x{bv:08X}',expected_relocations=x,replacement_relocations=y,note='Normalize proved closed temporary-register roles and unescaped private float-cell permutation; preserve complete spring logic and o32 interfaces',insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==36;out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows);guards=r.O/'replay-proposed-guards.csv';guards.write_bytes(prior+out.getvalue().encode());results={}
    for phase,obj,manifest in(('before',before,old),('selected',raw,guards)):
        for kind in('generic','generated'):
            result=assemble(emit(obj,kind,manifest),phase+'-'+kind+'-owner');results[phase,kind]=result
            if phase=='before':assert result.read_bytes()==(r.O/'before-owner.o').read_bytes(),(phase,kind)
            else:
                assert r.payload(result,r.FN)==(b,br),(phase,kind)
                assert r.same_functions(r.O/'before-owner.o',result,{r.FN})==83
                assert r.normalized_pools(result)==r.normalized_pools(r.O/'before-owner.o')
                independent=assemble(emit(obj,kind,old,{r.FN:original}),'independent-original-'+kind+'-owner');assert independent.read_bytes()==result.read_bytes(),kind
    assert results['selected','generic'].read_bytes()==results['selected','generated'].read_bytes()
    bad=[dict(x)for x in rows];bad[0]['expected']=hex(int(bad[0]['expected'],0)^1);s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(bad);path=r.O/'replay-wrong-expected-guards.csv';path.write_bytes(prior+s.getvalue().encode())
    for kind in('generic','generated'):
        try:emit(raw,kind,path)
        except ValueError:pass
        else:raise AssertionError(('Wrong expected word did not fail closed',kind))
    q=dict(function=r.FN,raw_and_retail_body_words=114,slot_words=114,alignment_words=0,raw_and_retail_frame=56,direct_words_and_bindings=78,checked_words=36,binding_only_words=0,insertions=0,omissions=0,both_padders_and_all_relocations_exact=True,generic_fixture_private_terminal_row_changes=len(changes),independent_original_substitution_whole_owner_every_byte_equal=True,raw_and_padded_neighbors=83,literal_pools_unchanged=True,prior_guard_prefix_unchanged=True,wrong_expected_word_control_failed_closed_both_padders=True,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(results['selected','generated']),guard_SHA256=sha(guards),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
