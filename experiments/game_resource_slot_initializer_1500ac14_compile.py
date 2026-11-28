"""Actual raw recipe helper; no exploratory side effects."""
from pathlib import Path
import json,shlex,subprocess,sys
from tools.experiments import game_resource_slot_initializer_1500ac14_packet as target_packet
R=target_packet.ROOT;O=target_packet.OUT;B=O/"baseline";C=R/"conker";overlay=O/"typed-include"
def compile_actual(owner,text,label,shadow_headers,extra_flags=()):
 if '--report-existing'in sys.argv:
  assert (O/(label+'.c')).read_text()==text
  ran=json.loads((O/(label+'-commands.json')).read_bytes())
  cc=next(a for a in ran if a[0]=='../ido/ido5.3_recomp/cc')
  output=C/cc[cc.index('-o')+1];assert output.is_file()
  return output
 src=O/(label+'.c');src.write_text(text);shadow=O/(label+'-make');target=shadow/('src/'+owner+'.c.o');target.parent.mkdir(parents=True,exist_ok=True)
 p=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+shadow.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert p.returncode==0,p.stderr
 commands=[shlex.split(line)for line in p.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')]
 cc=[args for args in commands if args[0]=='../ido/ido5.3_recomp/cc'];assert len(cc)==1,(owner,p.stdout)
 ran=[];diagnostics=[];compiled=False
 for original in commands:
  if compiled and '--post-process'not in original:break
  args=[src.relative_to(C).as_posix()if a=='src/'+owner+'.c'else str(target_packet.TOOLROOT/a.removeprefix("../tools/"))if a.startswith("../tools/")else a for a in original]
  if args[0]=='../ido/ido5.3_recomp/cc':
   if shadow_headers:args[1:1]=['-I',overlay.relative_to(C).as_posix()]
   args[args.index('-mips2'):args.index('-mips2')]=list(extra_flags)
   compiled=True
   compiled_object=C/args[args.index('-o')+1]
  if '>'in args:
   i=args.index('>');dest=C/args[i+1];assert i+2==len(args)
   with dest.open('w')as output:q=subprocess.run(args[:i],cwd=C,stdout=output,stderr=subprocess.PIPE,text=True)
   diagnostic=q.stderr
  else:
   q=subprocess.run(args,cwd=C,capture_output=True,text=True);diagnostic=q.stdout+q.stderr
  diagnostics.append(diagnostic);ran.append(args);assert q.returncode==0,(args,diagnostic)
 assert compiled and len(ran)==(3 if '#pragma GLOBAL_ASM'in text else 1)
 (O/(label+'-diagnostics.txt')).write_text(''.join(diagnostics));(O/(label+'-commands.json')).write_text(json.dumps(ran,indent=2)+'\n')
 assert compiled_object.is_file()
 return compiled_object
