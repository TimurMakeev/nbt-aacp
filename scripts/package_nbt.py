from pathlib import Path as P
from build_mac_zig import VERSION
import hashlib,json,shutil,sys,xml.etree.ElementTree as ET, zipfile,io
stock=P(sys.argv[1])/'payload'
work=P(sys.argv[3])
kit=work/'package'
out=kit/'payload'
sha=lambda b:hashlib.sha256(b).hexdigest()
manifest=json.loads((stock/'manifest.json').read_text())
# Actions test builds omit the run number in the stock manifest.
assert manifest['version']=='2026.12.31-409113f3+CLEAN'
manifest['version']=VERSION
out.mkdir(parents=True,exist_ok=True)
for name in ['nbt_aa_installer.py','nbt_ssh_unlock.py','NOTICE.md','test_installer_guard.py']:shutil.copyfile(P('installer')/name,kit/name)
def remote(b):
 assert b[-8:]==b'NBTPACK1'
 n=int(b[-16:-8],16)
 prefix=(programs/'nbt_remote').read_bytes()
 assert prefix[:4]==b'\x7fELF' and b'multimedia-list.on' in prefix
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
# Custom cluster builds keep the stock fallback shapes. Standard builds still use stock.
camera_cluster = (programs/'nbt_cluster').is_file()
if camera_cluster:
 for binary in ['nbt_cluster','nbt_decoder']:
    assert b'/fs/ram3/nbt-aa-camera' in (programs/binary).read_bytes()
for binary in ('nbt_knob','nbt_carplay','nbt_remote','libNbtAndroidAutoMain.so','native_service'):
 assert b'touch-cursor' in (programs/binary).read_bytes(), binary
for binary in ('nbt_knob','nbt_carplay','nbt_decoder'):
 assert b'carplay.mapgestures' not in (programs/binary).read_bytes(), binary
for binary in ('nbt_knob','nbt_decoder'):
 assert b'/nbt-aa-cursor' in (programs/binary).read_bytes(), binary
assert b'NBT_PAD_ABSOLUTE' in (programs/'oneplus_native').read_bytes()
service=(programs/'native_service').read_bytes()
assert service.startswith(b'\x7fELF') and b' usb -vvv -b %d -d %d\0' in service
# Ensure both the UI and AirPlay negotiation were built with the optional codec.
for binary in ('nbt_carplay', 'nbt_remote', 'libNbtAndroidAutoMain.so'):
 assert b'carplay.alac' in (programs/binary).read_bytes(), binary
carplay=(programs/'nbt_carplay').read_bytes()
assert b'Apple Lossless' in carplay and b'nbt-cp-queue' in carplay
changed=[]
for e in manifest['files']:
 name=e['source']
 orig=(stock/name).read_bytes()
 assert sha(orig)==e['sha256'] and len(orig)==e['size']
 data=orig
 if name=='slot/native_service':data=service
 elif (camera_cluster and name=='slot/nbt_cluster') or name in ('slot/nbt_decoder','slot/nbt_carplay','slot/libNbtAndroidAutoMain.so','slot/nbt_knob','slot/oneplus_native'):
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
    # settings page. RU adds a connection page and four Interaction preferences.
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
    actual.pop('9071')
    assert actual['67'].pop(actual['67'].index(('list','4060','4062','4061'))+1)==('checkbox','3930','3931','3932')
    assert b.find(".//raAction[@id='3931']") is not None and b.find(".//raBoolModel[@id='3932']") is not None
    actual['68'].remove(('checkbox','3920','3921','3922'))
    pad=actual['68'].index(('checkbox','908','909','910'))
    for control in [('checkbox','3401','3402','3403'),('gauge','3404','3405','3407'),('checkbox','3408','3409','3410')]:
        assert actual['68'].pop(pad+1)==control
        assert b.find(f".//raAction[@id='{control[2]}']") is not None
        kind = 'raGaugeModel' if control[0]=='gauge' else 'raBoolModel'
        assert b.find(f".//{kind}[@id='{control[3]}']") is not None
    assert actual==expected, 'iDrive settings controls or order differ from upstream'
    assert b.find(".//hmiState[@id='40']").get('parentId')=='9071'
    assert b.find(".//hmiState[@id='68']/components/checkbox[@id='3920']").get('action')=='3921'
    assert b.find(".//terminalUI[@id='13']").get('parentId')=='9071'
    assert {e.get('action') for e in b.iter('checkbox')}=={e.get('action') for e in a.iter('checkbox')}|{'3921','3931','3402','3409'}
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
    assert b['ru.txt']['7930']=='ALAC по Wi-Fi (CarPlay, бета)'
    for key in ('15401', '15408', *map(str, range(341,352))):
        assert b['ru.txt'][key] and b['ru.txt'][key] != b['en-US.txt'][key]
    assert b['ru.txt']['8142']=='Настройки CarPlay / Android Auto'
    print('Russian TextDB:',len(b['ru.txt'])-1)
 elif name=='rt/carplay.oem-icon.png':assert orig==P('src/carplay/assets/bmw-carplay.png').read_bytes()
 if data!=orig:changed.append(name)
 e.update(size=len(data),sha256=sha(data))
 (out/name).parent.mkdir(parents=True,exist_ok=True)
 (out/name).write_bytes(data)
expected_changes = {'slot/'+n for n in ('native_service','nbt_decoder','nbt_carplay','libNbtAndroidAutoMain.so','nbt_knob',
    'oneplus_native','nbt_notice.font','nbt_remote','NbtAndroidAuto.xml','NbtAndroidAuto_ALL_Images.zip','NbtAndroidAuto_ALL_Texts.zip')}
if camera_cluster:expected_changes.add('slot/nbt_cluster')
assert set(changed)==expected_changes, changed
print('Changed',changed)
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
