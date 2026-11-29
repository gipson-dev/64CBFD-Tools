"""Actual GNU entry/data-seam links and unexpected-relocation controls."""
from pathlib import Path
from tools.experiments import game_actor_corner_quad_1506e2cc_packet as target_packet
import json,struct,subprocess,sys
root=target_packet.ROOT;out=target_packet.OUT;baseline=out/'baseline'
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools import pad_c_object as generic,pad_generated_object as generated
from tools.experiments.game_actor_corner_quad_1506e2cc_match import assemble
SPECS={'func_1506E2CC':(0x1506e2cc,104)}

def headers(data):
    h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);hs=[struct.unpack_from('>10I',data,h[6]+i*h[11])for i in range(h[12])];s=hs[h[13]];names=data[s[4]:s[4]+s[5]]
    return h,hs,names

def main():
    target_packet.prepare()
    work=out/'rebases';work.mkdir(exist_ok=True);routes={};links=0
    raw_owner=out/'selected-owner.o'
    for fn in SPECS:
        entries=[]
        for label,path in[('original',out/'independent-original-target.o'),('raw',raw_owner),
                           ('generic',out/'pad-probe/proposed-generic.o'),('generated',out/'pad-probe/isolated-generated.o')]:
            blob,refs=payload(path,fn);obj=work/(fn+'-'+label+'.o');assemble(assembly(blob,refs,fn),obj);entries.append((label,obj,blob,refs))
        routes[fn]=entries
    data_bases=[0x80007ffc,0x80008000,0x8000fffc,0x80010000]
    for group,base in enumerate(data_bases):
        symbols={n:base+4*i for i,n in enumerate(('D_800D154C',))}
        symbols.update({n:int(n.rsplit('_',1)[1],16)+group*0x1000000 for n in ('func_150A7960','func_151700D8')})
        for fn,(original_entry,count)in SPECS.items():
            entry=original_entry+group*0x1000000;truth=None
            for label,obj,blob,refs in routes[fn]:
                ld=work/(fn+'-'+str(group)+'-'+label+'.ld');elf=ld.with_suffix('.elf')
                assignments='\n'.join(name+' = '+hex(value)+';'for name,value in symbols.items()if name!=fn)
                ld.write_text(assignments+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
                q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e',fn,str(obj),'-o',str(elf)],cwd=root,capture_output=True,text=True)
                assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
                address,text=sections(elf)['.text'];expected=b''.join(struct.pack('>I',w)for w in bound_blob(blob,refs,symbols))
                assert address==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob))
                if label=='original':truth=text[:count*4]
                elif label!='raw':assert text[:count*4]==truth
                links+=1
    source=raw_owner.read_bytes();h,hs,names=headers(source)
    rel_index=next(i for i,s in enumerate(hs)if names[s[0]:].split(b'\0',1)[0]==b'.rel.text');rel=hs[rel_index]
    symtab=next(s for s in hs if s[1]==2)
    at,name,fields,_=next(row for row in symbol_rows(source)if row[1]=='D_800D154C')
    symbol_index=(at-symtab[4])//16;info=(symbol_index<<8)|5
    text,functions,rels=generated.parse_object(raw_owner);existing=source[rel[4]:rel[4]+rel[5]];rows=json.loads((out/'proposed-guard-rows.json').read_bytes());controls=[]
    for fn in SPECS:
        row=next(r for r in rows if r['function']==fn and r['omit']=='false'and r['expected_relocations']=='-');offset=functions[fn]['value']+int(row['offset'],16)
        assert offset not in rels
        changed=bytearray(source);changed.extend(bytes((-len(changed))%4));position=len(changed)
        changed.extend(existing+struct.pack('>II',offset,info));header=list(rel);header[4]=position;header[5]=len(existing)+8
        struct.pack_into('>10I',changed,h[6]+rel_index*h[11],*header)
        bad=work/(fn+'-unexpected-relocation.o');bad.write_bytes(changed)
        assert bad.read_bytes()[position:position+len(existing)]==existing
        for kind in('generic','generated'):
            try:
                if kind=='generic':generic.emit_padded_assembly(bad,baseline/'conker/retail_layout.us.txt','game_981E0',word_patches_path=out/'proposed-guards.csv')
                else:
                    blob,bindings=payload(bad,fn);isolated_bad=work/'unexpected-isolated.o';assemble(assembly(blob,bindings,fn),isolated_bad)
                    generated.emit_padded_assembly(isolated_bad,out/'pad-probe/isolated-reference.s',filename='game_981E0',word_patches_path=out/'pad-probe/isolated-guards.csv')
            except ValueError as error:assert 'stale relocations'in str(error)and fn in str(error);controls.append(dict(function=fn,padder=kind,rejected=True))
            else:raise AssertionError('Unexpected guarded relocation accepted')
    q=dict(actual_GNU_links=links,entry_delta_groups=[hex(i*0x1000000)for i in range(4)],data_HI16_LO16_seams=[hex(n)for n in data_bases],
           original_generic_generated_bound_words_equal=True,raw_GNU_links_equal_independent_binding_prediction=True,
           existing_relocations_retained_in_controls=True,effective_unexpected_relocation_controls=controls,
           source_installed=target_packet.installed(),matching_credit=0)
    (out/'rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
