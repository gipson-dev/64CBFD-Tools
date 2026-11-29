"""Both complete-owner padders, all neighbors, and fail-closed guards."""
from pathlib import Path
from tools.experiments import game_ring_parameter_decay_1515c534_packet as target_packet
import csv,hashlib,io,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools import pad_generated_object as generated
sys.modules['pad_generated_object']=generated
from tools import pad_c_object as generic
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_ring_parameter_decay_1515c534_programs import streams, SYMBOLS
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
FN='func_1515C534';OWNER='game_1897A0'
def assemble(text,obj):
    source=obj.with_suffix('.s');source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
def main():
    target_packet.prepare()
    assert json.loads((O/'role-proof.json').read_bytes())['role_bisimulation']['universal_edges']==109
    assert json.loads((O/'guest.json').read_bytes())['reachable_leaf_words']==112
    assert json.loads((O/'native.json').read_bytes())['SDK32']
    assert json.loads((O/'callers.json').read_bytes())['second_table_selector']==8
    streams();layout=generic.load_layout(B/'conker/retail_layout.us.txt',OWNER);rom=(R/'conker/conker.us.bin').read_bytes()
    assert sha(R/'conker/conker.us.bin')==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    lines=[]
    for row in layout:
        lines.append('glabel '+row['name'])
        for at in range(row['address'],row['end'],4):
            off=at-0x14fd2b50;w=struct.unpack_from('>I',rom,off)[0];lines.append('/* %X %08X %08X */ .word 0x%08X'%(off,at,w,w))
    reference=O/'retail-owner-reference.s';reference.write_text('\n'.join(lines)+'\n');assert len(layout)==len(generated.parse_retail_slice(reference)[2])==8
    src=(O/'original-function.s').read_text();a=src.index('glabel '+FN+'\n')+len('glabel '+FN+'\n');z=src.index('endlabel '+FN,a)
    original=O/'independent-original-target.o';assemble('.set noat\n.set noreorder\n.text\n.align 2\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+src[a:z]+'\n.size '+FN+',.-'+FN+'\n',original)
    raw,refs=payload(O/'selected-owner.o',FN);truth,desired=payload(original,FN);assert len(raw)==len(truth)==448
    assert b''.join(struct.pack('>I',w)for w in bound_blob(truth,desired,SYMBOLS))==(O/'original-function.bin').read_bytes()
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();existing=list(csv.DictReader(io.StringIO(old.decode())));assert not any(r['function']==FN for r in existing)
    spec=lambda rs:';'.join(k+':'+n for k,n in rs)or '-';rows=[]
    for i,(w,t)in enumerate(zip(struct.unpack('>112I',raw),struct.unpack('>112I',truth))):
        before=refs.get(i*4,[]);after=desired.get(i*4,[])
        if w==t and before==after:continue
        rows.append(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=f'0x{w:08X}',replacement=f'0x{t:08X}',expected_relocations=spec(before),replacement_relocations=spec(after),note='Normalize proved closed integer roles and optional-callback setup; FP operations and private homes emit directly',insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==13
    def manifest(path,changes):
        s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=list(existing[0]),lineterminator='\r\n'if b'\r\n'in old else'\n');w.writerows(changes);path.write_bytes(old+s.getvalue().encode())
    guards=O/'proposed-guards.csv';manifest(guards,rows);(O/'proposed-guard-rows.json').write_bytes((json.dumps(rows,indent=2)+'\n').encode())
    before=O/'before-make/src/game_1897A0.c.o.compact';selected=O/'selected-owner.o';assert same_functions(before,selected,(FN,))==7 and normalized_pools(before)==normalized_pools(selected)
    work=O/'pad-probe';work.mkdir(exist_ok=True);fingerprints={}
    for phase,obj,mf in(('before',before,B/'conker/retail_word_patches.us.csv'),('proposed',selected,guards)):
        for kind in('generic','generated'):
            text=generic.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=mf)if kind=='generic'else generated.emit_padded_assembly(obj,reference,filename=OWNER,word_patches_path=mf)
            out=work/(phase+'-'+kind+'.o');assemble(text,out);fingerprints[phase+'-'+kind]=sha(out)
            if phase=='before':assert out.read_bytes()==(B/'conker/build/src/game_1897A0.c.o').read_bytes()
            else:
                assert same_functions(work/('before-'+kind+'.o'),out,(FN,))==7
                d,rr=payload(out,FN);assert len(d)==448 and b''.join(struct.pack('>I',w)for w in bound_blob(d,rr,SYMBOLS))==(O/'original-function.bin').read_bytes()
        assert(work/(phase+'-generic.o')).read_bytes()==(work/(phase+'-generated.o')).read_bytes()
    controls=[]
    for label,key,value in(('stale-word','expected','0x8D2B0005'),('stale-binding','expected_relocations','R_MIPS_HI16:D_8008B084')):
        bad=[dict(r)for r in rows];bad[0][key]=value;p=work/(label+'.csv');manifest(p,bad)
        for kind in('generic','generated'):
            try:
                if kind=='generic':generic.emit_padded_assembly(selected,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p)
                else:generated.emit_padded_assembly(selected,reference,filename=OWNER,word_patches_path=p)
            except ValueError as e:assert 'stale'in str(e);controls.append(dict(control=label,padder=kind,rejected=True))
            else:raise AssertionError(('Stale guard accepted',label,kind))
    exports=lambda p:sorted((n,f[1:])for _,n,f,_ in symbol_rows(p.read_bytes())if f[3]>>4 and f[-1]and n)
    old_exports,new_exports=exports(work/'before-generic.o'),exports(work/'proposed-generic.o');assert len(old_exports)==len(new_exports)
    for(n,b),(m,a)in zip(old_exports,new_exports):assert n==m and(a==b or(n==FN and a[0]==b[0]and b[1]==12 and a[1]==448 and a[2:]==b[2:]))
    q=dict(raw_words=112,retail_words=112,raw_frame=32,retail_frame=32,guard_rows=13,relocation_guard_rows=sum(r['expected_relocations']!=r['replacement_relocations']for r in rows),omissions=0,insertions=0,
      all7_raw_and_padded_neighbors_unchanged=True,pools_unchanged=True,both_complete_padders_identical=True,exported_definitions_preserved=len(old_exports),guard_history_bytes_preserved=True,fingerprints=fingerprints,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (O/'pad-probe.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
