#!/usr/bin/env python3
"""Build a public upload; --ready additionally requires completed review evidence."""
import argparse
import json
import re
import struct
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFESTS = ROOT / 'chatgpt'
SKILLS = ROOT / 'claude'


def arcname(file):
    """Path inside the ZIP: chatgpt/ and claude/ both map to the package root."""
    for base in (MANIFESTS, SKILLS):
        if file.resolve().is_relative_to(base.resolve()):
            return file.relative_to(base).as_posix()
    raise ValueError(f'Unexpected file {file}')


def require(condition, message):
    if not condition:
        raise ValueError(message)


BARRED_IN_LISTING = re.compile(r'\b(best|cheapest|official|#1|free trial|discount|endorsed|MCP|plugin by|playdates?|kids?|child(ren)?)\b', re.IGNORECASE)


def contrast(color, background):
    """WCAG contrast ratio of two #RRGGBB colours."""
    def luminance(value):
        parts = [int(value[i:i+2],16)/255 for i in (1,3,5)]
        r,g,b = [c/12.92 if c <= 0.03928 else ((c+0.055)/1.055)**2.4 for c in parts]
        return 0.2126*r + 0.7152*g + 0.0722*b
    light, dark = sorted([luminance(color), luminance(background)], reverse=True)
    return (light+0.05)/(dark+0.05)


