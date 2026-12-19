import shutil
from pathlib import Path
from urllib.parse import quote

NAMES = {
 'logos-dual-deterministic-kernel': 'Deterministic Kernel',
 'sdhm-cfa-u2-integrated-architecture': 'SDHM & CFA-U2',
 'shadow-core-specification': 'Shadow Core',
 'logos-shield-specification': 'Logos Shield',
 'logos-dual-portfolio-licensing': 'Portfolio & B2B Licensing',
 'axial-logos-omega-executive-summary': 'Executive Summary',
 'cfa-logos-dual-engine': 'CFA Engine',
 'logos-endro-scan': 'ENDRO-SCAN',
 'v16-cyber-architecture': 'V16-CYBER',
 'macro-grid-distributed': 'Macro-Grid',
 'logos-dual-sovereign-architecture': 'Sovereign Architecture',
 'geometric-principle-quantum-architecture': 'Geometric Principle',
 'aero-axial-logos-aerospace': 'AERO',
 'punishment-of-forgetting-x-giroscopic': 'X12 - Punishment of Forgetting',
 'q-resonance-logos-dual': 'Q-Resonance',
}
BANNER = 'https://raw.githubusercontent.com/cronosrescris-ui/cronosrescris-ui/main/banner.svg'
COVER = 'https://raw.githubusercontent.com/cronosrescris-ui/cronosrescris-ui/main/1000021330_2_56fu.jpg'

for theme in sorted(Path('themes').iterdir()):
    if not theme.is_dir():
        continue
    # Remove folder-in-folder nesting: single inner folder and nothing else
    while True:
        entries = [p for p in theme.iterdir() if p.name != '__pycache__']
        if len(entries) == 1 and entries[0].is_dir():
            inner = entries[0]
            for child in list(inner.iterdir()):
                dest = theme / child.name
                if dest.exists():
                    if dest.is_dir():
                        shutil.copytree(child, dest, dirs_exist_ok=True)
                        shutil.rmtree(child)
                    else:
                        child.replace(dest)
                else:
                    child.rename(dest)
            inner.rmdir()
        else:
            break
    # Clean caches
    for cache in theme.rglob('__pycache__'):
        shutil.rmtree(cache, ignore_errors=True)
    name = NAMES.get(theme.name, theme.name)
    files = sorted(p for p in theme.rglob('*') if p.is_file() and p.name != 'README.md')
    docs = [p for p in files if p.suffix.lower() in ('.docx', '.pdf', '.md', '.txt')]
    code = [p for p in files if p.suffix.lower() in ('.py', '.html', '.js', '.json')]
    def links(items):
        return '\n'.join(f"- [{p.relative_to(theme)}](./{quote(str(p.relative_to(theme)))})" for p in items) or '- (vezi fisierele de mai sus)'
    old = ''
    readme = theme / 'README.md'
    if readme.exists():
        old = readme.read_text(encoding='utf-8', errors='ignore')
        if 'CELE 15' in old or BANNER in old:
            old = ''
    header = f"""<p align=\"center\"><img src=\"{COVER}\" alt=\"Cristian Popescu Logos Dual\" width=\"100%\"></p>

<p align=\"center\"><img src=\"{BANNER}\" alt=\"Cer negru instelat, planeta, triunghi de lumina\" width=\"100%\"></p>

# ✨ {name} — Logos Dual

## 📄 Documentul temei

{links(docs)}

## 💻 Codul temei

{links(code)}

## ✍️ Signatures

- **Architecture:** Cristian Popescu
- **Code:** Nova Meta AI assistant

[⬅️ Toate cele 15 teme](https://github.com/cronosrescris-ui/LOGOS-DUAL-THEMES)

---

"""
    readme.write_text(header + old, encoding='utf-8')
    print(theme.name, len(files), 'files')
print('OK flattened')
