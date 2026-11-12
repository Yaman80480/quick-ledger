#!/usr/bin/env python3
"""Apply the UI-only Studio 252 redesign to an extracted v2.51.1 project.

This script deliberately does not read, write, clear or migrate local records.
The patches touch only HTML/CSS/JS presentation and build/version metadata.
"""
from pathlib import Path
import sys, shutil
project=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
asset=project/'app/src/main/assets'
source=Path(__file__).resolve().parent.parent/'studio252'
for file in ['studio-252.css','studio-252.js']:
    shutil.copyfile(source/file,asset/file)
home=(source/'studio-home.fragment.html').read_text()
p=asset/'index.html'; s=p.read_text()
a='      <section class="view active" id="view-dashboard">'
b='      <section class="view" id="view-quick">'
if s.count(a)!=1 or s.count(b)!=1:raise RuntimeError('Unknown dashboard DOM structure')
s=s[:s.index(a)]+home+s[s.index(b):]
if 'studio-252.css' not in s:
    needle='<link rel="stylesheet" href="premium-ui.css?v=2.51.1" />'
    if needle not in s:raise RuntimeError('Premium CSS reference missing')
    s=s.replace(needle,needle+'\n  <link rel="stylesheet" href="studio-252.css?v=2.52.0" />')
if 'studio-252.js' not in s:
    needle='<script src="premium-ui.js?v=2.51.1"></script>'
    if needle not in s:raise RuntimeError('Premium JS reference missing')
    s=s.replace(needle,needle+'\n  <script src="studio-252.js?v=2.52.0"></script>')
s=s.replace('UI Pro v2.51.1','STUDIO v2.52.0')
p.write_text(s)
for name in [
  'app/src/main/assets/index.html',
  'app/src/main/assets/main.js',
  'app/src/main/assets/main.legacy.js',
  'app/src/main/assets/compat-loader.js',
  'app/src/main/assets/ledger-safety-core.js',
  'app/src/main/assets/premium-ui.css',
  'app/src/main/assets/premium-ui.js',
  'app/src/main/assets/animations.css',
  'app/src/main/assets/animations.js',
  'app/src/main/assets/service-worker.js',
  'app/src/main/assets/manifest.webmanifest',
  'app/src/main/java/com/yamangsm/qledger/app/MainActivity.java',
  'app/build.gradle.kts',
  'package.json', 'package-lock.json']:
    f=project/name
    if not f.exists():continue
    t=f.read_text().replace('2.51.1','2.52.0')
    if name.endswith('build.gradle.kts'):t=t.replace('versionCode = 25101','versionCode = 25200')
    if name.endswith('service-worker.js'):
        t=t.replace('quick-ledger-v2-51-1-premium-ui','quick-ledger-v2-52-0-studio')
        t=t.replace('"./premium-ui.css",','"./premium-ui.css", "./studio-252.css", "./studio-252.js",')
    f.write_text(t)
for test in ['v2_52_0_studio_ui_test.js','v2_52_0_safety_regression.js']:
    shutil.copyfile(source/test,project/'tests'/test)
print('Studio 252 UI patch completed. Ledger persistence and cloud logic untouched.')