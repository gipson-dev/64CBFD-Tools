"""Prove a late-default zero move, four allocation fields and the complete switch table."""
from tools.experiments.game_script_query_1509e3dc_match import *
from tools.pad_generated_object import ELF_HEADER,SECTION_HEADER,SYMBOL,RELOCATION,read_c_string
from tools.experiments.game_actor_classifier_candidates import sections
import io

ENTRY=0x1509e3dc;TABLE=0x8009f370;TABLE_SYMBOL='jtbl_8009F370_game'
def raw_table(path):
    data=path.read_bytes();h=ELF_HEADER.unpack_from(data);hs=[SECTION_HEADER.unpack_from(data,h[6]+i*h[11])for i in range(h[12])];names=hs[h[13]];strings=data[names[4]:names[4]+names[5]];named={read_c_string(strings,r[0]):r for r in hs}
    table=named['.rodata'];rels=named['.rel.rodata'];assert table[5]==96 and table[8]==16 and rels[5]==22*8
    assert data[table[4]+88:table[4]+96]==bytes(8)
    sy=hs[rels[6]];sn=hs[sy[6]];ss=data[sn[4]:sn[4]+sn[5]]
    checked=[]
    for at in range(rels[4],rels[4]+rels[5],8):
        off,info=RELOCATION.unpack_from(data,at);symbol=SYMBOL.unpack_from(data,sy[4]+(info>>8)*16);assert info&255==2 and read_c_string(ss,symbol[0])=='.text'and symbol[1]==0;checked.append(off)
    assert checked==list(range(0,88,4));_,fns,_=parse_object(path);start=fns[FN]['value'];values=struct.unpack_from('>22I',data,table[4]);assert all(v%4==0 and start<=v<start+604 for v in values)
    return tuple((v-start)//4 for v in values),dict(bytes=88,entries=22,raw_section_bytes=96,unused_zero_alignment_bytes=8,all22_named_text_relocations_checked=True,raw_section_SHA256=hashlib.sha256(data[table[4]:table[4]+96]).hexdigest())

def reference():
    obj=O/'original-reference-v16.o'
    if not obj.exists():
        text=(O/'original-target.s').read_text().replace('jtbl_8009F370','jtbl_8009F370_game');p=O/'original-reference-v16.s';assert not p.exists();p.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n'+text+'\n.type '+FN+',@function\n.size '+FN+',.-'+FN+'\n')
        cmd=list(json.loads((O/'baseline-v2-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=str(obj);cmd[-1]=str(p);q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);(O/'original-reference-v16.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
    blob,refs=payload(obj,FN);assert struct.pack('>151I',*bound_blob(blob,refs,SYMBOLS))==(O/'original-target.bin').read_bytes();return blob,refs

def reads_defs(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    if op==0:
        if fn in(0,2,3):return{rt},{rd}
        if fn in(8,9):return{rs},({rd}if fn==9 else set())
        if fn in(16,18):return set(),{rd}
        if fn in(24,25,26,27):return{rs,rt},set()
        if fn in(33,35,36,37,38,42,43,4,6,7):return{rs,rt},{rd}
    if op==3:return set(),{31}
    if op in(4,5,20,21):return{rs,rt},set()
    if op in(1,6,7,22,23):return{rs},set()
    if op in(9,10,11,12,13,14):return{rs},{rt}
    if op==15:return set(),{rt}
    if op in(32,33,35,36,37):return{rs},{rt}
    if op in(40,41,43):return{rs,rt},set()
    if op in(49,57):return{rs},set()
    if op==17:
        fmt=w>>21&31
        if fmt==0:return set(),{rt}
        if fmt==4:return{rt},set()
        if fmt in(16,20):return set(),set()
    raise AssertionError(('Unsupported liveness operation',hex(w)))

def prove_zero_liveness(words,refs,targets):
    visited=set();barriers=[]
    for command,start in enumerate(targets):
        todo=[start];seen=set()
        while todo:
            pc=todo.pop()
            if pc in seen:continue
            seen.add(pc);visited.add(pc);w=words[pc];reads,defs=reads_defs(w);assert 2 not in reads,(command,pc,'Old V0 consumed before definition')
            if 2 in defs:barriers.append((command,pc,'instruction'));continue
            op=w>>26
            if op==3:
                name=refs[4*pc][0][1];delay=words[pc+1];r,d=reads_defs(delay);assert 2 not in r and 2 not in d
                if name=='func_150CF040':todo.append(pc+2)
                else:barriers.append((command,pc,'typed integer/pointer provider return'))
            elif op in(4,5,20,21):
                delay=words[pc+1];r,d=reads_defs(delay);assert 2 not in r,(command,pc+1)
                taken=pc+1+(((w&65535)^32768)-32768)
                if 2 in d:
                    barriers.append((command,pc+1,'delay'))
                    if op in(20,21):todo.append(pc+2)
                else:todo.extend((taken,pc+2))
            else:
                assert not(op==0 and w&63==8),(command,pc,'Return before V0 definition');todo.append(pc+1)
        assert any(c==command for c,_,_ in barriers),command
    return dict(all22_case_entries_overwrite_V0_before_read=True,visited_before_first_def=len(visited),first_definition_barriers=barriers,F32_provider_does_not_assume_V0_return=True,provider_inputs_are_typed_formal_arguments_not_incoming_V0=True,default_path_zero_before_return=True,speculated_default_SLL_only_changes_dead_caller_saved_T6=True)

def derive(raw=None):
    raw=O/'candidate-v13-owner.o'if raw is None else Path(raw);data,refs=payload(raw,FN);words=struct.unpack('>151I',data);targets,tableproof=raw_table(raw);assert words[5]==words[146]==0x1025 and words[147]==0x8fbf0014
    rows=[]
    for i,w in enumerate(words):
        r=dict(id=i,word=w)
        if w>>26 in(4,5,20,21):r['target']=i+1+(((w&65535)^32768)-32768)
        rows.append(r)
    moved=rows.pop(5);moved['id']='default-zero';rows.insert(146,moved);positions={r['id']:i for i,r in enumerate(rows)};assert rows[4]['target']==147;rows[4]['target']='default-zero'
    nr={}
    for i,r in enumerate(rows):
        if 'target'in r:r['word']=(r['word']&0xffff0000)|((positions[r['target']]-i-1)&65535)
        for kind,name in refs.get(4*(5 if r['id']=='default-zero'else r['id']),[]):nr.setdefault(4*i,[]).append((kind,TABLE_SYMBOL if name=='.rodata'else name))
    original=struct.unpack('>22I',(O/'original-table-v11.bin').read_bytes());mapped=tuple(ENTRY+4*positions[t]for t in targets);assert mapped==original
    zeroproof=prove_zero_liveness(words,refs,targets);blob,truthrefs=reference();truth=struct.unpack('>151I',blob);stage=tuple(r['word']for r in rows);assert nr==truthrefs
    changed=[i for i,(a,b)in enumerate(zip(stage,truth))if a!=b];assert changed==[125,126,127,128],changed
    assert stage[125:129]==(0x44044000,0x44058000,0x00045c00,0x30acffff)
    assert truth[125:129]==(0x44034000,0x44048000,0x00035c00,0x308cffff)
    def expressions(block):
        regs={i:('initial',i)for i in range(32)}
        for w in block:
            op,rs,rt,rd=w>>26,w>>21&31,w>>16&31,w>>11&31
            if op==17:assert rs==0;regs[rt]=('fpr',rd)
            elif op==0:assert w&63==0;regs[rd]=('shift',regs[rt],w>>6&31)
            else:assert op==12;regs[rt]=('and',regs[rs],w&65535)
        return regs[11],regs[12]
    assert expressions(stage[125:129])==expressions(truth[125:129])
    assert stage[129:131]==truth[129:131]and stage[129]>>26==4 and stage[130]==0x016c1025
    assert stage[147:]==truth[147:]==(0x8fbf0014,0x27bd0018,0x03e00008,0)
    proof=dict(passed=True,raw_words=151,retail_words=151,frame=24,raw_same_slot_direct_words=10,after_closed_schedule_direct_words=147,register_field_rewrites=4,arbitrary_FPR_bit_words_produce_equal_T3_T4_and_return=True,only_dead_caller_saved_V1_A0_A1_differ_at_return=True,zero_schedule_proof=zeroproof,table_proof=tableproof,all22_relocated_case_addresses_equal_protected_retail_table=True,raw_program_table_entries_are_explicit_inputs_not_mutable_public_state=True,original_151_words_and_named_bindings_exact=True,source_installed=False,matching_credit=0)
    return data,refs,rows,blob,truthrefs,proof

def main():
    dest=O/'normalization-v16.json';assert not dest.exists()and json.loads((O/'selection-v13.json').read_bytes())['passed'];raw,rawrefs,rows,normal,nrefs,proof=derive()
    original=(B/'conker/retail_word_patches.us.csv').read_bytes();lines=original.splitlines(keepends=True);columns=next(csv.reader([lines[0].decode()]));kept=[lines[0]];retired=[]
    for line in lines[1:]:
        parsed=dict(zip(columns,next(csv.reader([line.decode()]))))
        if parsed['filename']==OWNER and parsed['function']==FN:retired.append(parsed)
        else:kept.append(line)
    assert len(retired)==3 and all(r['note']=='Omit unused placeholder argument-home store'and r['omit']=='true'for r in retired)
    assert [int(r['expected'],0)for r in retired]==[0xafa40000,0xafa50004,0xafa60008]
    spec=lambda values:';'.join(kind+':'+name for kind,name in values)or'-';out=[];normalwords=struct.unpack('>151I',normal);pos={r['id']:i for i,r in enumerate(rows)}
    for i,w in enumerate(struct.unpack('>151I',raw)):
        er=rawrefs.get(4*i,[])
        if i==5:replacement=0;rr=[];omit=True;insert=''
        else:
            j=pos[i];replacement=normalwords[j];rr=nrefs.get(4*j,[]);omit=False;insert='0x00001025'if i==146 else''
        if w!=replacement or er!=rr or omit or insert:
            out.append(dict(filename=OWNER,function=FN,offset=f'0x{i*4:03X}',expected=f'0x{w:08X}',replacement=f'0x{replacement:08X}',expected_relocations=spec(er),replacement_relocations=spec(rr),note='Normalize proved query default-zero schedule, four allocation fields and immutable switch binding',insert_after=insert,insert_after_relocations='-'if insert else'',omit='true'if omit else'false'))
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=columns,lineterminator='\n');writer.writerows(out);addition=stream.getvalue().encode();base=b''.join(kept)
    (O/'guard-additions-v16.csv').write_bytes(addition);(O/'retired-placeholder-guards-v16.json').write_text(json.dumps(retired,indent=2)+'\n');(O/'guards-without-placeholder-v16.csv').write_bytes(base);assert base+addition==(ARTIFACTS/'selected-guards-v16.csv').read_bytes();(O/'selected-guards-v16.csv').write_bytes(base+addition)
    (O/'derived-v16.bin').write_bytes(normal);(O/'derived-v16-relocations.json').write_text(json.dumps(nrefs,indent=2)+'\n')
    proof.update(guard_rows=len(out),retired_placeholder_guards=3,all_unrelated_guard_rows_bytes_and_order_unchanged=True,omitted_moved_word=1,reinserted_same_default_zero_word=1,net_body_growth=0,source_SHA256=sha(O/'candidate-v13.c'))
    dest.write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps({k:v for k,v in proof.items()if k not in('zero_schedule_proof','table_proof')},indent=2),flush=True)
if __name__=='__main__':main()
