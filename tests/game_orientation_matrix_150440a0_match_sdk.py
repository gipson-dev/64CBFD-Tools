"""Whole-owner SDK32 types and incompatible API controls; production stays plain C."""
from tools.experiments.game_orientation_matrix_150440a0_match import *
from concurrent.futures import ThreadPoolExecutor
from tools.tests.test_game_projected_packet_draw import native_command
PINS=[('pointer','sizeof(void*)==4'),('signed-word','sizeof(s32)==4&&(s32)0xFFFFFFFFu<0'),('half','sizeof(s16)==2&&(s16)0xFFFF<0'),('byte','sizeof(u8)==1&&(u8)255==255'),('float','sizeof(f32)==4'),('double','sizeof(f64)==8'),('matrix','sizeof(f32[4][4])==64'),('row','sizeof(((f32(*)[4])0)[0])==16'),('SDK-Mtx','sizeof(Mtx)==64')]

def code(s,bad=None,extra=''):
    assert s.count('&sp18')==4
    # Four inherited pointer-to-whole-array spellings in two unchanged helpers
    # have identical addresses but incompatible native pointer types. Repair
    # those spellings only in this syntax fixture, never in production source.
    s=s.replace('&sp18','sp18')
    return '#include <stddef.h>\n'+s+'\n'+extra+'\nvoid cbfd_sdk_matrix_pins(void){\n'+'\n'.join('switch(0){case 0:case ('+('0'if j==bad else expr)+'):break;}'for j,(_,expr)in enumerate(PINS))+'\n}\n'

def build(text,label,valid):
    p=O/('sdk-v7b-'+label+'.c');assert not p.exists();p.write_text(text);headers=O/'sdk-v7b-headers'
    cc=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][0]);cc=[cc[0],'-I',relative(headers),*cc[1:]];cc[cc.index('-o')+1]=relative(p.with_suffix('.o'));cc[-1]=relative(p);runs=[]
    native=native_command('-O2',valid=False);native=[native[0],'-I',headers.relative_to(R).as_posix(),*native[1:],'-fsyntax-only',p.relative_to(R).as_posix()]
    for compiler,args,cwd in(('IDO',cc,C),('native',native,R)):
        q=subprocess.run(args,cwd=cwd,capture_output=True,text=True);log=O/('sdk-v7b-'+label+'-'+compiler+'.log');log.write_text(q.stdout+q.stderr);assert(q.returncode==0 and not(q.stdout or q.stderr))if valid else q.returncode!=0,(label,compiler,(q.stdout+q.stderr)[-4000:]);runs.append(dict(compiler=compiler,exit=q.returncode,log_SHA256=sha(log)))
    return label,runs

def main():
    dest=O/'owner-sdk-v7.json';assert not dest.exists();headers=O/'sdk-v7b-headers';assert not headers.exists();headers.mkdir()
    for name in('functions.h','variables.h'):
        source=B/'conker/include'/name;assert sha(source)==sha(C/'include'/name);data=source.read_bytes();(headers/name).write_bytes(data.replace(b'\r\n',b'\n'));assert (headers/name).read_bytes().replace(b'\r',b'')==data.replace(b'\r',b'')
    s=(O/'candidate-v7.c').read_text();jobs=[(code(s),'positive',True)]+[(code(s,j),'bad-'+name,False)for j,(name,expr)in enumerate(PINS)]
    signature='void func_150440A0(f32 matrix[4][4], f32 eyeX, f32 eyeY, f32 eyeZ,\n                   f32 targetX, f32 targetY, f32 targetZ,\n                   f32 upX, f32 upY, f32 upZ)';assert s.count(signature)==2
    mutations=[('return',signature,signature.replace('void func_','s32 func_')),('matrix-width',signature,signature.replace('[4][4]','[4][3]')),('eye-double',signature,signature.replace('f32 eyeX','f64 eyeX')),('target-integer',signature,signature.replace('f32 targetZ','s32 targetZ')),('up-half',signature,signature.replace('f32 upZ','s16 upZ')),('const-output',signature,signature.replace('f32 matrix','const f32 matrix'))]
    for name,a,b in mutations:
        index=s.index(a+' {');altered=s[:index]+s[index:].replace(a,b,1);jobs.append((code(altered),'bad-'+name,False))
    for name,decl in(('sqrt-return','f64 sqrtf(f32);'),('sqrt-argument','f32 sqrtf(s32);')):jobs.append((code(s,extra=decl),'bad-'+name,False))
    with ThreadPoolExecutor(max_workers=4)as pool:runs=dict(pool.map(lambda a:build(*a),jobs))
    row=dict(passed=True,SDK_pins=len(PINS),quiet_positive_compiles=2,wrong_pin_hard_rejects=2*len(PINS),wrong_API_hard_rejects=16,whole_actual_owner_through_both_SDK32_compilers=True,SDK_only_four_legacy_array_address_spellings_repaired=True,production_source_legacy_helpers_and_headers_unchanged=True,SDK_only_functions_and_variables_header_CRLF_normalization=True,ordinary_compiler_inputs_not_changed=True,actual_owner_recipe_stays_three_plain_stages=True,root_API='void(f32[4][4],nine f32)',sqrt_API='f32(f32)',source_SHA256=sha(O/'candidate-v7.c'),runs=runs,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='runs'}),flush=True)

if __name__=='__main__':main()
