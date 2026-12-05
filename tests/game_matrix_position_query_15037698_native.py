"""SDK32 C execution, real owned row arrays, separate provider, defined aliases."""
from pathlib import Path
import hashlib,itertools,json,shutil,struct,subprocess,sys,tempfile
from tools.experiments import game_matrix_position_query_15037698_match as p
R,O=p.R,p.O
from tools.experiments import game_matrix_position_query_15037698_match as p
from tools.tests import game_actor_corner_quad_1506e2cc_fp32 as fp
def main():
    fp.O=O/'fp-reference';fp.O.mkdir(exist_ok=True)
    label='selected';source=O/(label+'-source.c')
    suffix='-public'
    a,b=p.function_span(source.read_text(),p.FN);body=source.read_text()[a:b]
    work=O/('native-'+label+suffix);assert not work.exists();work.mkdir()
    for runtime_suffix in ('runtime.c','runtime.h'):(work/('native_'+runtime_suffix)).write_bytes((p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+runtime_suffix)).read_bytes())
    header='''#include "native_runtime.h"
    typedef signed int int32_t; typedef unsigned int uint32_t; typedef unsigned size_t;
    #define NULL ((void *)0)
    #define abort() exit(42)
    static unsigned _mm_getcsr(void){unsigned v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
    static void _mm_setcsr(unsigned v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
    typedef int32_t s32; typedef uint32_t u32; typedef unsigned char u8; typedef float f32;
    typedef struct { f32 (*matrices)[4][4]; u8 retained04[0x328]; } MatrixQueryActorSlot15037698;
    _Static_assert(sizeof(void *)==4,"SDK32 pointer");
    _Static_assert(sizeof(MatrixQueryActorSlot15037698)==0x32C,"actor stride");
    extern MatrixQueryActorSlot15037698 D_800CC4A4[3];
    void func_15038468(f32 *,f32 *,f32,f32,f32,s32);
    s32 func_15037698(s32,s32,s32,f32,f32,f32,f32 *,f32,s32,s32);
    '''
    (work/'interface.h').write_text(header);(work/'candidate.c').write_text('#include "interface.h"\n'+body+'\n')
    rows=[]
    op=lambda fn,a,b,rm:fp.operation(a,b,fn,rm)[0]
    source_values=[fp.bits(float((j%5)-2))for j in range(16)];source_values[12:15]=list(map(fp.bits,(1.,-2.,3.)))
    basis_values=[fp.bits(1. if j in(0,5,10,15)else 0.)for j in range(16)]
    for mode,rm,gate,same,angle,limit,alias in itertools.product(range(4),range(4),range(3),(0,1),(-17.,0.,17.),(0.,17.,18.),range(3)):
        delta=[op(1,fp.bits(v),source_values[12+j],rm)for j,v in enumerate((3.,4.,5.))];basis=source_values if same else basis_values
        vector=[op(0,op(2,basis[4*j+2],delta[2],rm),op(0,op(2,delta[0],basis[4*j],rm),op(2,delta[1],basis[4*j+1],rm),rm),rm)for j in range(3)]
        answer=int(gate==2 or gate==0 and -limit<angle<limit)
        rows.append((mode,rm,gate,same,fp.bits(angle),fp.bits(limit),alias,answer,*vector))
    (work/'cases.h').write_text('static const uint32_t cases[][11]={\n'+',\n'.join('{'+','.join('0x%xU'%v for v in row)+'}'for row in rows)+'\n};\n')
    driver=r'''#include "interface.h"
    #include <stdio.h>
    #include <stdlib.h>
    #include "cases.h"
    MatrixQueryActorSlot15037698 D_800CC4A4[3];
    static float matrices[12][4], result[3];
    static uint32_t expected_vector[3], expected_mode, returned_angle, calls;
    static float f(uint32_t v){float x;memcpy(&x,&v,4);return x;}
    static uint32_t u(float x){uint32_t v;memcpy(&v,&x,4);return v;}
    void func_15038468(float *first,float *second,float x,float y,float z,int32_t mode){
     if(calls++ || u(x)!=expected_vector[0] || u(y)!=expected_vector[1] || u(z)!=expected_vector[2] || (uint32_t)mode!=expected_mode) abort();
     *first=f(returned_angle);*second=17.0f;
    }
    __attribute__((used,externally_visible)) int main(void){
     size_t i,j,k; unsigned saved=_mm_getcsr();
     static const unsigned rounding[4]={0,3,2,1};
     for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++)for(k=0;k<2;k++){
      const uint32_t *c=cases[i]; uint32_t expected[48],expected_result[3]; float *out; int32_t answer;
      for(j=0;j<48;j++) expected[j]=u(matrices[j/4][j%4])=0; /* replaced below */
      for(j=0;j<16;j++){matrices[j/4][j%4]=(float)((int)(j%5)-2);matrices[4+j/4][j%4]=(j==0||j==5||j==10||j==15)?1.0f:0.0f;}
      matrices[3][0]=1.0f;matrices[3][1]=-2.0f;matrices[3][2]=3.0f;
      for(j=0;j<3;j++)result[j]=f(0xA5A5A5A5U);
      memcpy(expected,matrices,sizeof(expected));memcpy(expected_result,result,sizeof(result));
      out=c[6]==0?result:c[6]==1?matrices[0]:matrices[4]+1;
      if(c[2]==0){unsigned block=c[3]?0:1;
       for(j=0;j<3;j++){expected[block*16+4*j+3]=0;expected[4*j+3]=0;}
       expected[block*16+15]=expected[15]=0x3F800000U;
      }
      if(c[7]){const uint32_t xyz[3]={0x40400000U,0x40800000U,0x40A00000U};
       for(j=0;j<3;j++)if(c[6]==0)expected_result[j]=xyz[j];else expected[(c[6]==1?0:17)+j]=xyz[j];
      }
      D_800CC4A4[0].matrices=c[2]==1?0:(float (*)[4][4])matrices;
      expected_mode=c[0];returned_angle=c[4];calls=0;memcpy(expected_vector,c+8,12);
      _mm_setcsr(0x1F80U|(rounding[c[1]]<<13));
      if(k){int32_t (*volatile indirect)(int32_t,int32_t,int32_t,float,float,float,float *,float,int32_t,int32_t)=func_15037698;answer=indirect(0,0,c[3]?0:1,3.0f,4.0f,5.0f,out,f(c[5]),c[2]==2,c[0]);}
      else answer=func_15037698(0,0,c[3]?0:1,3.0f,4.0f,5.0f,out,f(c[5]),c[2]==2,c[0]);
      if(answer!=(int32_t)c[7] || calls!=(c[2]==0) || memcmp(expected,matrices,sizeof(expected)) || memcmp(expected_result,result,sizeof(result))){fprintf(stderr,"case %zu path %zu\n",i,k);abort();}
     }
     _mm_setcsr(saved);printf("%zu\n",sizeof(cases)/sizeof(cases[0])*2);return 0;
    }
    '''
    driver='\n'.join(line[4:] if line.startswith('    ') else line for line in driver.splitlines())+'\n'
    driver=driver.replace('#include <stdio.h>\n#include <stdlib.h>\n','').replace('%zu','%u').replace('for(j=0;j<48;j++) expected[j]=u(matrices[j/4][j%4])=0; /* replaced below */','memset(matrices,0,sizeof(matrices));')
    if True:
        driver=driver.replace('D_800CC4A4[0].matrices','D_800CC4A4[i%3].matrices').replace('indirect(0,0,','indirect(i%3,0,').replace('func_15037698(0,0,','func_15037698(i%3,0,')
        driver=driver.replace('  D_800CC4A4[i%3].matrices=', '  for(j=0;j<3;j++)D_800CC4A4[j].matrices=0;\n  D_800CC4A4[i%3].matrices=')
    (work/'driver.c').write_text(driver)
    profiles=[('O0',['-O0']),('O2',['-O2']),('O3',['-O3']),('LTO',['-O2','-flto'])];reports=[]
    base=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-fno-builtin','-Werror=lto-type-mismatch','-msse2','-mfpmath=sse','-frounding-math','-fno-fast-math','-ffp-contract=off','-fexcess-precision=standard','-fstrict-aliasing','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    temporary=Path(tempfile.mkdtemp(prefix='cbfd-n236-native-'))
    for name,flags in profiles:
        cmd=[*base,*flags,str(work/'candidate.c'),str(work/'driver.c'),str(work/'native_runtime.c'),'-o',str(work/name)]
        q=subprocess.run(cmd,capture_output=True,text=True);(work/(name+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        dst=temporary/name;shutil.copyfile(work/name,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(work/name)
        q=subprocess.run([str(dst)],capture_output=True,text=True);(work/(name+'-run.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and q.stdout.strip()==str(len(rows)*2),(name,q.returncode,q.stdout,q.stderr)
        reports.append(dict(profile=name,command=cmd,executions=len(rows)*2,passed=True))
    report=dict(candidate=label,source_sha256=p.sha(source),cases=len(rows),executions=len(rows)*2*len(profiles),profiles=reports,defined_output_alias_classes=3,SDK32_real_row_array_objects=True,separate_provider_translation_unit=True,strict_aliasing_and_trapping_UBSan=True,source_installed=False,matching_credit=0)
    (O/(label+'-native'+suffix+'.json')).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='profiles'}),flush=True)

if __name__=='__main__':main()
