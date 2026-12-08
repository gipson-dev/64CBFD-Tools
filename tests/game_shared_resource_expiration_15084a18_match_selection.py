"""Stage a fail-closed private layout normalization, pending semantic proof."""
from tools.experiments.game_shared_resource_expiration_15084a18_match import *
from tools import pad_generated_object as pg
import io
def assemble(text,label):
    source=O/(label+'.s');obj=O/(label+'.o');assert not source.exists() and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(source)],cwd=C,capture_output=True,text=True)
    (O/(label+'-assembly.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr;return obj
def emit(raw,guards,overrides=None):return pg.emit_padded_assembly(raw,B/'conker/asm/AEB40.s',function_objects=overrides,word_patches_path=guards,filename=OWNER,rodata_symbol='jtbl_8009CC40_game')
def spec(rows):return ';'.join(kind+':'+name for kind,name in rows) if rows else '-'
def main():
    dest=O/'normalization-v54.json';assert not dest.exists();raw=O/'candidate-v49-owner.o';original=O/'original-v38.o';data,ar=payload(raw,FN);truth,br=payload(original,FN)
    a=struct.unpack('>135I',data);b=struct.unpack('>134I',truth);assert tuple(bound_blob(truth,br,SYMBOLS))==struct.unpack('>134I',(O/'original-target.bin').read_bytes())
    assert a[49]==0xAFA9004C and a[84]==0x8FAE004C and b[92]==0x00608025
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\r\n' if head.endswith(b'\r\n') else '\n')
    target=0;rows=[];direct=0;inserted=0
    for i,value in enumerate(a):
        if i in(49,84):
            row=dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(value),replacement='0x0',expected_relocations=spec(ar.get(i*4,[])),replacement_relocations='-',
                note='Omit the compiler-private end-address spill; normalize its rematerialization at the original loop test',insert_after='',insert_after_relocations='',omit='true')
        else:
            wanted=b[target];oldrefs=ar.get(i*4,[]);newrefs=br.get(target*4,[]);insert=target==91
            changed=value!=wanted or oldrefs!=newrefs
            direct+=not changed
            if changed or insert:
                row=dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(value),replacement=hex(wanted),expected_relocations=spec(oldrefs),replacement_relocations=spec(newrefs),
                    note='Normalize resource-expiration register lifetimes, private slots and equivalent loop scheduling',insert_after=hex(b[92]) if insert else '',insert_after_relocations=spec(br.get(92*4,[])) if insert else '',omit='false')
            else:row=None
            target+=1
            if insert:target+=1;inserted+=1
        if row is not None:writer.writerow(row);rows.append(row)
    assert target==134 and inserted==1 and sum(r['omit']=='true' for r in rows)==2
    suffix=O/'guard-suffix-v54.csv';guards=O/'guards-v54.csv';assert not suffix.exists() and not guards.exists();suffix.write_bytes(out.getvalue().encode());guards.write_bytes(head+suffix.read_bytes())
    normalized=assemble(emit(raw,guards),'normalized-v54');sub=assemble(emit(O/'baseline-v3-owner.o',B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v54')
    assert normalized.read_bytes()==sub.read_bytes() and payload(normalized,FN)==payload(original,FN)
    before=B/('conker/build/'+SOURCE+'.o');assert same_functions(before,normalized,(FN,))==30 and normalized_pools(before)==normalized_pools(normalized)
    result=dict(passed=True,private_only=True,raw_words=135,normalized_words=134,raw_frame=120,retail_frame=120,direct_aligned_words=direct,guard_rows=len(rows),
        omitted_private_spill_words=[49,84],inserted_saved_register_copy_original_word=92,insertions=1,omissions=2,full_padded_owner_equals_independent_original_substitution=True,
        other_padded_functions_fixed=30,pools_fixed=True,all_295_prior_owner_guards_fixed=True,complete_prior_guard_prefix_unchanged=guards.read_bytes().startswith(head),
        guest_native_universal_transfer_complete_parent_guard_controls_and_image_gates_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
