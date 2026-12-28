from pathlib import Path as P
from build_mac_zig import ROOT, STABLE_NAME, STABLE_DIGEST, VERSION
import hashlib,json,shutil,sys,xml.etree.ElementTree as ET, zipfile,io
stock=P(sys.argv[1])/'payload'
work=P(sys.argv[3])
kit=work/'package'
out=kit/'payload'
sha=lambda b:hashlib.sha256(b).hexdigest()
manifest=json.loads((stock/'manifest.json').read_text())
# Actions test builds omit the run number in the stock manifest.
assert manifest['version']=='2026.12.27-93818d72+CLEAN'
manifest['version']=VERSION+'+RU.26'
# Retain the fixes on main after the Waze branch fork. Zig does not build
# native_service or nbt_wifi. A custom cluster, when present, takes priority.
stable_kit = ROOT/'build'/(STABLE_NAME+'.zip')
if sha(stable_kit.read_bytes()) != STABLE_DIGEST:
    sys.exit('Wrong upstream #174 archive SHA-256')
with zipfile.ZipFile(stable_kit) as z:
    stable = {name:z.read(STABLE_NAME+'/payload/'+name)
              for name in ('slot/native_service','slot/nbt_wifi','slot/nbt_cluster')}
out.mkdir(parents=True,exist_ok=True)
for name in ['nbt_aa_installer.py','test_installer_guard.py']:shutil.copyfile(P('installer')/name,kit/name)
def remote(b):
 assert b[-8:]==b'NBTPACK1'
 n=int(b[-16:-8],16)
 prefix=(programs/'nbt_remote').read_bytes()
 assert prefix[:4]==b'\x7fELF' and b'multimedia-list.off' in prefix
 raw=b[-16-n:-16]
 files={}
 while raw:
    k,l,raw=raw.split(b'\n',2)
    files[k]=raw[:int(l)]
    raw=raw[int(l):]
 assert len(files)==53
 for p in [*sorted(P('src/remote/lang/ru-RU').glob('*.json')),next(P('src/remote/wwwroot/static').glob('menu*.js'))]:
    key=p.relative_to('src/remote').as_posix().encode()
    if p.suffix=='.json':
        assert key not in files
        json.loads(p.read_bytes())
    else:assert key in files
    files[key]=p.read_bytes()
 assert len(files)==61
 data=b''.join(b'%s\n%d\n'%(k,len(v))+v for k,v in files.items())
 return prefix+data+b'%08x'%len(data)+b'NBTPACK1'
programs=P(sys.argv[2])/'programs'
# Custom cluster builds keep the stock fallback shapes. Normal RU.26 builds still use stock.
camera_cluster = (programs/'nbt_cluster').is_file()
if camera_cluster:
 for binary in ['nbt_cluster','nbt_decoder']:
    assert b'/fs/ram3/nbt-aa-camera' in (programs/binary).read_bytes()
for binary in ['nbt_knob','nbt_carplay','nbt_decoder','nbt_remote','libNbtAndroidAutoMain.so']:
 assert b'carplay.mapgestures' in (programs/binary).read_bytes(), binary
changed=[]
for e in manifest['files']:
 name=e['source']
 orig=(stock/name).read_bytes()
 assert sha(orig)==e['sha256'] and len(orig)==e['size']
 data=stable.get(name,orig)
 if (camera_cluster and name=='slot/nbt_cluster') or name in ('slot/nbt_decoder','slot/nbt_carplay','slot/libNbtAndroidAutoMain.so','slot/nbt_knob','slot/oneplus_native'):
    data=(programs/P(name).name).read_bytes()
 elif name=='slot/nbt_notice.font':
    data=P('src/android_auto/decoder/nbt_notice.font').read_bytes()
    assert data[:5]==b'NBTF\x01' and data[7]==161
 elif name=='slot/nbt_remote':data=remote(orig)
 elif name=='slot/NbtAndroidAuto.xml':
    data=(work/'res'/P(name).name).read_bytes()
    a,b=map(ET.fromstring,[orig,data])
    assert b.find('.//pluginApp').get('applicationType')=='Multimedia'
    assert b.find(".//hmiState[@id='9071']/components/button[@id='9079']").get('action')=='704'
    options=b.findall(".//optionComponents/button[@action='704']")
    assert len(options)==1 and options[0].get('id')=='829' and options[0].get('model')=='8142'
    # Match the original selection widgets and the ordered controls on each
    # settings page. RU adds a connection page and two Interaction preferences.
    def list_models(root):
        return sorted((e.get('id'),e.get('modelType')) for e in root.iter('raListModel'))
    # Only the Bluetooth choices have no detail line. Retain all IDs and actions.
    expected_models = list_models(a)
    expected_models[expected_models.index(('4128', 'Choice'))] = ('4128', 'Tick')
    assert list_models(b)==expected_models, 'Unexpected iDrive list model change'
    def settings_pages(root):
        return {page.get('id'):[(e.tag,e.get('id'),e.get('action'),e.get('model'))
                for e in page.findall('components/*') if e.tag!='label']
                for page in root.iter('hmiState')}
    expected,actual=settings_pages(a),settings_pages(b)
    # The upstream #174 change removed this checkbox from Developer Options.
    expected['77'].remove(('checkbox','4530','4531','4532'))
    actual.pop('9071')
    actual['68'].remove(('checkbox','3920','3921','3922'))
    pad=actual['68'].index(('checkbox','908','909','910'))
    assert actual['68'].pop(pad+1)==('checkbox','911','912','913')
    assert b.find(".//raAction[@id='912']") is not None and b.find(".//raBoolModel[@id='913']") is not None
    assert actual==expected, 'iDrive settings controls or order differ from upstream'
    assert b.find(".//hmiState[@id='40']").get('parentId')=='9071'
    assert b.find(".//hmiState[@id='68']/components/checkbox[@id='3920']").get('action')=='3921'
    assert b.find(".//terminalUI[@id='13']").get('parentId')=='9071'
    assert {e.get('action') for e in b.iter('checkbox')}==({e.get('action') for e in a.iter('checkbox')}-{'4531'})|{'3921','912'}
 elif name=='slot/NbtAndroidAuto_ALL_Images.zip':
    data=(work/'res'/P(name).name).read_bytes()
    with zipfile.ZipFile(io.BytesIO(data)) as images:
        assert images.read('55002.png')==P('src/idrive/connection-keys.png').read_bytes()
 elif name=='slot/NbtAndroidAuto_ALL_Texts.zip':
    data=(work/'res'/P(name).name).read_bytes()
    def read(b):
        z=zipfile.ZipFile(io.BytesIO(b))
        return {k:dict(l.split('=',1) for l in z.read(k).decode().splitlines()) for k in z.namelist()}
    a,b=map(read,[orig,data])
    for k in a:
        if k!='ru.txt':assert a[k].items()<=b[k].items(),k
    assert b['ru.txt'].keys()==b['en-US.txt'].keys()
    assert b['ru.txt']['12911']=='Жесты карты на тачпаде (CarPlay, бета)'
    assert b['ru.txt']['8142']=='Настройки CarPlay / Android Auto'
    print('Russian TextDB:',len(b['ru.txt'])-1)
 elif name=='rt/carplay.oem-icon.png':assert orig==P('src/carplay/assets/bmw-carplay.png').read_bytes()
 if data!=orig:changed.append(name)
 e.update(size=len(data),sha256=sha(data))
 (out/name).parent.mkdir(parents=True,exist_ok=True)
 (out/name).write_bytes(data)
assert len(changed)==13 and set(stable).issubset(changed), changed
print('Changed',changed)
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
