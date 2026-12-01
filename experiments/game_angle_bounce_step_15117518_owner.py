from tools.experiments import game_angle_bounce_step_15117518_packet as target_packet
"""Both full-owner padders, five traffic insertions and exact original substitution."""
import csv,hashlib,io,json,struct,subprocess,sys
from tools.experiments import game_angle_bounce_step_15117518_compile as r
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
OWNER='generated_142560';LAYOUT=r.O/'replay-generic-owner-bounded-layout.csv';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
    label='replay-'+label
    src=r.O/(label+'.s');obj=src.with_suffix('.o');src.write_text(text)
    p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=r.R,capture_output=True,text=True)
    assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr
    return obj
def emit(raw,kind,guards,override=None):
    if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,LAYOUT,OWNER,word_patches_path=guards,function_objects=override),r.O/'original-owner.s')
    return pg.emit_padded_assembly(raw,r.O/'original-owner.s',filename=OWNER,word_patches_path=guards,function_objects=override)
def write_manifest(rows,path,fields,prior):
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\n').writerows(rows);path.write_bytes(prior+stream.getvalue().encode())
def main():
    target_packet.prepare()
    supplied=r.O/'proposed-guards.csv'
    assert sha(supplied)==target_packet.MANIFEST['proposals']['conker/retail_word_patches.us.csv']['sha256']
    (r.O/'replay-proposed-guards.csv').write_bytes(supplied.read_bytes())
    proof=json.loads((r.O/'replay-symbolic-role-proof.json').read_bytes());alignment=json.loads((r.O/'guard-alignment.json').read_bytes());selection=json.loads((r.O/'selection.json').read_bytes())
    assert proof['overapproximated_return_paths']==545 and len(proof['effective_controls'])==6
    assert selection['source_SHA256']==proof['source_SHA256']and alignment['guard_SHA256']==sha(r.O/'replay-proposed-guards.csv')
    begin,end,_,_=pg.parse_retail_slice(r.O/'original-owner.s');layout=list(csv.DictReader((r.B/'conker/retail_layout.us.txt').read_text().splitlines()));owned=[x for x in layout if x['filename']==OWNER]
    assert owned and min(int(x['address'],0)for x in owned)==begin and max(int(x['end'],0)for x in owned)==end
    LAYOUT.write_bytes((r.B/'conker/retail_layout.us.txt').read_bytes())
    (r.O/'replay-generic-owner-boundary.json').write_text(json.dumps(dict(original_owner_begin=hex(begin),original_owner_end=hex(end),private_fixture_row_changes=[],production_registry_unchanged=True),indent=2)+'\n')
    before=r.O/'baseline-recipe-owner.o';raw=r.O/'selected-owner.o';original=r.O/'replay-original-target.o';old=r.B/'conker/retail_word_patches.us.csv';guards=r.O/'replay-proposed-guards.csv';prior=old.read_bytes();assert guards.read_bytes().startswith(prior)and prior==(r.R/'conker/retail_word_patches.us.csv').read_bytes()
    fields=next(csv.reader(io.StringIO(prior.decode())));rows=list(csv.DictReader(io.StringIO(guards.read_bytes()[len(prior):].decode()),fieldnames=fields))
    assert len(rows)==73 and sum(bool(x['insert_after'])for x in rows)==5 and all(x['omit']=='false'for x in rows)
    expected=r.payload(original,r.FN);assert len(expected[0])==600
    assert r.payload(raw,r.FN)==r.payload(r.O/'error-struct-owner.o',r.FN)
    results={}
    for phase,obj,manifest in(('before',before,old),('selected',raw,guards)):
        for kind in('generic','generated'):
            text=emit(obj,kind,manifest);result=assemble(text,phase+'-'+kind+'-owner');results[phase,kind]=result
            if phase=='before':assert result.read_bytes()==(r.O/'before-owner.o').read_bytes(),(phase,kind)
            else:
                assert r.payload(result,r.FN)==expected,(phase,kind)
                assert r.same_functions(r.O/'before-owner.o',result,{r.FN})==83
                assert r.normalized_pools(result)==r.normalized_pools(r.O/'before-owner.o')
                independent=assemble(emit(obj,kind,old,{r.FN:original}),'independent-original-'+kind+'-owner');assert independent.read_bytes()==result.read_bytes(),kind
    assert results['selected','generic'].read_bytes()==results['selected','generated'].read_bytes()
    words=struct.unpack('>150I',expected[0]);inserted={x['retail_index']for x in alignment['inserted_words']};landings=[]
    for i,w in enumerate(words):
        if w>>26 in(4,5,20,21)or(w>>26==17 and w>>21&31==8):
            target=i+1+((w&65535)^32768)-32768
            if target in inserted:landings.append(dict(branch_index=i,inserted_target_index=target))
    assert {x['inserted_target_index']for x in landings}=={58,111}
    controls=[]
    bad=[dict(x)for x in rows];bad[0]['expected']=hex(int(bad[0]['expected'],0)^1);path=r.O/'replay-wrong-expected-guards.csv';write_manifest(bad,path,fields,prior)
    for kind in('generic','generated'):
        try:emit(raw,kind,path)
        except ValueError:controls.append(kind+'-stale-expected-word')
        else:raise AssertionError(('Wrong expected word accepted',kind))
    bad=[dict(x)for x in rows];target=next(x for x in bad if int(x['offset'],0)==107*4);assert target['insert_after']=='0xC7A00030';target['insert_after']='0x44800000'
    path=r.O/'replay-wrong-branch-landing-word-guards.csv';write_manifest(bad,path,fields,prior)
    for kind in('generic','generated'):
        obj=assemble(emit(raw,kind,path),'wrong-branch-landing-'+kind)
        assert r.payload(obj,r.FN)!=expected;controls.append(kind+'-wrong-inserted-branch-landing-word')
    bad=[dict(x)for x in rows];used={int(x['offset'],0)for x in bad};i=next(i for i in range(145)if i*4 not in used);source,refs=r.payload(raw,r.FN);w=struct.unpack_from('>I',source,i*4)[0];ref='|'.join(k+':'+n for k,n in refs.get(i*4,[]))or'-'
    bad.append(dict(filename=OWNER,function=r.FN,offset=hex(i*4),expected=f'0x{w:08X}',replacement=f'0x{w:08X}',expected_relocations=ref,replacement_relocations=ref,note='Negative oversize control',insert_after='0x00000000',insert_after_relocations='-',omit='false'))
    path=r.O/'replay-oversize-six-insertions-guards.csv';write_manifest(bad,path,fields,prior)
    for kind in('generic','generated'):
        try:emit(raw,kind,path)
        except ValueError:controls.append(kind+'-oversize-six-insertions')
        else:raise AssertionError(('Oversize insertions accepted',kind))
    q=dict(function=r.FN,raw_body_words=145,retail_body_and_slot_words=150,raw_and_retail_frame=64,alignment_words=0,direct_raw_words_after_alignment=75,replaced_raw_words=70,checked_guard_rows=73,insertions=5,omissions=0,all_insertions_register_or_stack_traffic=True,branch_landing_on_inserted_words=landings,both_complete_padders_equal=True,independent_original_substitution_whole_owner_every_byte_equal=True,raw_and_padded_neighbors=83,literal_pools_unchanged=True,old_guard_prefix_unchanged=True,generic_fixture_boundary_changes=0,negative_controls=controls,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(results['selected','generated']),guard_SHA256=sha(guards),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
