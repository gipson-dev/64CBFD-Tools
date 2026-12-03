"""Both complete padders, independent original substitution and actual selected Make."""
import csv,io,json,shlex,subprocess
from tools.experiments import game_directional_menu_records_150b7220_match as p
from tools import pad_generated_object as pg
p.sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
O=p.O;B=p.B;R=p.R;C=p.C;FN=p.FN;OWNER='generated_E4070'
def run(args,cwd=None,log=None):
    result=subprocess.run([str(arg) for arg in args],cwd=C if cwd is None else cwd,capture_output=True,text=True)
    if log:(O/log).write_bytes((result.stdout+result.stderr).encode())
    assert result.returncode==0,(result.stdout+result.stderr)[-3000:]
    return result.stdout
def assemble(text,label):
    source=O/(label+'.s');obj=source.with_suffix('.o');source.write_bytes(text.encode())
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',obj,source],cwd=R,capture_output=True,text=True)
    (O/(label+'-as.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and not q.stderr,q.stderr;return obj
def emit(kind,obj,guards,override=None):
    kw=dict(word_patches_path=guards,function_objects=override,rodata_symbol='jtbl_8009FD00_game')
    if kind=='generated':return pg.emit_padded_assembly(obj,B/'conker/asm/E4070.s',filename=OWNER,**kw)
    text=pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,**kw)
    # Generic layout has no jump-label input. Supply ONLY the original slice's
    # symbol exports, at their unchanged word offsets. No instruction is changed.
    start,end,functions,original_labels=pg.parse_retail_slice(B/'conker/asm/E4070.s')
    labels={address-start:names for address,names in original_labels.items()};seen=set();offset=0;lines=[]
    for line in text.splitlines():
        if offset in labels and offset not in seen and line.startswith(('.word ','.reloc ')):
            for name in labels[offset]:lines.extend(('.globl '+name,name+':'))
            seen.add(offset)
        lines.append(line)
        if line.startswith('.word '):offset+=4
        elif line.startswith('.space '):offset+=int(line.split()[1].rstrip(','),0)
    assert seen==set(labels)
    return '\n'.join(lines)+'\n'
def main():
    baseline=B/'conker/build/src/game/generated_E4070.c.o';original=p.payload(O/'original-target.o',FN);outputs=[];controls=[]
    for kind in ('generated','generic'):
        before=assemble(emit(kind,O/'before.o',B/'conker/retail_word_patches.us.csv'),'before-'+kind)
        assert before.read_bytes()==baseline.read_bytes()
        after=assemble(emit(kind,O/'selected-owner.o',O/'proposed-guards.csv'),'selected-'+kind)
        independent=assemble(emit(kind,O/'before.o',B/'conker/retail_word_patches.us.csv',{FN:O/'original-target.o'}),'original-substitution-'+kind)
        assert after.read_bytes()==independent.read_bytes() and p.payload(after,FN)==original
        assert p.same_functions(before,after,{FN})==20 and p.normalized_pools(before)==p.normalized_pools(after)
        outputs.append(after)
        rows=list(csv.DictReader(io.StringIO((O/'proposed-guards.csv').read_text())))
        owned=[i for i,row in enumerate(rows) if row['function']==FN]
        for index in (owned[0],owned[-1]):
            bad=[dict(row) for row in rows];bad[index]['expected']=hex(int(bad[index]['expected'],0)^1);buf=io.StringIO(newline='');writer=csv.DictWriter(buf,fieldnames=list(bad[0]),lineterminator='\n');writer.writeheader();writer.writerows(bad);stale=O/('stale-'+kind+'.csv');stale.write_bytes(buf.getvalue().encode())
            try:emit(kind,O/'selected-owner.o',stale)
            except ValueError as error:assert 'expected' in str(error).lower(),str(error);controls.append([kind,bad[index]['offset']])
            else:raise AssertionError('Ineffective stale expected guard')
    assert outputs[0].read_bytes()==outputs[1].read_bytes()
    source=O/'actual-selected-source.c';source.write_bytes((O/'selected-source.c').read_bytes());target=O/'actual-selected-make/src/game/generated_E4070.c.o';target.parent.mkdir(parents=True,exist_ok=True)
    commands=json.loads((O/'actual-before-commands.json').read_bytes())
    commands=[[v.replace('actual-before','actual-selected').replace((B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix(),(O/'proposed-guards.csv').relative_to(C).as_posix()) for v in row] for row in commands]
    (O/'actual-selected-commands.json').write_bytes((json.dumps(commands,indent=2)+'\n').encode())
    mk=O/'actual-selected.mk';mk.write_bytes(('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(v if v=='>' else shlex.quote(v) for v in row)+'\n' for row in commands)).encode())
    q=subprocess.run(['make','--no-print-directory','-f',mk,'all'],cwd=C,capture_output=True,text=True);(O/'actual-selected-Make.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,(q.stdout+q.stderr)[-3000:]
    assert target.read_bytes()==outputs[0].read_bytes()
    assert p.same_functions(O/'selected-owner.o',p.Path(str(target)+'.compact'),set())==21 and p.normalized_pools(O/'selected-owner.o')==p.normalized_pools(p.Path(str(target)+'.compact'))
    out=dict(function=FN,words=116,frame=128,guard_rows=len(owned),insertions=0,omissions=0,all20_neighbors_bodies_bindings_and_pools_fixed=True,both_complete_padders_equal=True,generic_comparison_original_jump_label_exports=sum(len(names) for names in pg.parse_retail_slice(B/'conker/asm/E4070.s')[3].values()),generic_comparison_export_overlay_changes_no_words=True,independent_original_substitution_equal=True,actual_selected_Make_stages=len(commands),actual_before_Make_stages=3,all21_actual_raw_functions_and_pools_equal_helper=True,stale_expected_controls=controls,source_sha256=p.sha(O/'selected-source.c'),raw_object_sha256=p.sha(O/'selected-owner.o'),padded_object_sha256=p.sha(outputs[0]),proposed_guards_sha256=p.sha(O/'proposed-guards.csv'),source_installed=False,matching_credit=0)
    (O/'objects.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
