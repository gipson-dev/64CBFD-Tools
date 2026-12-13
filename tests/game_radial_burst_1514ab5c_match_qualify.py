"""Qualify the radial burst's five scheduling words and retained literal pool."""
from tools.experiments.game_radial_burst_1514ab5c_match import *
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.tests.game_owner_pool import sections
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.alternative_source_draft_word_screen import emit_function
import io,re
LABEL='selected-v11';RAW=O/(LABEL+'-owner.o');GUARDS=O/'proposed-guards-v11.csv'
BASE=O/'baseline-v4-owner.o';CALLER='func_151A743C';CSRC='src/game/generated_1D43B0.c'
POOL=struct.pack('>8I',0x3D3851EC,0x3F333333,0x41B4CCCD,0x415C9375,0x4267E042,0x422ADB23,0x42ED86A8,0)
CONSTANTS={('D_%08X'%(0x800A57B0+4*i)):0x800A57B0+4*i for i in range(7)}
BOUND=dict(SYMBOLS,**{'.rodata':0x800A57B0})

def assemble(text,label):
    p=O/(label+'.s');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
    cmd=json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][-1]
    cmd[cmd.index('-o')+1]=obj.relative_to(C).as_posix();cmd[-1]=p.relative_to(C).as_posix()
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr)
    return obj

def certificate(raw,truth):
    assert len(raw)==len(truth)==144
    assert raw[32:34]==(0xA7AE00A8,0xA7AF00AA)and truth[32:34]==(0xA7AF00AA,0xA7AE00A8)
    assert raw[56]==truth[56]==0x00402025
    assert raw[57:60]==(0x2484FFC0,0x308C00FF,0x305000FF)
    assert truth[57:60]==(0x309000FF,0x2484FFC0,0x308C00FF)
    out=list(raw);out[32:34]=truth[32:34];out[57:60]=truth[57:60];assert tuple(out)==tuple(truth)
    # At index 56, A0 := V0. In either schedule S0 := V0 & 255,
    # A0 := (V0-64) mod 2^32 and T4 := A0 & 255. There are no other
    # instructions, memory accesses, branches, calls or live writes here.
    for x in (*range(65536),0x7FFFFFFF,0x80000000,0xFFFFFFC0,0xFFFFFFFF):
        assert(x&255,((x-64)&0xFFFFFFFF)&255)==(x&255,(x-64)&255)
    return dict(disjoint_halfword_store_offsets=[0xA8,0xAA],private_O32_frame_valid_required=True,register_interval=[56,60],entry_relation='A0 equals V0 after MOVE at 56',final_relations=['S0=V0&255','A0=(V0-64) mod 2^32','T4=A0&255'],universal_bitvector_argument=True,interior_fault_prefix_identity_not_claimed=True)

def emit(obj,generic,guards,overrides=None,rodata=True):
    kw=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides,rodata_symbol='D_800A57B0'if rodata else None)
    if generic:
        kw.pop('filename');return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,**kw)
    return pg.emit_padded_assembly(obj,B/'conker/asm/176A00.s',**kw)

def identities(p):
    text,fns,rs=parse_object(p)
    return {n:dict(body_sha256=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),size=f['size'],relocations={str(a-f['value']):[list(x)for x in v]for a,v in rs.items()if f['value']<=a<f['value']+f['size']})for n,f in fns.items()}