def package(ready=False):
    manifest = json.loads((MANIFESTS / 'plugin.json').read_text())
    mcp = json.loads((MANIFESTS / 'mcp.json').read_text())
    ext = manifest['extensions']['com.openai']
    interface = ext['interface']
    require(manifest['$schema'] == 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json', 'Manifest schema')
    require(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', manifest['name']) and len(manifest['name']) <= 64, 'Package name')
    require(re.fullmatch(r'\d+\.\d+\.\d+', manifest['version']), 'Version')
    require(not (ROOT / '.app.json').exists(), 'Public upload cannot include .app.json')
    for config in [manifest, ext]:
        require(not config.get('apps') and not config.get('hooks'), 'Public upload cannot declare apps or hooks')
    require(not (ROOT / '.codex-plugin').exists(), 'Use the portable manifest only')
    for field, limit in [('displayName',30), ('shortDescription',30), ('longDescription',4000), ('developerName',80)]:
        require(isinstance(interface.get(field),str) and 0 < len(interface[field]) <= limit, field)
    require(interface['category'] == 'Communication', 'Category')
    for field in ['websiteURL','supportURL','privacyPolicyURL','termsOfServiceURL']:
        require(interface.get(field,'').startswith('https://'), field)
        require(len(interface[field]) <= 1024 and '@' not in interface[field], field)
    require(len(manifest['description']) <= 4000 and len(manifest.get('keywords',[])) <= 25, 'Description or keywords')
    require(len(interface['capabilities']) <= 20, 'Capabilities')
    for field, background in [('brandColor','#FFFFFF'), ('brandColorDark','#212121')]:
        require(contrast(interface[field], background) >= 2, field)
    # Guidelines 1.3 and 3.2: no promotion or endorsement in the listing, and nothing aimed at children.
    listing = ' '.join([manifest['description'], interface['displayName'], interface['shortDescription'], interface['longDescription'], *manifest.get('keywords',[])])
    require(not BARRED_IN_LISTING.search(listing), 'Listing wording')
    # Reviewer sign-in goes in the dashboard form, never in the public ZIP.
    review = json.dumps(ext['review'])
    require(not re.search(r'test_credentials|reviewer_instructions|[\w.+-]+@[\w-]+\.\w+', review), 'Reviewer access in the ZIP')
    require(bool(ext['publication'].get('release_notes','').strip()), 'Release notes')
    prompts = interface['defaultPrompt']
    require(len(set(prompts)) == len(prompts) and not any('@' in s for s in prompts), 'Starter prompts')
    require(isinstance(prompts,list) and 1 <= len(prompts) <= 3 and all(0 < len(s) <= 128 for s in prompts), 'Starter prompts')
    require(mcp['$schema'] == 'https://agent-plugins.org/schemas/1.0.0/mcp.schema.json', 'MCP schema')
    require(set(mcp['mcpServers']) == {'onionloop'}, 'MCP server inventory')
    server = mcp['mcpServers']['onionloop']
    require(server['type'] == 'streamable-http' and server['url'] == 'https://mcp.onionloop.com/mcp', 'MCP transport')
    require(not server.get('headers'), 'Do not package credentials')
    auth = server['extensions']['com.openai']['auth']
    # OpenAI wants the OAuth addresses in the ZIP even though the server publishes them (deploy/submission, mcp.json).
    require(auth == {
        'type':'mixed','client':{'mode':'dcr'},'baseScopes':['onionloop'],
        'authorizationUrl':'https://mcp.onionloop.com/oauth/authorize',
        'tokenUrl':'https://mcp.onionloop.com/oauth/token',
        'registrationUrl':'https://mcp.onionloop.com/oauth/register',
    }, 'MCP authentication')
    cases = ext['review']['test_cases']
    require(len(cases['positive']) == 5 and len(cases['negative']) == 3, 'Review case counts')
    for kind, rows in cases.items():
        fields = ['description','prompt'] + (['tools_triggered','expected_behavior'] if kind == 'positive' else [])
        for row in rows:
            require(all(isinstance(row.get(f),str) and row[f].strip() for f in fields), 'Review case fields')
    files = [MANIFESTS/'plugin.json', MANIFESTS/'mcp.json']
    for field in ['logo','composerIcon']:
        relative = interface[field]
        require(relative.startswith('./assets/') and '..' not in Path(relative).parts, 'Icon path')
        asset = MANIFESTS / relative
        data = asset.read_bytes()
        require(data[:8] == b'\x89PNG\r\n\x1a\n' and len(data) <= 5*1024*1024, 'PNG icon')
        w,h = struct.unpack('>II', data[16:24])
        require(w == h and 48 <= w <= 4096, 'Icon dimensions')
        files.append(asset)
    skills = sorted(SKILLS.glob('skills/*/SKILL.md'))
    require(bool(skills), 'Missing skills')
    for skill in skills:
        text = skill.read_text()
        require(text.startswith('---\n'), 'Frontmatter')
        header = text.split('---',2)[1]
        try:
            import yaml
            parsed = yaml.safe_load(header)
        except ModuleNotFoundError:
            result = subprocess.run(['ruby','-ryaml','-rjson','-e','puts JSON.generate(YAML.safe_load(STDIN.read))'],input=header,text=True,capture_output=True,check=True)
            parsed = json.loads(result.stdout)
        require(parsed['name'] == skill.parent.name and bool(parsed['description']), 'Skill metadata')
        files.append(skill)
    files = sorted(set(files))
    require(all(not f.is_symlink() and f.resolve().is_relative_to(ROOT.resolve()) for f in files), 'Unsafe path')
    # Kept out of Git, so a fresh checkout such as CI has none: that is a gap, not an error.
    readiness = ROOT/'review/readiness.json'
    evidence = json.loads(readiness.read_text()) if readiness.exists() else {'review/readiness.json': False}
    gaps = [key for key,value in evidence.items() if value is not True]
    if not ext['review'].get('demo_recording_url'):
        gaps.append('demo_recording_url')
    if ready:
        require(not gaps, 'Submission not ready: '+', '.join(gaps))
    target = ROOT.parent/'build/plugins'/f"onionloop-public-{manifest['version']}.zip"
    target.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as archive:
        for file in files:
            info = zipfile.ZipInfo('onionloop/'+arcname(file),(2026,1,1,0,0,0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info,file.read_bytes())
    with zipfile.ZipFile(target) as archive:
        require(archive.testzip() is None, 'Corrupt archive')
        require(set(archive.namelist()) == {'onionloop/'+arcname(f) for f in files}, 'Archive inventory')
        for file in files:
            require(archive.read('onionloop/'+arcname(file)) == file.read_bytes(), 'Archive content mismatch')
    print(f'Package validation passed: {target}')
    if gaps:
        print('NOT submission-ready: '+', '.join(gaps))
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ready',action='store_true')
    args = parser.parse_args()
    try:
        package(args.ready)
    except (ValueError,KeyError) as error:
        parser.exit(1,str(error)+'\n')
