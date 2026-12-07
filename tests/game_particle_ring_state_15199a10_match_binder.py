"""Keep the old binder profile valid and qualify an explicit new whole owner."""
from tools.experiments.game_particle_ring_state_15199a10_match import *
import importlib.util
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
folder=TOOLROOT
def load_checker(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
original=load_checker('frozen_pool_checker_replay',B/'tools/check_actor_ring_proximity_151987cc_pool.py')
checker=load_checker('selected_pool_checker_replay',TOOLROOT/'check_actor_ring_proximity_151987cc_pool.py')
PROFILE=O/'owner-profile-v21.json';RAW=O/'selected-raw-v17.o';BEFORE=O/'before-v3-owner.o';GUARDS=O/'selected-guards-v11.csv'
def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    command=['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)];q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
    assert not(O/'binder-v12.json').exists();assert checker.verify(BEFORE)==original.verify(BEFORE)
    assert checker.bind_assembly(BEFORE)==original.bind_assembly(BEFORE)
    assert checker.verify(RAW,PROFILE)['complete_owner_pinned']
    rejected=[]
    def reject(path,profile,label,message):
        try:checker.verify(path,profile)
        except ValueError as e:assert message in str(e),(label,str(e));rejected.append(label)
        else:raise AssertionError(('Accepted corruption',label))
    reject(RAW,None,'new-owner-under-old-default','Compact owner text changed')
    reject(BEFORE,PROFILE,'old-owner-under-new-profile','Compact owner text changed')
    blob=RAW.read_bytes();headers,chunk=checker._sections(blob);byname={n:(i,h)for i,n,h in headers};pi,pool=byname['.rodata'];ti,text=byname['.text'];si,sym=byname['.symtab'];ri,rel=byname['.rel.text'];raw,functions,refs=pg.parse_object(RAW);badfile=O/'negative-control-v12.o'
    for bit in range(128):
        bad=bytearray(blob);bad[pool[4]+bit//8]^=1<<(bit%8);badfile.write_bytes(bad);reject(badfile,PROFILE,'pool-bit-'+str(bit),'Literal bits')
    for name,f in functions.items():
        offsets=range(0,f['size'],4)if name==FN else(0,)
        for offset in offsets:
            bad=bytearray(blob);bad[text[4]+f['value']+offset+3]^=4;badfile.write_bytes(bad);reject(badfile,PROFILE,name+'-word-'+str(offset//4),'Compact owner text changed')
    names_header=headers[sym[6]][2];names=blob[names_header[4]:names_header[4]+names_header[5]]
    for at in range(sym[4],sym[4]+sym[5],sym[9]):
        row=pg.SYMBOL.unpack_from(blob,at)
        if pg.read_c_string(names,row[0])==FN:
            bad=bytearray(blob);struct.pack_into('>I',bad,at+8,row[2]+4);badfile.write_bytes(bad);reject(badfile,PROFILE,'function-extent','extent changed');break
    else:raise AssertionError('Missing symbol')
    at,info=pg.RELOCATION.unpack_from(blob,rel[4]);bad=bytearray(blob);struct.pack_into('>I',bad,rel[4]+4,(info&~255)|(6 if info&255==5 else 5));badfile.write_bytes(bad);reject(badfile,PROFILE,'relocation-kind','Literal binding')
    cli=folder/'check_actor_ring_proximity_151987cc_pool.py';positive=O/'CLI-bound-v12.s'
    q=subprocess.run([sys.executable,'-B',str(cli),str(RAW),'--bind-assembly',str(positive),'--owner-manifest',str(PROFILE)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and json.loads(q.stdout)['complete_owner_pinned']and positive.read_text()==checker.bind_assembly(RAW,PROFILE)
    negative=O/'CLI-must-not-exist-v12.s';q=subprocess.run([sys.executable,'-B',str(cli),str(RAW),'--bind-assembly',str(negative)],cwd=R,capture_output=True,text=True);assert q.returncode==1 and not negative.exists()and 'Compact owner text changed'in q.stderr
    bound=assemble(checker.bind_assembly(RAW,PROFILE),'selected-bound-v12');assert payload(bound,FN)==payload(RAW,FN)
    original_body=(O/'original-target.s').read_text().replace('glabel '+FN,'.globl '+FN+'\n.type '+FN+', @function\n'+FN+':').replace('endlabel '+FN,'.size '+FN+', .-'+FN)
    target=assemble('.set noat\n.set noreorder\n.section .text,"ax"\n'+original_body,'original-v12')
    for kind in('generated','generic'):
        opts=dict(filename='generated_1C2C60',word_patches_path=GUARDS)
        output=pg.emit_padded_assembly(bound,B/'conker/asm/1C2C60.s',**opts)if kind=='generated'else pc.emit_padded_assembly(bound,B/'conker/retail_layout.us.txt',**opts)
        actual=assemble(output,'selected-v12-'+kind);opts.update(word_patches_path=B/'conker/retail_word_patches.us.csv',function_objects={FN:target})
        expected=pg.emit_padded_assembly(bound,B/'conker/asm/1C2C60.s',**opts)if kind=='generated'else pc.emit_padded_assembly(bound,B/'conker/retail_layout.us.txt',**opts)
        predicted=assemble(expected,'original-substitution-v12-'+kind);assert actual.read_bytes()==predicted.read_bytes()
        baseline=B/'conker/build/src/game/generated_1C2C60.c.o'
        for name in functions.keys()-{FN}:assert payload(actual,name)==payload(baseline,name),name
        assert alloc_pools(actual)==alloc_pools(baseline)
    result=dict(passed=True,new_explicit_owner_profile_verified=True,default_old_profile_still_exact=True,default_binding_assembly_identical=True,stale_profile_and_missing_option_rejected=True,CLI_and_API_identical=True,CLI_failure_creates_no_output=True,corruption_controls=len(rejected),pool_bit_controls=128,new_target_word_controls=137,other_function_first_word_controls=68,function_extent_and_relocation_controls=2,both_padders_equal_independent_original_substitution=True,raw_and_padded_other_functions_unchanged=68,existing_pool_literal_and_discarded_alignment_unchanged=True,source_installed=False,matching_credit=0)
    (O/'binder-v12.json').write_text(json.dumps(result,indent=2)+'\n');(O/'binder-controls-v12.json').write_text(json.dumps(rejected,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
