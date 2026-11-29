"""Guarded source-derived projection, two padders and all neighbor/pool audits."""
from pathlib import Path
from tools.experiments import game_actor_corner_quad_1506e2cc_packet as target_packet
import csv,hashlib,io,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools import pad_generated_object as generated
sys.modules['pad_generated_object']=generated
from tools import pad_c_object as generic
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_corner_quad_1506e2cc_programs import streams, SYMBOLS
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
FN='func_1506E2CC';OWNER='game_981E0'
def assemble(text,obj):
    source=obj.with_suffix('.s');source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
def metadata():
    layout=generic.load_layout(B/'conker/retail_layout.us.txt',OWNER);rom=(R/'conker/conker.us.bin').read_bytes()
    assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    lines=['/* Hash-qualified original ROM/layout metadata. */']
    for row in layout:
        lines.append('glabel '+row['name'])
        for at in range(row['address'],row['end'],4):
            off=at-0x14fd2b50;w=struct.unpack_from('>I',rom,off)[0];lines.append('/* %X %08X %08X */ .word 0x%08X'%(off,at,w,w))
    p=O/'retail-owner-reference.s';p.write_text('\n'.join(lines)+'\n');first,end,functions,labels=generated.parse_retail_slice(p)
    assert len(layout)==len(functions)==328 and not labels
    return p
