"""Verify shipped PNG masters, their dimensions and hashes without external dependencies."""
from pathlib import Path
import hashlib, json, struct, re
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'Documentation/asset_manifest.json').read_text())
listed={x['path'] for x in manifest}
actual={p.relative_to(root).as_posix() for folder in ['Assets','Artwork'] for p in (root/folder).glob('*.png')}
assert listed==actual, (listed^actual)
for entry in manifest:
    p=root/entry['path']; data=p.read_bytes()
    assert data[:8]==b'\x89PNG\r\n\x1a\n',p
    assert list(struct.unpack('>II',data[16:24]))==entry['dimensions'],p
    assert hashlib.sha256(data).hexdigest()==entry['sha256'],p
    assert all(v%2==0 for v in entry['dimensions']),p
cm=(root/'CMakeLists.txt').read_text();editor=(root/'Source/PluginEditor.cpp').read_text()
embedded=set(re.findall(r'Assets/(\w+)\.png',cm))
refs=set(re.findall(r'\b(\w+)_png\s*,',editor))
assert embedded==refs,(embedded,refs)
assert all('Assets/'+s+'.png' in listed for s in embedded)
for f in ['.github/workflows/build.yml','Documentation/Assembled_Preview.jpg','Documentation/layout.json','Source/PluginProcessor.cpp','Source/PluginEditor.cpp','Source/TapeEngine.h','Tests/TapeTests.cpp','README.md']:
    assert (root/f).is_file(),f
print(f'PASS: {len(manifest)} PNGs, {len(embedded)} embedded runtime references, required project files.')
