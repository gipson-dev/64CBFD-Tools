"""Qualify a closed instruction permutation with both owner profiles and padders."""
from collections import Counter
import csv,io,json,shutil,struct,sys
from tools.experiments import game_startup_motion_1500e8c0_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools

OWNER='game_3BA70';RESET='func_1500E5C0'
def compile_profile(text,name,flags):
    obj=p.O/(name+'.o')
    if obj.exists():
        assert (p.O/(name+'.c')).read_text()==text
        return obj,(p.O/(name+'-diagnostics.txt')).read_text()
    run=p.subprocess.run
    def filtered(command,*args,**kwargs):
        if any(str(x).endswith('asm_processor.py')for x in command):command=[x for x in command if not str(x).startswith('-Wo,')]
        return run(command,*args,**kwargs)
    p.subprocess.run=filtered
    try:return p.compile_owner(p.R,p.O,text,name,flags=flags)
    finally:p.subprocess.run=run
def assemble(text,label):
    path=p.O/(label+'.s');obj=path.with_suffix('.o')
    if obj.exists():
        assert path.read_text()==text and not(p.O/(label+'-as.log')).read_text()
        return obj
    path.write_text(text)
    q=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True)
    (p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,q.stderr;return obj
def emit(kind,raw,reset,guards,override=None):
    kwargs=dict(word_patches_path=guards,function_objects={RESET:reset,**(override or{})})
    if kind=='generic':return pc.emit_padded_assembly(raw,p.B/'conker/retail_layout.us.txt',OWNER,**kwargs)
    return pg.emit_padded_assembly(raw,p.O/'original-owner.s',filename=OWNER,**kwargs)
def main():
    source=(p.O/'candidate23-zero-chain-source.c').read_text();a,b=p.function_span(source,p.FN)
    source=source.replace('/* This descriptor declaration is compatible with the existing copy provider. */','/* The copy provider reads this aligned descriptor through memcpy only. */')
    private_header='#include "'+str((p.O/'candidate-variables.h').relative_to(p.R/'conker'))+'"'
    production=source.replace(private_header,'#include "variables.h"')
    assert production!=source;(p.O/'selected-source.c').write_text(production);(p.O/'selected-private-source.c').write_text(source)
    raw,diag=compile_profile(source,'selected-owner',p.FLAGS)
    before_reset,_=compile_profile((p.B/p.SRC).read_text(),'before-reset',(*p.FLAGS,'-Wo,-loopunroll,0'))
    reset,diagreset=compile_profile(source,'selected-reset',(*p.FLAGS,'-Wo,-loopunroll,0'))
    truth,tr=p.payload(p.O/'original-target.o',p.FN);value,vr=p.payload(raw,p.FN)
    assert len(value)==len(truth)==480 and value!=truth
    def tokens(data,refs):return [(word[0],tuple(refs.get(i*4,())))for i,word in enumerate(struct.iter_unpack('>I',data))]
    vt,tt=tokens(value,vr),tokens(truth,tr);assert Counter(vt)==Counter(tt),'Not a closed instruction and binding permutation'
    changed=[i for i,(a,b)in enumerate(zip(vt,tt))if a!=b];assert len(changed)==48 and min(changed)==29 and max(changed)==87,changed
    # All moved words lie in the straight-line descriptor initialization block.
    # Calls and control-transfer words, 144-byte frame and saved RA stay literal.
    assert all((value[4*i]>>2)not in(1,2,3,4,5,6,7,20,21,22,23)for i in changed)
    ledger=(p.B/'conker/retail_word_patches.us.csv').read_text();reader=csv.DictReader(io.StringIO(ledger));fields=reader.fieldnames;existing=list(reader);assert not any(row['function']==p.FN for row in existing)
    def binding(items):return ';'.join(kind+':'+symbol for kind,symbol in items)or'-'
    additions=[]
    for i in changed:
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(i*4),expected=f'0x{vt[i][0]:08X}',replacement=f'0x{tt[i][0]:08X}',expected_relocations=binding(vt[i][1]),replacement_relocations=binding(tt[i][1]),note='Normalize closed startup descriptor initialization schedule',omit='false')
        # Match the existing CSV field names exactly, failing rather than silently dropping evidence.
        assert not set(row)-set(fields),(fields,row)
        additions.append(row)
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fields,lineterminator='\n');writer.writerows(additions)
    prefix=(p.B/'conker/retail_word_patches.us.csv').read_bytes();assert prefix.endswith(b'\n')
    (p.O/'selected-guards.csv').write_bytes(prefix+out.getvalue().encode());(p.O/'new-guard-rows.json').write_text(json.dumps(additions,indent=2)+'\n')
    names=len(p.parse_object(p.O/'before.o')[1])-1
    for before,after in((p.O/'before.o',raw),(before_reset,reset)):
        assert same_functions(before,after,{p.FN})==names
        assert p.normalized_pools(before)==p.normalized_pools(after)
        aa,bb=alloc_pools(before),alloc_pools(after);assert {k:v for k,v in aa.items()if k!='.reginfo'}=={k:v for k,v in bb.items()if k!='.reginfo'}
    # Reconstruct every owner slot from the fingerprinted prepared retail image.
    rows=[r for r in csv.DictReader(io.StringIO((p.B/'conker/retail_layout.us.txt').read_text()))if r['filename']==OWNER]
    parts=['.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n']
    fingerprints=json.loads((p.B/'fingerprints.json').read_bytes());rompath=p.R/'conker/conker.us.bin';assert p.sha(rompath)==fingerprints['inputs']['conker/conker.us.bin'];rom=rompath.read_bytes()
    for row in rows:
        start,end=int(row['address'],0),int(row['end'],0);parts.append('glabel '+row['function'])
        for va in range(start,end,4):
            offset=va-0x15000000+0x2d4b0;word=struct.unpack_from('>I',rom,offset)[0];parts.append(f'    /* {offset:X} {va:X} {word:08X} */ .word 0x{word:08X}')
        parts.append('endlabel '+row['function'])
    (p.O/'original-owner.s').write_text('\n'.join(parts))
    outputs=[]
    for kind in('generic','generated'):
        before=assemble(emit(kind,p.O/'before.o',before_reset,p.B/'conker/retail_word_patches.us.csv'),'before-'+kind)
        assert before.read_bytes()==(p.O/'before-padded-owner.o').read_bytes(),kind
        after=assemble(emit(kind,raw,reset,p.O/'selected-guards.csv'),'selected-'+kind)
        original=assemble(emit(kind,p.O/'before.o',before_reset,p.B/'conker/retail_word_patches.us.csv',{p.FN:p.O/'original-target.o'}),'original-substitution-'+kind)
        assert after.read_bytes()==original.read_bytes() and p.payload(after,p.FN)==(truth,tr),kind
        assert same_functions(before,after,{p.FN})==names and alloc_pools(before)==alloc_pools(after)
        outputs.append(after)
    assert outputs[0].read_bytes()==outputs[1].read_bytes()
    metadata={name:{section:alloc_pools(p.O/name)[section]for section in('.reginfo',)}for name in('before.o','selected-owner.o','original-target.o')}
    # Save JSON-ready raw allocation metadata, without claiming it is unchanged.
    masks={name:list(struct.unpack('>6I',row['.reginfo'][4]))for name,row in metadata.items()}
    assert masks=={'before.o':[0xa300cffe,0,0x50550,0,0,0x7ff0],'selected-owner.o':[0xa300fffe,0,0x70555,0,0,0x7ff0],'original-target.o':[0xa300fff6,0,0x50555,0,0,0]}
    # Added GPR12/13 and F0/F2 occur in retail; F17 is an unused caller-saved allocator bit.
    assert masks['selected-owner.o'][0]^masks['before.o'][0]==0x3000
    assert masks['selected-owner.o'][2]^masks['before.o'][2]==0x20005
    report=dict(function=p.FN,words=120,frame=144,raw_direct_words=72,closed_schedule_guards=48,insertions=0,omissions=0,closed_instruction_and_binding_multiset=True,unchanged_neighbors_each_profile=names,both_profiles_and_complete_padders_qualified=True,original_substitution_equal=True,padded_metadata_fixed=True,raw_register_masks=masks,raw_source_semantics_qualified_separately=True,source_sha256=p.sha(p.O/'selected-source.c'),private_source_sha256=p.sha(p.O/'selected-private-source.c'),header_sha256=p.sha(p.O/'candidate-variables.h'),padded_owner_sha256=p.sha(outputs[0]),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
