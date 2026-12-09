"""Normally completed native negatives for width, live reads and call words."""
from tools.tests.game_dual_height_effect_151d69b4_match_native import *


def main():
    dest=O/'semantic-controls-v14.json';folder=O/'controls-v14';assert not dest.exists() and not folder.exists();folder.mkdir()
    original=(O/'native-v13/root.c').read_text();variants={}
    variants['unsigned-position']=original.replace('source->position[0]','(u16)source->position[0]')
    marker='    /* The first emitter may change the source position before this reread. */'
    before,after=original.split(marker)
    variants['cached-position']=before+marker+after.replace('source->position[0]','localized.settings.position[0]').replace('source->position[1]','localized.settings.position[1]').replace('source->position[2]','localized.settings.position[2]')
    variants['localized-mode']=original.replace('localized.settings.modeBase = 155;','localized.settings.modeBase = 154;')
    variants['localized-chance']=original.replace('localized.settings.opaqueChance = D_800AB26C;','localized.settings.opaqueChance = D_800AB25C;')
    variants['band-channel']=original.replace('(s32)&height, 255, 1);\n}', '(s32)&height, 254, 1);\n}')
    variants['band-angular-range']=original.replace('band.angles.firstRange = 255;','band.angles.firstRange = 254;')
    variants['band-extra']=original.replace('(s32)&height, 255, 1);\n}', '(s32)&height, 255, 0);\n}')
    variants['band-count']=original.replace('band.settings.countBase = 15;','band.settings.countBase = 14;')
    controls=[]
    for label,text in variants.items():
        assert text!=original
        source=folder/(label+'.c');source.write_text(text);exe=folder/label
        command=native_command('-O2')+['-flto','-fstrict-aliasing','-I',str(O/'native-v13'),str(source),str(O/'native-v13/height.c'),str(O/'native-v13/driver.c'),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True);(folder/(label+'-compile.log')).write_bytes(q.stdout+q.stderr)
        assert q.returncode==0,q.stderr.decode()
        run=subprocess.run([str(exe)],cwd=R,capture_output=True)
        assert run.returncode>0 and not run.stderr,(label,run.returncode,run.stderr)
        controls.append(dict(label=label,normal_exit=run.returncode,source_SHA256=sha(source),executable_SHA256=sha(exe)))
    report=dict(passed=True,normally_completed_controls=controls,count=len(controls),
                each_rejected_by_independently_guest_checked_native_reference=True,
                compile_and_signal_failures_not_counted=True,candidate_unchanged=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)


if __name__=='__main__':main()
