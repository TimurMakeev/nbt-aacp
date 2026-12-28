from pathlib import Path
import sys
import zipfile

# Preserve version-specific VM strings, including its legacy checkboxes.
archive = "NbtAndroidAuto_ALL_Texts.zip"
base = Path(sys.argv[1]) / "work/ruplug" / archive
with zipfile.ZipFile(base) as old, zipfile.ZipFile(Path("resources") / archive) as current, zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as out:
    for name in old.namelist():
        changed = (b"236=", b"237=", b"257=", b"8143=", b"8144=")
        lines = [line for line in old.read(name).splitlines() if not line.startswith(changed + (b"8139=",))]
        replacements = [line for line in current.read(name).splitlines() if line.startswith(changed)]
        assert len(replacements) == len(changed)
        header, *body = lines
        body = sorted(body + replacements, key=lambda line: int(line.split(b"=", 1)[0]))
        out.writestr(name, b"\n".join([header] + body) + b"\n")

s=Path('package-ru.py').read_text().replace('1.4.5','1.5.9').replace("CFBundleVersion='10'","CFBundleVersion='20'").replace('.ru.align','.ru.phone.animation')
s=s.replace("if name in (", "if name in ('"+archive+"',", 1)
s=s.replace("plist=app/",'''(res/'console_runtime.py').write_bytes(Path("runtime.py").read_bytes())
setup.write_text(setup.read_text().replace(" >/var/hmi-bridge.log 2>&1 &", " 3>&1 >/var/hmi-bridge.log 2>&1 &"))
plist=app/''')
Path('assemble.py').write_text(s)