def main():
    target_packet.prepare()
    assert json.loads((O/'semantic-proof.json').read_bytes())['all104_original_and105_raw_words_covered']
    assert json.loads((O/'guest.json').read_bytes())['executions']==3840
    assert json.loads((O/'native.json').read_bytes())['executions']==1536
    assert json.loads((O/'callers.json').read_bytes())['executions']==432
    streams();reference=metadata();src=(O/'original-function.s').read_text();a=src.index('glabel '+FN+'\n')+len('glabel '+FN+'\n');z=src.index('endlabel '+FN,a)
    original=O/'independent-original-target.o';assemble('.set noat\n.set noreorder\n.text\n.align 2\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+src[a:z]+'\n.size '+FN+',.-'+FN+'\n',original)
    raw,refs=payload(O/'selected-owner.o',FN);truth,desired=payload(original,FN)
    assert len(raw)==420 and len(truth)==416
    assert b''.join(struct.pack('>I',w)for w in bound_blob(truth,desired,SYMBOLS))==(O/'original-function.bin').read_bytes()
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();existing=list(csv.DictReader(io.StringIO(old.decode())));assert not any(r['function']in(FN,'func_1507B884')for r in existing)
    spec=lambda rs:';'.join(k+':'+n for k,n in rs)or '-';rows=[]
    for i,w in enumerate(struct.unpack('>105I',raw)):
        omit=i==68;j=i if i<68 else i-1;t=0 if omit else struct.unpack_from('>I',truth,j*4)[0]
        before=refs.get(i*4,[]);after=[]if omit else desired.get(j*4,[])
        if not omit and w==t and before==after:continue
        rows.append(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=f'0x{w:08X}',replacement=f'0x{t:08X}',expected_relocations=spec(before),replacement_relocations=spec(after),note='Normalize proved closed pointer roles and independent setup; omit redundant global-address rematerialization',insert_after='',insert_after_relocations='',omit='true'if omit else'false'))
    main_count=len(rows)
    rows.append(dict(filename='game_A28B0',function='func_1507B884',offset='0x8',expected='0xAFA40020',replacement='0x00000000',expected_relocations='-',replacement_relocations='-',note='Omit unread unexposed incoming home for the corrected void(s32) callback bridge',insert_after='',insert_after_relocations='',omit='true'))
    def manifest(path,changes):
        s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=list(existing[0]),lineterminator='\r\n'if b'\r\n'in old else'\n');w.writerows(changes);path.write_bytes(old+s.getvalue().encode())
    guards=O/'proposed-guards.csv';manifest(guards,rows);(O/'proposed-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
    def leaf_manifest(path,changes):
        s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=list(existing[0]),lineterminator='\n');w.writeheader();w.writerows(r for r in changes if r['function']==FN);path.write_text(s.getvalue())
    before=O/'before-make/src/game_981E0.c.o.compact';selected=O/'selected-owner.o'
    assert same_functions(before,selected,(FN,))==327 and normalized_pools(before)==normalized_pools(selected)
    work=O/'pad-probe';work.mkdir(exist_ok=True);fingerprints={}
    for phase,obj,mf in(('before',before,B/'conker/retail_word_patches.us.csv'),('proposed',selected,guards)):
        for kind in('generic',):
            text=generic.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=mf)
            out=work/(phase+'-'+kind+'.o');assemble(text,out);fingerprints[phase+'-'+kind]=sha(out)
            if phase=='before':assert out.read_bytes()==(B/'conker/build/src/game_981E0.c.o').read_bytes()
            else:
                padded_neighbors=same_functions(work/('before-'+kind+'.o'),out,(FN,));assert padded_neighbors>=327
                d,rr=payload(out,FN);assert len(d)==416 and b''.join(struct.pack('>I',w)for w in bound_blob(d,rr,SYMBOLS))==(O/'original-function.bin').read_bytes()
        try:generated.emit_padded_assembly(obj,reference,filename=OWNER,word_patches_path=mf)
        except ValueError as e:assert 'patched func_1506EE60 is 0x50 bytes'in str(e)
        else:raise AssertionError('Pre-existing alternate-padder overflow rejection changed')
    # Alternate padder supports the isolated leaf and must agree on its complete
    # unbound body and relocations. No unsupported whole-owner result is used.
    isolated=work/'isolated-raw.o';assemble(assembly(raw,refs,FN),isolated)
    leaf_ref=work/'isolated-reference.s';leaf_ref.write_text((O/'original-function.s').read_text())
    scoped=work/'isolated-guards.csv';leaf_manifest(scoped,rows)
    alternate=work/'isolated-generated.o';assemble(generated.emit_padded_assembly(isolated,leaf_ref,filename=OWNER,word_patches_path=scoped),alternate)
    assert payload(alternate,FN)==payload(work/'proposed-generic.o',FN)
    # Signature-only bridge has a single unobserved formal home. Its complete
    # padded owner, all 211 definitions and pools must remain identical.
    for phase,obj in(('before',O/'game_A28B0-before-make/src/game_A28B0.c.o.compact'),('after',O/'game_A28B0-after-word-home-make/src/game_A28B0.c.o.compact')):
        dest=work/('game_A28B0-'+phase+'.o');assemble(generic.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt','game_A28B0',rodata_symbol='jtbl_8009A1E8_game',word_patches_path=guards if phase=='after'else B/'conker/retail_word_patches.us.csv'),dest)
        assert dest.read_bytes()==(B/'conker/build/src/game_A28B0.c.o').read_bytes()
    controls=[]
    for label,key,value in(('stale-word','expected','0x27BDFF31'),('stale-binding','expected_relocations','R_MIPS_HI16:D_800D1580')):
        bad=[dict(r)for r in rows];bad[0][key]=value;p=work/(label+'.csv');manifest(p,bad)
        for kind in('generic','generated'):
            try:
                if kind=='generic':generic.emit_padded_assembly(selected,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p)
                else:
                    leaf_bad=work/(label+'-isolated.csv');leaf_manifest(leaf_bad,bad)
                    generated.emit_padded_assembly(isolated,leaf_ref,filename=OWNER,word_patches_path=leaf_bad)
            except ValueError as e:assert 'stale'in str(e);controls.append(dict(control=label,padder=kind,rejected=True))
            else:raise AssertionError(('Stale guard accepted',label,kind))
    exports=lambda p:sorted((n,f[1:])for _,n,f,_ in symbol_rows(p.read_bytes())if f[3]>>4 and f[-1]and n)
    old_exports,new_exports=exports(work/'before-generic.o'),exports(work/'proposed-generic.o');assert len(old_exports)==len(new_exports)
    for(n,b),(m,a)in zip(old_exports,new_exports):assert n==m and(a==b or(n==FN and a[0]==b[0]and b[1]==12 and a[1]==416 and a[2:]==b[2:]))
    q=dict(raw_words=105,retail_words=104,raw_frame=208,retail_frame=208,guard_rows=len(rows),main_guard_rows=main_count,bridge_guard_rows=1,
      relocation_guard_rows=sum(r['expected_relocations']!=r['replacement_relocations']for r in rows),omissions=2,insertions=0,
      all327_raw_neighbors_unchanged=True,all_padded_neighbors_unchanged=padded_neighbors,pools_unchanged=True,
      complete_production_padder_and_isolated_alternate_leaf_identical=True,alternate_complete_owner_preexisting_overflow_rejection_preserved=True,
      exported_definitions_preserved=len(old_exports),both_before_owners_equal_frozen=True,both_after_bound_targets_equal_retail=True,
      bridge_whole_padded_object_identical_to_baseline=True,guard_history_bytes_preserved=True,fingerprints=fingerprints,effective_controls=controls,
      source_installed=target_packet.installed(),matching_credit=0)
    (O/'pad-probe.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
