"""N198 independent GNU rebases and every-byte all-header-owner image gate."""
from collections import Counter,defaultdict
import csv,json,re,struct
from tools.experiments import game_actor_record_launch_15071fdc_compile as q
from tools.experiments.game_actor_record_launch_15071fdc_proof import normalize as normalize_words
def normalize(data,refs,rows):
 words,bindings,_=normalize_words(struct.unpack('>114I',data),refs);return struct.pack('>114I',*words),bindings
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_one_shot_timer_match import canonical_symbols
from tools.check_game_data_layout import audit_layout
from tools.tests.test_game_record_constructor_match import elf_slot_offset

def rebases():
    fields=next(csv.reader((q.B/'conker/retail_word_patches.us.csv').open()))
    rows=list(csv.DictReader((q.O/'guard-additions.csv').open(),fieldnames=fields));streams=[]
    for label,name in [('original','original-target.o'),('normalized','selected-owner.o'),('generic','selected-generic-owner.o')]:
        data,refs=q.payload(q.O/name,q.FN)
        if label=='normalized':data,refs=normalize(data,refs,rows)
        obj=q.assemble(assembly(data,refs,'rebase_actor_record'),label+'-rebase');streams.append((label,obj,data,refs,0))
    assert all((data,refs)==streams[0][2:4] for _,_,data,refs,_ in streams)
    raw=q.O/'selected-owner.o';data,refs=q.payload(raw,q.FN);offset=next(f[1] for _,n,f,_ in q.symbol_rows(raw.read_bytes()) if n==q.FN)
    streams.append(('raw-real-object',raw,data,refs,offset));syms=q.symbols();links=0;raw_words=[];normalized=[]
    for group,low in enumerate((0x7ffc,0x8000,0xfffc,0x10000)):
        entry=q.ENTRY+group*0x1000000;places=dict(syms)
        places.update(D_800CC2D0=0x80200000+low,D_800D154C=0x80300000+(0x10000,0xfffc,0x8000,0x7ffc)[group],D_800D1580=0x80400000+low,D_800C3E78=0x80500001+low,D_80099F48=0x80600000+(0xfffc,0x10000,0x7ffc,0x8000)[group],func_1505E650=0x1505e650+group*0x1000000)
        for n,off in [('D_800CC2E8',0x18),('D_800CC2F0',0x20),('D_800CC2F4',0x24),('D_800CC30C',0x3c),('D_800CC346',0x76),('D_800CC351',0x81),('D_800CC49C',0x1cc),('D_800CC544',0x274),('D_800CC5E8',0x318),('D_800CC5EC',0x31c)]:places[n]=places['D_800CC2D0']+off
        spans=[(places[n],size,n) for n,size in [('D_800D154C',4),('D_800D1580',4),('D_800CC2D0',26*812),('D_800C3E78',1),('D_80099F48',4)]]
        assert all(a+n<=b or b+m<=a for a,n,_ in spans for b,m,_ in spans if a!=b)
        expected=None
        for label,obj,data,refs,offset in streams:
            ld=q.O/('rebase-'+str(group)+'-'+label+'.ld');elf=ld.with_suffix('.elf')
            ld.write_text('\n'.join(n+' = '+hex(v)+';' for n,v in sorted(places.items()) if n!=q.FN and re.fullmatch(r'[A-Za-z_]\w*',n))+'\nSECTIONS { .text '+hex(entry-offset)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug) *(.data) *(.bss) } }\n')
            q.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e',q.FN if offset else 'rebase_actor_record',str(obj),'-o',str(elf)],q.R,elf.stem+'.log')
            at,text=sections(elf)['.text'];assert at+offset==entry;blob=text[offset:offset+len(data)]
            assert blob==struct.pack('>'+str(len(data)//4)+'I',*q.bound_blob(data,refs,places)),(group,label,'GNU carry/pairing differs')
            record=dict(group=group,entry=entry,places={n:places[n] for n in ('D_800D154C','D_800D1580','D_800CC2D0','D_800C3E78','D_80099F48','func_1505E650')},words=list(struct.unpack('>'+str(len(blob)//4)+'I',blob)))
            if label=='raw-real-object':raw_words.append(record)
            elif label=='original':expected=blob;normalized.append(record)
            else:assert blob==expected
            links+=1
    (q.O/'raw-linked-rebases.json').write_text(json.dumps(raw_words,indent=2)+'\n');(q.O/'normalized-linked-rebases.json').write_text(json.dumps(normalized,indent=2)+'\n')
    return q.report('rebase-screen',dict(function=q.FN,actual_GNU_links=links,placement_groups=4,independent_disjoint_declared_globals=True,low_half_carry_boundaries=True,real_raw_compiler_relocation_order_retained=True,all114_normalized_words_verified=True,all114_raw_words_verified=True,source_installed=False,matching_credit=0))

def link(label,owner):
    # GNU ld synthesizes STT_FILE from the object basename when the padder has
    # no .file directive. Preserve the actual production basename in both
    # independent trees; never discard or mask this observable metadata.
    staged=q.O/(label+'-objects')/'game_981E0.c.o';staged.parent.mkdir(exist_ok=True)
    if staged.exists():assert staged.read_bytes()==owner.read_bytes()
    else:staged.write_bytes(owner.read_bytes())
    owner=staged
    text=(q.B/'conker/build/conker.ld').read_text();fp=json.loads((q.PACKET/'header-baseline/fingerprints.json').read_bytes());substitutions=0
    for name in fp['objects']:
        old=name.removeprefix('conker/');path=owner if old=='build/src/game_981E0.c.o' else q.O/'header-shadow'/old.removeprefix('build/')
        assert path.exists() and text.count(old+'(')>=1,(name,text.count(old));text=text.replace(old+'(',path.relative_to(q.C).as_posix()+'(');substitutions+=1
    assert substitutions==571
    script=q.O/(label+'.ld');script.write_text(text);elf=script.with_suffix('.elf')
    q.run(['mips-linux-gnu-ld','-T',script.relative_to(q.C).as_posix(),*['-T'+n for n in ('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(q.C).as_posix()],q.C,label+'-link.log');return elf
def headers(data):
    h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);ss=[struct.unpack_from('>10I',data,h[6]+i*h[11]) for i in range(h[12])];st=ss[h[13]];names=data[st[4]:st[4]+st[5]];return ss,lambda s:names[s[0]:].split(b'\0',1)[0]
def image():
    assert json.loads((q.O/'header-shadow-qualification.json').read_bytes())['owners']==571
    reference=link('reference-image',q.O/'independent-generic-owner.o');proposed=link('proposed-image',q.O/'actual-selected-padded-owner.o')
    before=(q.B/'conker/build/conker.us.elf').read_bytes();after=proposed.read_bytes();assert reference.read_bytes()==after and len(before)==len(after)
    removed=list((canonical_symbols(before)-canonical_symbols(after)).elements());added=list((canonical_symbols(after)-canonical_symbols(before)).elements())
    assert {r[0]:r[2] for r in removed}=={q.FN:12} and {r[0]:r[2] for r in added}=={q.FN:456},(removed,added)
    ss,name=headers(before);assert headers(after)[0]==ss;game=next(s for s in ss if name(s)==b'.game');predicted=bytearray(before)
    begin=game[4]+q.ENTRY-0x15000000;blob=(q.O/'original-func_15071FDC.bin').read_bytes();assert len(blob)==456
    predicted[begin:begin+456]=blob
    [(at,n,f,_)]=[r for r in q.symbol_rows(before) if r[1]==q.FN];assert f[1:3]==(q.ENTRY,12);struct.pack_into('>I',predicted,at+8,456)
    oldrows=q.symbol_rows(predicted);newrows=q.symbol_rows(after);canonical=lambda rows:Counter((n,*f[1:]) for _,n,f,_ in rows);assert canonical(oldrows)==canonical(newrows)
    sym=next(s for s in ss if s[1]==2);strings=ss[sym[6]];oldstrings=bytes(predicted[strings[4]:strings[4]+strings[5]]);newstrings=after[strings[4]:strings[4]+strings[5]]
    assert Counter(oldstrings.split(b'\0'))==Counter(newstrings.split(b'\0'));definitions=defaultdict(list);positions=defaultdict(list);moved=[]
    for offset,n,f,_ in oldrows:definitions[(n,*f[1:])].append(f);positions[(n,*f[1:])].append(offset)
    for offset,n,f,_ in newrows:
        prior=definitions[(n,*f[1:])].pop();oldoff=positions[(n,*f[1:])].pop(0)
        if oldoff!=offset:moved.append(n)
        assert prior[1:]==f[1:] and newstrings[f[0]:].split(b'\0',1)[0].decode()==n;struct.pack_into('>IIIBBH',predicted,offset,f[0],*prior[1:])
    assert not any(definitions.values());predicted[strings[4]:strings[4]+strings[5]]=newstrings
    assert bytes(predicted)==after,'Every byte; one explicit target slot and extent; no exclusions'
    path=q.O/'strict-predicted-image.elf';path.write_bytes(predicted);protected=audit_layout(path,q.C);assert protected['exact'];controls=[]
    for label,offset in [('target-code',begin),('neighbor-code',begin-4),('target-extent',at+11),('ELF-header',24),('protected-data',elf_slot_offset(after,0x800ab68c,4)),('symbol-serialization',sym[4]+16)]:
        bad=bytearray(after);bad[offset]^=1;assert bytes(bad)!=bytes(predicted);controls.append(label)
    return q.report('strict-image-screen',dict(function=q.FN,every_byte_prediction_equal=True,reference_and_proposed_identical=True,comparison_exclusions=0,header_dependent_objects_linked=571,changed_bytes=sum(a!=b for a,b in zip(before,after)),code_bytes=sum(a!=b for a,b in zip(before[begin:begin+456],after[begin:begin+456])),symbol_positions_changed=len(moved),moved_symbol_names=moved,target_size_change=[12,456],all_other_symbol_definitions_fixed=True,protected_data=protected,negative_controls=controls,ELF_SHA256=q.sha(proposed),source_installed=False,matching_credit=0))
def main():rebases();image()
if __name__=='__main__':main()
