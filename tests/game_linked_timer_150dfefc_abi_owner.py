"""Correct the unmatched provider ABI and audit its complete actual Make owner."""
from pathlib import Path
import json,shlex,struct,subprocess,sys
from tools.experiments import game_linked_timer_150dfefc_match as p
from tools.experiments.game_player_status_accessor_match import alloc_pools
SRC='conker/src/game/generated_133190.c';REL='src/game/generated_133190.c';FN='func_15107700'
OLD='s32 func_15107700() {\n    return 0;\n}'
NEW='''/* Unmatched factory body; preserve its recovered twelve-word input ABI. */
void *func_15107700(struct127 *actor, s16 heading, s16 pitch, s16 duration,
                    s32 kind, f32 speed, f32 size, s16 mode, s16 count,
                    u8 *color, u8 priority, s32 context) {
    return NULL;
}'''
def recipe(source,phase):
    root=p.O/('abi-'+phase+'-make');target=root/(REL+'.o')
    if root.exists():
        assert target.exists() and Path(str(target)+'.compact').exists() and (p.O/('abi-'+phase+'-commands.json')).exists()
        return target,Path(str(target)+'.compact')
    target.parent.mkdir(parents=True)
    q=subprocess.run(['make','--no-print-directory','-f',str(p.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+root.relative_to(p.C).as_posix(),target.relative_to(p.C).as_posix()],cwd=p.C,capture_output=True,text=True);(p.O/('abi-'+phase+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(line) for line in q.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')]
    assert len(rows)==5 and sum(row[0]=='../ido/ido5.3_recomp/cc' for row in rows)==1,rows
    rows=[[source.relative_to(p.C).as_posix() if a==REL else a for a in row] for row in rows]
    def shell(row):
        if '>' in row:
            assert row[-2]=='>';return shlex.join(row[:-2])+' > '+shlex.quote(row[-1])
        return shlex.join(row)
    script=p.O/('abi-'+phase+'.mk');script.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+shell(row)+'\n' for row in rows));(p.O/('abi-'+phase+'-commands.json')).write_text(json.dumps(rows,indent=2)+'\n')
    q=subprocess.run(['make','--no-print-directory','-f',str(script),'all'],cwd=p.C,capture_output=True,text=True);(p.O/('abi-'+phase+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-2500:]
    return target,Path(str(target)+'.compact')
def main():
    source=p.O/'abi-selected-source.c';before=(p.B/SRC).read_text();assert before.count(OLD)==1
    if source.exists():assert source.read_text()==before.replace(OLD,NEW)
    else:source.write_text(before.replace(OLD,NEW))
    original,raw_before=recipe(p.B/SRC,'before');selected,raw_selected=recipe(source,'selected')
    names=p.parse_object(raw_before)[1];assert set(names)==set(p.parse_object(raw_selected)[1]);fixed=[n for n in names if p.payload(raw_before,n)==p.payload(raw_selected,n)]
    assert len(fixed)==len(names)-1 and set(names)-set(fixed)=={FN} and alloc_pools(raw_before)==alloc_pools(raw_selected)
    assert original.read_bytes()==(p.B/'conker/build/src/game/generated_133190.c.o').read_bytes()
    oldblob,oldrefs=p.payload(raw_before,FN);blob,refs=p.payload(raw_selected,FN)
    assert oldblob==bytes.fromhex('0000102503e0000800000000') and not oldrefs
    stencil=struct.pack('>7I',0xafa40000,0xafa50004,0xafa60008,0xafa7000c,0x00001025,0x03e00008,0)
    assert blob==stencil and not refs
    for n in names:
        if n!=FN:assert p.payload(original,n)==p.payload(selected,n),('Padded ABI neighbor',n)
    assert p.normalized_pools(original)==p.normalized_pools(selected)
    asm=p.O/'abi-independent-stencil.s';obj=p.O/'abi-independent-stencil.o'
    text='.set noat\n.set noreorder\n.text\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+''.join('sw $'+str(j)+','+str(4*(j-4))+'($sp)\n' for j in range(4,8))+'or $2,$0,$0\njr $31\nnop\n.size '+FN+',.-'+FN+'\n'
    if obj.exists():assert asm.read_text()==text
    else:
        assert not asm.exists();asm.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-o',str(obj),str(asm)],capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr)
    assert p.payload(obj,FN)==(stencil,{})
    from tools import pad_generated_object as pg
    sys.modules['pad_generated_object']=pg
    from tools import pad_c_object as pc
    owners=[]
    for kind in ('generic','generated'):
        if kind=='generic':text=pc.emit_padded_assembly(raw_before,p.B/'conker/retail_layout.us.txt','generated_133190',rodata_symbol='D_800A2420',word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={FN:obj})
        else:text=pg.emit_padded_assembly(raw_before,p.B/'conker/asm/133190.s',filename='generated_133190',rodata_symbol='D_800A2420',word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={FN:obj})
        path=p.O/('abi-independent-'+kind+'.s');output=path.with_suffix('.o');assert not path.exists() and not output.exists();path.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(output),str(path)],cwd=p.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr);assert output.read_bytes()==selected.read_bytes();owners.append(kind)
    row=dict(function=FN,source=SRC,actual_input_words=12,return_type='void *',signature=['struct127 *','s16','s16','s16','s32','f32','f32','s16','s16','u8 *','u8','s32'],body_is_unmatched_zero_placeholder=True,raw_words_before=3,raw_words_after=7,only_new_instructions='SW A0/A1/A2/A3 to incoming argument homes 0/4/8/12; null return unchanged',raw_and_padded_owner_neighbors_fixed=len(fixed),all_allocatable_pools_and_register_metadata_fixed=True,complete_actual_padded_owner_equal_independent_assembly_stencil=True,both_padders=owners,actual_stages_per_phase=5,compiler_invocations_total=2,source_sha256=p.sha(source),padded_owner_sha256=p.sha(selected),source_installed=False,matching_credit=0)
    (p.O/'abi-owner-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
