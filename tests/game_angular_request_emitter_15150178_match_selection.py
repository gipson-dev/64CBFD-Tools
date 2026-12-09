"""Close the eight differences and qualify both complete owner padders."""
from tools.experiments.game_angular_request_emitter_15150178_match import *
import csv,io
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import restore_labels
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import fields,rw
from tools.tests.game_mesh_centroid_rotation_151196d4_match_fp_support import fp_rw

def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def emit(path,kind,guards,overrides=None):
    opts=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides)
    return pg.emit_padded_assembly(path,B/'conker/asm/17CAF0.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/17CAF0.s')
def main():
    path=O/'selection-v8.json';assert not path.exists()
    for n in('baseline-qualified-v2.json','inventory-v5.json','providers-v6.json'):assert json.loads((O/n).read_bytes())['passed']
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v8')
    raw=O/'candidate-v22-owner.o';data,refs=payload(raw,FN);truth,tr=payload(original,FN);a,b=struct.unpack('>162I',data),struct.unpack('>162I',truth);assert refs==tr
    assert tuple(bound_blob(truth,tr,SYMBOLS))==struct.unpack('>162I',(O/'original-target.bin').read_bytes())
    changes={0:(0x27bdff38,0x27bdff48),19:(0xafa700d4,0xafa700c4),32:(0x8fb600d8,0x8fb600c8),34:(0x27b500bc,0x27b500a8),161:(0x27bd00c8,0x27bd00b8)}
    for i in(49,96,105):
        op,rs,ft,fs,fd,fn,imm=fields(a[i]);assert op==17 and rs==16 and fn==2
        swap=(a[i]&~((31<<16)|(31<<11)))|(fs<<16)|(ft<<11);assert swap==b[i];changes[i]=(a[i],swap)
    for i in range(162):assert(a[i],b[i])==changes[i]if i in changes else a[i]==b[i],(i,hex(a[i]),hex(b[i]))
    saved=[]
    for kind,regs,store,load in(('GP',(*range(16,24),30,31),43,35),('FP',(20,22,24,26),61,53)):
        for reg in regs:
            ss=[i for i,w in enumerate(a)if w>>26==store and w>>21&31==29 and w>>16&31==reg and 72<=(w&65535)<144];ll=[i for i,w in enumerate(a)if w>>26==load and w>>21&31==29 and w>>16&31==reg];assert len(ss)==1;off=a[ss[0]]&65535;ll=[i for i in ll if a[i]&65535==off];assert len(ll)==1
            s,l=ss[0],ll[0];off=a[s]&65535;assert off==a[l]&65535 and 72<=off<144
            watched={reg,reg+1}if kind=='FP'else{reg}
            assert not any((fp_rw(w)if kind=='FP'else rw(w))[1]&watched for w in a[:s])
            saved.append(dict(kind=kind,register=reg,save=s,restore=l,all_restore_indices=ll,SP_offset=off))
    classified=[]
    for i,w in enumerate(a):
        op,rs,rt,rd,sa,fn,imm=fields(w)
        if rs!=29:continue
        if op==9:
            assert i in(0,34,161);region='frame'if rt==29 else'vector-object'
        else:
            assert op in(35,36,37,40,41,43,49,53,57,61)
            region='incoming-home'if i in(19,32)else'outgoing-word-protocol'if 0<=imm<64 else'saved-register-block'
            if region=='saved-register-block':assert 72<=imm<144
        classified.append(dict(index=i,region=region,raw_SP_offset=imm))
    proof=dict(passed=True,all162_words_canonical_under_five_closed_stack_changes_and_three_commutative_multiplies=True,raw_frame=200,retail_frame=184,
               same_entry_parameter_homes=True,raw_vector_SP=188,retail_vector_SP=168,raw_vector_entry_relative=-12,retail_vector_entry_relative=-16,
               full12_byte_vector_bijection_qualified_by_actual_providers='providers-v6.json',saved_and_outgoing_blocks_map_by_frame_base=True,
               saved_register_pairs=saved,all_stack_uses=classified,vector_private_storage_disjoint_from_external_records_and_other_private_regions=True,
               branch_CFG_divisor_checks_access_order_and_all_named_relocations_unchanged=True,FP_operand_swaps_only=[49,96,105],finite_IEEE_multiply_value_semantics_preserved=True,
               NaN_payload_hardware_FCSR_and_physical_raw_fault_identity_not_claimed=True,source_installed=False,matching_credit=0)
    (O/'closed-proof-v8.json').write_text(json.dumps(proof,indent=2)+'\n')
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fieldnames=next(csv.reader(io.StringIO(head.decode())));s=io.StringIO(newline='');writer=csv.DictWriter(s,fieldnames=fieldnames,lineterminator='\n')
    for i,(before,after)in sorted(changes.items()):
        assert not refs.get(i*4)
        writer.writerow(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(before),replacement=hex(after),expected_relocations='-',replacement_relocations='-',note='Normalize proved private frame/vector value-object layout and commutative floating multiply operand order',insert_after='',insert_after_relocations='',omit='false'))
    guards=O/'selected-guards-v8.csv';assert not guards.exists();guards.write_bytes(head+s.getvalue().encode());(O/'guard-suffix-v8.csv').write_bytes(s.getvalue().encode());routes={}
    for kind in('generated','generic'):
        before=assemble(emit(O/'baseline-v2-owner.o',kind,B/'conker/retail_word_patches.us.csv'),'baseline-v8-'+kind);assert before.read_bytes()==(B/'conker/build/src/game/generated_17CAF0.c.o').read_bytes()
        reference=assemble(emit(O/'baseline-v2-owner.o',kind,B/'conker/retail_word_patches.us.csv',{FN:original}),'original-substitution-v8-'+kind)
        after=assemble(emit(raw,kind,guards),'selected-v8-'+kind);assert after.read_bytes()==reference.read_bytes()and payload(after,FN)==(truth,tr)
        assert same_functions(before,after,(FN,))==40 and normalized_pools(before)==normalized_pools(after);routes[kind]=dict(object=after.name,SHA256=sha(after))
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    q=dict(passed=True,raw_words=162,retail_words=162,raw_frame=200,retail_frame=184,direct_words=sum(x==y for x,y in zip(a,b)),guard_rows=8,insertions=0,omissions=0,source_SHA256=sha(O/'candidate-v22.c'),raw_SHA256=sha(raw),routes=routes,
           all40_other_raw_and_padded_functions_and_pools_fixed=True,all7_external_caller_bodies_and_bindings_unchanged_at_install_still_to_be_proved=True,independent_original_substitution_full_objects_equal=True,existing_guard_ledger_is_identical_prefix=True,
           whole_image_guest_native_caller_guard_rebase_fault_and_production_pending=True,source_installed=False,matching_credit=0)
    path.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
