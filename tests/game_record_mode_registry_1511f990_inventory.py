"""Independent original object, literal binding inventory and loop-boundary liveness."""
from tools.experiments.game_record_mode_registry_1511f990_match import *
from tools.tests.game_record_mode_registry_1511f990_static import CFG
def main():
    src=O/'original-qualified-v58.s';obj=O/'original-qualified-v58.o';assert not src.exists() and not obj.exists()
    src.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.text\n.type '+FN+', @function\n'+(O/'original-target.s').read_text()+'.size '+FN+', .-'+FN+'\n')
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True);(O/'original-qualified-v58-as.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    report=json.loads((O/'candidate-v55-cached-count-compound-flags-report.json').read_bytes());row={}
    for name,file in(('original',obj),('raw',R/report['raw_object'])):
        b,r=payload(file,FN);words=tuple(bound_blob(b,r,SYMBOLS));cfg=CFG(words,ENTRY);live,passes=cfg.liveness({});back=[i for i,w in enumerate(words)if w>>26 in(1,4,5,6,7,20,21,22,23)and ((w&65535)^32768)-32768<0]
        boundaries={}
        for j,i in enumerate(back):
            head=i+1+(((words[i]&65535)^32768)-32768)
            boundaries[str(j)]=dict(head=head,backedge=i,after=i+2,head_live=sorted(live[('i',head)]),after_live=sorted(live[('i',i+2)]))
        row[name]=dict(words=len(words),bindings={str(k):v for k,v in r.items()},loops=boundaries,tail=155,tail_live=sorted(live[('i',155)]),liveness_passes=passes)
        if name=='original':assert struct.pack('>162I',*words)==(O/'original-target.bin').read_bytes()
    (O/'phase-inventory-v58.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
