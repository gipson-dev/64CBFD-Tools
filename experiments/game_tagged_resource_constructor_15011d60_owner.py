from tools.experiments import game_tagged_resource_constructor_15011d60_packet as target_packet
"""Fourteen checked schedule words, both padders and independent original owner."""
import csv,hashlib,io,json,shutil,struct,subprocess,sys
from tools.experiments import game_tagged_resource_constructor_15011d60_compile as r
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
OWNER='game_3F1F0';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
    label='replay-'+label
    src=r.O/(label+'.s');obj=src.with_suffix('.o');src.write_text(text)
    p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=r.R,capture_output=True,text=True)
    assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr
    return obj
def emit(raw,kind,guards,override=None):
    if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,r.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=override),r.O/'original-owner.s')
    return pg.emit_padded_assembly(raw,r.O/'original-owner.s',filename=OWNER,word_patches_path=guards,function_objects=override)
def main():
    target_packet.prepare()
    assert json.loads((r.O/'replay-schedule-proof.json').read_bytes())['differing_words']==14
    assert json.loads((r.O/'replay-guest-screen.json').read_bytes())['executions']==2788
    assert json.loads((r.O/'replay-native-screen.json').read_bytes())['executions']==1515
    rom=(r.R/'conker/conker.us.bin').read_bytes();target=(r.O/'original-function.s').read_text();prefix='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'
    words=struct.unpack_from('>8I',rom,0x3F1F0)
    body='glabel func_15011D40\n'+''.join('    /* %X %X %08X */ %s\n'%(0x3F1F0+i*4,0x15011D40+i*4,w,'jal func_15103800'if i==2 else'.word 0x%08X'%w)for i,w in enumerate(words))+'endlabel func_15011D40\n\n'
    assert (r.O/'original-owner.s').read_text()==prefix+body+target
    original=assemble((r.O/'original-target.s').read_text(),'original-target')
    before=r.O/'baseline-recipe-owner.o';raw=r.O/'interleaved-owner.o';old=r.B/'conker/retail_word_patches.us.csv';prior=old.read_bytes();assert prior==(r.R/'conker/retail_word_patches.us.csv').read_bytes()
    a,ar=r.payload(raw,r.FN);b,br=r.payload(original,r.FN);assert len(a)==len(b)==436
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};assert struct.pack('>109I',*r.bound_blob(b,br,syms))==(r.O/'original-function.bin').read_bytes()
    fields=next(csv.reader(io.StringIO(prior.decode())));rows=[]
    def refs(values,off):return'|'.join(k+':'+n for k,n in values.get(off,[]))or'-'
    for off in range(0,436,4):
        av,bv=struct.unpack_from('>I',a,off)[0],struct.unpack_from('>I',b,off)[0];x,y=refs(ar,off),refs(br,off)
        if av==bv and x==y:continue
        rows.append(dict(filename=OWNER,function=r.FN,offset=hex(off),expected=f'0x{av:08X}',replacement=f'0x{bv:08X}',expected_relocations=x,replacement_relocations=y,note='Normalize independently proved private stores and query argument scheduling',insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==14,len(rows);out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows)
    guards=r.O/'replay-proposed-guards.csv';guards.write_bytes(prior+out.getvalue().encode());results={}
    for phase,obj,manifest in(('before',before,old),('selected',raw,guards)):
        for kind in('generic','generated'):
            result=assemble(emit(obj,kind,manifest),phase+'-'+kind+'-owner');results[phase,kind]=result
            if phase=='before':assert result.read_bytes()==(r.O/'before-owner.o').read_bytes(),(phase,kind)
            else:
                assert r.payload(result,r.FN)==(b,br),(phase,kind)
                assert r.same_functions(r.O/'before-owner.o',result,{r.FN})==1
                assert r.normalized_pools(result)==r.normalized_pools(r.O/'before-owner.o')
                independent=assemble(emit(obj,kind,old,{r.FN:original}),'independent-original-'+kind+'-owner');assert independent.read_bytes()==result.read_bytes(),kind
    assert results['selected','generic'].read_bytes()==results['selected','generated'].read_bytes()
    bad=[dict(x)for x in rows];bad[0]['expected']=hex(int(bad[0]['expected'],0)^1);stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\n').writerows(bad);path=r.O/'replay-wrong-expected-guards.csv';path.write_bytes(prior+stream.getvalue().encode())
    try:emit(raw,'generic',path)
    except ValueError:pass
    else:raise AssertionError('Wrong expected word did not fail closed')
    q=dict(function=r.FN,raw_and_retail_body_words=109,slot_words=112,alignment_words=3,raw_and_retail_frame=216,direct_body_words=95,checked_schedule_words=14,insertions=0,omissions=0,both_padders_and_all_relocations_exact=True,independent_original_substitution_whole_owner_every_byte_equal=True,one_raw_and_padded_neighbor_and_pools_unchanged=True,prior_guard_prefix_unchanged=True,wrong_expected_word_control_failed_closed=True,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(results['selected','generic']),guard_SHA256=sha(guards),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
