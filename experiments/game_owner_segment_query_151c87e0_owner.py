from tools.experiments import game_owner_segment_query_151c87e0_packet as target_packet
"""Fresh complete before/proposed five-stage recipes, both padders, original ASM."""
import json,re,shlex,struct,subprocess
from tools.experiments import game_owner_segment_query_151c87e0_compile as m
from tools import pad_generated_object as pg
import sys
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels

OWNER='generated_1F4650'
def assemble(text,path):
    source=path.with_suffix('.s');source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(path),str(source)],cwd=m.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
def bound(path,name=m.FN):
    data,refs=m.payload(path,name);return struct.pack('>'+str(len(data)//4)+'I',*m.bound_blob(data,refs,m.symbol_table))
def compile_source(label,source,guards,toolroot=None):
    tools=m.R/'tools' if toolroot is None else toolroot
    out=m.O/('replay-owner-'+label+'-make');obj=out/(m.SOURCE+'.o');obj.parent.mkdir(parents=True,exist_ok=True)
    fixture=m.O/('replay-owner-'+label+'-source.c');fixture.write_bytes(source.read_bytes())
    q=subprocess.run(['make','-f',str(m.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+out.relative_to(m.C).as_posix(),obj.relative_to(m.C).as_posix()],cwd=m.C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    recipe=[shlex.split(line) for line in q.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')]
    assert len(recipe)==5 and all(flag in recipe[1] for flag in ('-O2','-g3','-mips2','-o32'))
    recipe=[[fixture.relative_to(m.C).as_posix() if x==m.SOURCE else guards.relative_to(m.C).as_posix() if x=='retail_word_patches.us.csv' else str(tools/x[9:]) if x.startswith('../tools/') else x for x in row] for row in recipe]
    mk=m.O/('replay-owner-'+label+'.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join('>' if x=='>' else shlex.quote(x) for x in row)+'\n' for row in recipe))
    q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=m.C,capture_output=True,text=True);(m.O/('replay-owner-'+label+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    (m.O/('replay-owner-'+label+'-commands.json')).write_text(json.dumps(recipe,indent=2)+'\n')
    return obj.with_suffix('.o.compact'),obj
def emit(raw,kind,guards,overrides=None):
    if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,m.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=overrides),m.O/'original-owner.s')
    return pg.emit_padded_assembly(raw,m.O/'original-owner.s',filename=OWNER,word_patches_path=guards,function_objects=overrides)
def main(toolroot=None):
    target_packet.prepare()
    before,bp=compile_source('before',m.O/'before-source.c',m.B/'conker/retail_word_patches.us.csv',toolroot)
    after,ap=compile_source('after',m.O/'qualified-source.c',m.O/'proposed-guards.csv',toolroot)
    assert bp.read_bytes()==(m.O/'before-owner.o').read_bytes()
    assert ap.read_bytes()==(m.O/'proposed-generated.o').read_bytes()
    assert m.same_functions(before,after,{m.FN})==45 and normalized_pools(before)==normalized_pools(after)
    assert m.payload(after,m.FN)==m.payload(m.O/'qualified-owner.o',m.FN)
    assert m.payload(before,'func_151C86AC')==m.payload(after,'func_151C86AC')
    target=m.O/'replay-original-target.o'
    assemble((m.O/'original-function.s').read_text().replace('endlabel '+m.FN,'.size '+m.FN+',.-'+m.FN),target)
    assert bound(target)==(m.O/'original-function.bin').read_bytes()
    for phase,raw,padded,guards in (('before',before,bp,m.B/'conker/retail_word_patches.us.csv'),('proposed',after,ap,m.O/'proposed-guards.csv')):
        for kind in ('generic','generated'):
            obj=m.O/('replay-'+phase+'-'+kind+'.o');assemble(emit(raw,kind,guards),obj)
            assert obj.read_bytes()==padded.read_bytes()
            if phase=='proposed':
                assert bound(obj)==(m.O/'original-function.bin').read_bytes()
                assert m.same_functions(bp,obj,{m.FN})==45 and normalized_pools(bp)==normalized_pools(obj)
                independent=m.O/('replay-independent-original-'+kind+'-owner.o')
                assemble(emit(raw,kind,m.B/'conker/retail_word_patches.us.csv',{m.FN:target}),independent)
                assert independent.read_bytes()==obj.read_bytes()
    q=dict(raw_words=111,direct_words=86,frame=176,checked_schedule_words=25,insertions=0,omissions=0,
        actual_Make_commands_per_phase=5,fresh_baseline_object_every_byte_equal=True,
        fresh_proposed_object_every_byte_equal=True,all45_raw_and_padded_neighbors_unchanged=True,
        raw_and_padded_literal_pools_unchanged=True,typed64_word_caller_code_and_bindings_unchanged=True,
        both_padders_and_independent_original_whole_owner_equal=True,original_ASM_jump_labels_preserved=7,
        selected_tools_scripts_used_for_both_actual_recipes=True,padded_SHA256=m.sha(ap),source_installed=target_packet.installed(),matching_credit=0)
    (m.O/'replay-owner.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
