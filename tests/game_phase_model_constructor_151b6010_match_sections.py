"""Complete raw text/relocation/symbol/string and register-mask accounting."""
from tools.experiments.game_phase_model_constructor_151b6010_match import *
import ast
from collections import Counter
from tools.experiments.game_actor_classifier_candidates import sections

def main():
    dest=O/'sections-v14.json';assert not dest.exists()
    old,new=O/'baseline-v2-owner.o',O/'candidate-v5-owner.o';left,right=sections(old),sections(new);assert set(left)==set(right)
    prior,fs,pr=parse_object(old);current,gs,gr=parse_object(new);assert set(fs)==set(gs)and len(fs)==2
    assert same_functions(old,new,(FN,))==1 and normalized_pools(old)==normalized_pools(new)
    def ownership(blob,functions,refs):
        end=0;gaps=0
        for name,f in sorted(functions.items(),key=lambda p:p[1]['value']):
            start,stop=f['value'],f['value']+f['size'];assert end<=start<stop<=len(blob)
            assert not any(blob[end:start]);gaps+=start-end;end=stop
        assert not any(blob[end:]);gaps+=len(blob)-end
        for at in refs:assert sum(f['value']<=at<f['value']+f['size']for f in functions.values())==1
        return gaps
    gaps=[ownership(prior,fs,pr),ownership(current,gs,gr)]
    changed={n for n in left if left[n]!=right[n]};assert changed=={'.text','.symtab','.strtab','.rel.text','.options','.reginfo','.mdebug'},changed
    decoder=(B/'tools/tests/game_actor_effect_dispatch_151c9ba0_match_interfaces.py').read_text()
    node=next(n for n in ast.parse(decoder).body if isinstance(n,ast.FunctionDef)and n.name=='gpr_effects');scope={}
    exec(compile(ast.get_source_segment(decoder,node),'<frozen-GPR-operands>','exec'),scope)
    def masks(blob):
        gp=set();fp=set();companions=set()
        for w in struct.unpack('>'+str(len(blob)//4)+'I',blob):
            op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
            if op==0 and fn==13:
                assert w in(0x0007000d,0x0006000d)  # BREAK's code is not a GPR operand.
            else:
                reads,writes=scope['gpr_effects'](w);gp|=reads|writes
            if op in(49,57):fp.add(rt)
            elif op in(53,61):fp|={rt,rt+1}
            elif op==17:
                if rs in(0,4):fp.add(rd)
                elif rs==8:pass
                else:
                    assert rs==16,('Unqualified FP format',hex(w));fp.add(rd)
                    if fn in(0,1,2,3,50,60,62):fp.add(rt)
                    if fn<48:
                        fp.add(fd);assert fd%2==0;companions.add(fd+1)
        mask=lambda values:sum(1<<r for r in values)
        return dict(GPR=mask(gp),actual_FPR=mask(fp),measured_IDO_scalar_ALU_destination_companions=mask(companions-fp),
            compiler_FPR=mask(fp|companions))
    masks_before,masks_after=masks(prior),masks(current)
    regs=[]
    for section,m in((left,masks_before),(right,masks_after)):
        words=struct.unpack('>6I',section['.reginfo'][1]);assert words[0]==m['GPR']and words[2]==m['compiler_FPR'],(words,m)
        assert section['.options'][1][:8]==b'\x01\x20\x00\x00\x00\x00\x00\x00'and section['.options'][1][8:]==section['.reginfo'][1]
        regs.append(words)
    assert regs[0][1]==regs[1][1]==0 and regs[0][3:]==regs[1][3:]
    assert regs[0][2]^regs[1][2]==128 and not(masks_after['actual_FPR']&128)
    # F7 is conservative compiler allocation metadata accompanying the new F6
    # scalar ALU destination. It is not claimed to be an executed F7 operand.
    additions={n for rr in gr.values()for k,n in rr}-{n for rr in pr.values()for k,n in rr}
    assert additions=={'D_800AA450','func_15132A4C','memcpy'},additions
    def symbols(path,functions,filename,extra=False):
        ss=sections(path);pool=ss['.strtab'][1];covered=bytearray(len(pool));covered[0]=1;result=[]
        for pos,name,row,index in symbol_rows(path.read_bytes()):
            encoded=name.encode()+b'\0';start=row[0];assert pool[start:start+len(encoded)]==encoded
            covered[start:start+len(encoded)]=b'\x01'*len(encoded);fields=list(row[1:])
            if extra and name in additions:
                assert fields==([0,4,17,0,0]if name.startswith('D_')else[0,0,18,0,0]),(name,fields)
                continue
            if row[3]&15==4:
                assert Path(name).name==filename;name='<measured-C-source>'
            if name in functions:
                assert fields[:2]==[functions[name]['value'],functions[name]['size']];fields[0]=0
                if name==FN:fields[1]=0
            elif row[3]&15==3 and name=='.text':
                assert fields[:2]==[0,len(ss['.text'][1])];fields[1]=0
            result.append((name,tuple(fields)))
        assert all(flag or pool[i]==0 for i,flag in enumerate(covered))
        return Counter(result)
    a,b=symbols(old,fs,'generated_1E34C0.c'),symbols(new,gs,'candidate-v5.c',True)
    assert a==b,dict(before_only=list((a-b).items()),after_only=list((b-a).items()))
    result=dict(passed=True,functions=2,complete_neighbor_unchanged=True,pools_unchanged=True,
        complete_text_function_and_zero_gap_accounting=True,zero_gap_bytes=gaps,every_relocation_owned_by_one_function=True,
        complete_symbol_records_and_string_bytes_accounted=True,new_target_externals=sorted(additions),
        register_masks_before=masks_before,register_masks_after=masks_after,
        complete_GPR_mask_matches_actual_operands=True,FPR_masks_match_measured_IDO_destination_pair_bookkeeping_in_both_objects=True,
        extra_F7_is_allocation_metadata_not_executed_operand=True,all_other_register_and_GP_metadata_fixed=True,
        options_exactly_repeat_reginfo_with_unchanged_header=True,changed_sections=sorted(changed),debug_mdebug_changes_explicit=True,
        non_debug_section_identities={n:dict(before_SHA256=hashlib.sha256(left[n][1]).hexdigest(),after_SHA256=hashlib.sha256(right[n][1]).hexdigest())for n in left if n!='.mdebug'},
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='non_debug_section_identities'}),flush=True)

if __name__=='__main__':main()