def main():
    dest=O/'qualification-v11.json';assert not dest.exists()
    source=(O/'candidate-v9b-variant-byte.c').read_text()
    source=source.replace('typedef union { s32 bits; f32 value; } RadialBurstWord1514AB5C;\n\n','').replace('/* Emit a radial burst; the caller transports Z as raw bits in its integer word. */','/* Emit count radial particles, retaining the original per-burst descriptor state. */')
    p=O/(LABEL+'.c');assert not p.exists();p.write_text(source);execute(p,LABEL)
    assert same_functions(RAW,BASE,(FN,))==35
    assert sections(RAW)['.rodata'][1]==POOL
    a,b=payload(RAW,FN);raw=tuple(bound_blob(a,b,BOUND));truth=struct.unpack('>144I',(O/'original-target.bin').read_bytes())
    proof=certificate(raw,truth)
    original=assemble((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-v11')
    g,gr=payload(original,FN);assert tuple(bound_blob(g,gr,SYMBOLS))==truth
    rows=[];rw=struct.unpack('>144I',a);gw=struct.unpack('>144I',g)
    for i in(32,33,57,58,59):
        assert not b.get(4*i)and not gr.get(4*i)
        rows.append(dict(filename=OWNER,function=FN,offset='0x%X'%(4*i),expected='0x%08X'%rw[i],replacement='0x%08X'%gw[i],expected_relocations='-',replacement_relocations='-',note='Normalize radial burst independent resource stores and RNG byte setup schedule',insert_after='',insert_after_relocations='',omit='false'))
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();buf=io.StringIO(newline='');w=csv.DictWriter(buf,fieldnames=list(csv.DictReader(old.decode().splitlines()).fieldnames),lineterminator='\r\n');w.writerows(rows);GUARDS.write_bytes(old+buf.getvalue().encode())
    elf=(B/'conker/build/conker.us.elf').read_bytes();rom=(C/'conker.us.bin').read_bytes();at=elf_slot_offset(elf,0x800A57B0,28)
    assert elf[at:at+28]==rom[0x24A270:0x24A28C]==POOL[:28]
    assert all(SYMBOLS[n]==v for n,v in CONSTANTS.items())
    assert sections(BASE).get('.rodata',(None,b''))[1]==b''
    outputs={};canonical=(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN)
    for i,n in reversed(list(enumerate(CONSTANTS))):canonical=canonical.replace(n,'D_800A57B0+%d'%(i*4))if i else canonical
    # Canonical pooled original has the same instructions and addends as the
    # retail named constants. Independent GNU links below verify this relation.
    original_pool=assemble(canonical,'original-pooled-v11')
    for label,generic in(('generic',True),('generated',False)):
        before=assemble(emit(BASE,generic,B/'conker/retail_word_patches.us.csv',rodata=False),'before-v11-'+label)
        assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(BASE,generic,B/'conker/retail_word_patches.us.csv',{FN:original_pool}),'reference-v11-'+label)
        selected=assemble(emit(RAW,generic,GUARDS),'selected-v11-'+label)
        assert selected.read_bytes()==reference.read_bytes()
        assert same_functions(selected,before,(FN,))==35
        assert tuple(bound_blob(*payload(selected,FN),SYMBOLS))==truth
        assert normalized_pools(selected)==normalized_pools(before)
        outputs[label]=sha(selected)
    assert outputs['generic']==outputs['generated']
    # Caller API repair must preserve every physical instruction and pool.
    co=O/'caller-float-API-v8b-owner.o';cb=O/'caller-baseline-v8-owner.o'
    assert same_functions(co,cb)==7 and normalized_pools(co)==normalized_pools(cb)
    for label,obj in(('before',cb),('selected',co)):
        text=pg.emit_padded_assembly(obj,B/'conker/asm/1D43B0.s',filename='generated_1D43B0',word_patches_path=B/'conker/retail_word_patches.us.csv')
        ob=assemble(text,'caller-'+label+'-v11');assert ob.read_bytes()==(B/('conker/build/'+CSRC+'.o')).read_bytes()
    manifest=dict(function=FN,body_words=144,frame=208,pool_bytes=32,pool_sha256=hashlib.sha256(POOL).hexdigest(),original_literal_bytes=28,alignment_bytes_not_bound=4,retail_anchor='D_800A57B0',raw_identities=identities(RAW),raw_body_sha256=hashlib.sha256(a).hexdigest(),raw_relocations={str(k):[list(x)for x in v]for k,v in b.items()})
    (O/'pool-manifest-v11.json').write_text(json.dumps(manifest,indent=2)+'\n')
    row=dict(passed=True,source_SHA256=sha(p),raw_words=144,frame=208,direct_words=139,guard_rows=5,insertions=0,omissions=0,unchanged_raw_neighbors=35,unchanged_padded_neighbors=35,prior_owner_guards=154,guard_SHA256=sha(GUARDS),certificate=proof,retail_constant_bytes_match_ROM_and_baseline=28,compiler_alignment_discarded_bytes=4,original_named_constants_canonicalized_only_under_verified_contiguous_relation=True,both_padders_original_substitution_equal=True,padded_outputs=outputs,caller_API_repair_all117words_and_7_owner_functions_fixed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
