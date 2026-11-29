"""Write the shared site header + footer into every page (static site, no build step).

Usage (from the repo root):  python3 tools/site_chrome.py
Edit LINKS / header() / footer() here, never the generated blocks in the HTML files.
Run it again after changing styles.css, app.js or generator.js to refresh the ?v= cache-busting hashes.
"""
import hashlib, re, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
PAGES = {
    "index.html": ("", "viewer"),
    "datenschutz.html": ("", None),
    "wissen/index.html": ("../", "wissen"),
    "wissen/was-ist-gdt.html": ("../", "was-ist-gdt"),
    "wissen/anbindung.html": ("../", "anbindung"),
    "wissen/tutorial.html": ("../", "tutorial"),
    "wissen/tool.html": ("../", "tool"),
    "wissen/feldkennungen.html": ("../", "feldkennungen"),
    "wissen/beispieldateien.html": ("../", "beispieldateien"),
    "wissen/fehler.html": ("../", "fehler"),
    "wissen/lokale-verarbeitung.html": ("../", "lokal"),
    # Served by GitHub Pages for any unknown path, so it needs absolute links
    "404.html": ("/gdt-viewer/", None),
}
# Main navigation, ordered by what people look for most; Tutorial and Tool-Hilfe are in the footer
LINKS = [
    ("viewer", "", "Viewer"),
    ("wissen", "wissen/", "Wissen"),
    ("was-ist-gdt", "wissen/was-ist-gdt.html", "Was ist GDT?"),
    ("feldkennungen", "wissen/feldkennungen.html", "Feldkennungen"),
    ("beispieldateien", "wissen/beispieldateien.html", "Beispieldateien"),
    ("fehler", "wissen/fehler.html", "Fehler beheben"),
    ("anbindung", "wissen/anbindung.html", "Anbindung"),
]

# Visible breadcrumb label per page – keep in sync with LD[...]["crumb"] in tools/site_meta.py
CRUMBS = {
    "wissen": "Wissen",
    "was-ist-gdt": "Was ist GDT?",
    "anbindung": "Anbindung",
    "tutorial": "Tutorial",
    "tool": "Tool-Hilfe",
    "feldkennungen": "Feldkennungen",
    "beispieldateien": "Beispieldateien",
    "fehler": "Fehler beheben",
    "lokal": "Lokale Verarbeitung",
}

CUR = ' aria-current="page"'

# Content Security Policy for every page. It makes "nothing leaves the browser" a rule the browser
# enforces, not just a promise of our code: scripts, styles and data requests may only come from
# this site, forms cannot be sent anywhere, and no third-party code can load. Inline scripts are
# not allowed either, which is why the nav helper lives in nav.js.
CSP = "; ".join([
    "default-src 'none'",
    "script-src 'self'",
    "style-src 'self'",
    "img-src 'self' data:",
    "connect-src 'self'",
    "manifest-src 'self'",
    "form-action 'none'",
    "base-uri 'none'",
    "object-src 'none'",
])
CSP_META = f'<meta http-equiv="Content-Security-Policy" content="{CSP}" />'

# Cache busting: references to these files get ?v=<content hash>, so browsers fetch a
# new copy exactly when the file changed (GitHub Pages caches assets for 10 minutes)
VERSIONED = ["styles.css", "app.js", "generator.js", "gdt-core.js", "gdt-spec.js", "nav.js"]
ASSET_VERSION = {
    name: hashlib.sha1((root / name).read_bytes()).hexdigest()[:8] for name in VERSIONED
}
ASSET_REF = re.compile(r'((?:href|src)="[^"]*?)(' + "|".join(map(re.escape, VERSIONED)) + r')(?:\?v=[0-9a-f]+)?"')


def href(prefix, target):
    # Pages inside wissen/ link to their siblings directly instead of via ../wissen/
    if prefix == "../" and target.startswith("wissen/"):
        return target[len("wissen/"):] or "./"
    return (prefix + target) or "./"

def header(prefix, current):
    links = "\n".join(
        f'        <a href="{href(prefix, t)}"{CUR if k == current else ""}>{label}</a>'
        for k, t, label in LINKS
    )
    return f'''<!-- site-header:start -->
  <a class="skip-link" href="#main">Zum Inhalt springen</a>
  <header class="site-header">
    <div class="site-header-inner">
      <a class="site-brand" href="{href(prefix, "")}">
        <span class="site-brand-mark" aria-hidden="true">GDT</span>
        <span class="site-brand-name">GDT Viewer</span>
      </a>
      <nav class="site-nav" aria-label="Hauptnavigation">
{links}
      </nav>
    </div>
  </header>
  <div class="privacy-strip">
    <p class="privacy-strip-inner">
      <svg class="privacy-strip-icon" aria-hidden="true" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>
      <span><a href="{href(prefix, "wissen/lokale-verarbeitung.html")}"><strong>100 % lokal:</strong> Dateien verlassen Ihren Browser nicht</a></span>
      <span class="privacy-strip-sep" aria-hidden="true">·</span>
      <span>Zum Testen bitte nur fiktive Daten – <a href="{href(prefix, "wissen/lokale-verarbeitung.html")}#keine-echtdaten">keine echten Patientendaten</a></span>
    </p>
  </div>
  <script src="{href(prefix, "nav.js")}"></script>
  <!-- site-header:end -->'''

def breadcrumb(prefix, current):
    items = [f'<li><a href="{href(prefix, "")}">GDT Viewer</a></li>']
    if current != "wissen":
        items.append(f'<li><a href="{href(prefix, "wissen/")}">Wissen</a></li>')
    items.append(f'<li><span aria-current="page">{CRUMBS[current]}</span></li>')
    lines = "\n".join("          " + i for i in items)
    return f'''<!-- breadcrumb:start -->
      <nav class="breadcrumb" aria-label="Brotkrumen">
        <ol>
{lines}
        </ol>
      </nav>
      <!-- breadcrumb:end -->'''


def footer(prefix):
    p = prefix
    return f'''<!-- site-footer:start -->
    <footer class="site-footer">
      <div class="site-footer-grid">
        <div>
          <h2>Tool</h2>
          <ul>
            <li><a href="{href(p, "")}">GDT Viewer</a></li>
            <li><a href="{href(p, "wissen/tool.html")}">Tool-Hilfe</a></li>
            <li><a href="https://github.com/freimoser/gdt-viewer">GitHub Repository</a></li>
          </ul>
        </div>
        <div>
          <h2>Wissen</h2>
          <ul>
            <li><a href="{href(p, "wissen/")}">Übersicht</a></li>
            <li><a href="{href(p, "wissen/was-ist-gdt.html")}">Was ist GDT?</a></li>
            <li><a href="{href(p, "wissen/feldkennungen.html")}">GDT-Feldkennungen</a></li>
            <li><a href="{href(p, "wissen/beispieldateien.html")}">GDT-Beispieldateien</a></li>
            <li><a href="{href(p, "wissen/fehler.html")}">GDT-Fehler beheben</a></li>
            <li><a href="{href(p, "wissen/anbindung.html")}">GDT-Anbindung</a></li>
            <li><a href="{href(p, "wissen/tutorial.html")}">Tutorial für Anfänger</a></li>
          </ul>
        </div>
        <div>
          <h2>Weitere xDT-Formate</h2>
          <ul>
            <li><a href="https://freimoser.github.io/ldt-bdt-viewer/">LDT &amp; BDT Viewer: Laborbefunde und Praxisdaten</a></li>
            <li><a href="https://freimoser.github.io/ldt-bdt-viewer/was-ist-ldt/">Was ist LDT?</a></li>
            <li><a href="https://freimoser.github.io/ldt-bdt-viewer/was-ist-bdt/">Was ist BDT?</a></li>
            <li><a href="https://freimoser.github.io/ldt-bdt-viewer/xdt-gdt-ldt-bdt/">xDT: GDT, LDT, BDT im Vergleich</a></li>
          </ul>
        </div>
        <div>
          <h2>Rechtliches</h2>
          <ul>
            <li><a href="https://freimoser.de/impressum/">Impressum</a></li>
            <li><a href="{href(p, "datenschutz.html")}">Datenschutz</a></li>
            <li><a href="{href(p, "wissen/lokale-verarbeitung.html")}">Lokale Verarbeitung: Dateien bleiben im Browser</a></li>
            <li><a href="{href(p, "wissen/lokale-verarbeitung.html")}#keine-echtdaten">Keine echten Patientendaten zum Testen</a></li>
            <li>Kein Medizinprodukt · nur Hilfswerkzeug</li>
            <li>Open Source · Lizenz: MIT</li>
          </ul>
        </div>
      </div>
      <p class="site-footer-note">GDT Viewer für Praxis-IT &amp; Medizintechnik in Deutschland</p>
    </footer>
    <!-- site-footer:end -->'''

for rel, (prefix, current) in PAGES.items():
    path = root / rel
    s = path.read_text(encoding="utf-8")

    # Header: replace a previous generated block, or the old in-page nav + skip link
    if "<!-- site-header:start -->" in s:
        s = re.sub(r"<!-- site-header:start -->.*?<!-- site-header:end -->", lambda m: header(prefix, current), s, flags=re.S)
    else:
        s = re.sub(r'\s*<a class="skip-link"[^>]*>[^<]*</a>', "", s)
        s = re.sub(r'\s*<nav class="site-nav".*?</nav>', "", s, count=1, flags=re.S)
        s = s.replace("<body>", "<body>\n  " + header(prefix, current), 1)

    # Breadcrumb on knowledge pages: replace a previous generated block or the old <p class="breadcrumb">
    if current in CRUMBS:
        if "<!-- breadcrumb:start -->" in s:
            s = re.sub(r"<!-- breadcrumb:start -->.*?<!-- breadcrumb:end -->", lambda m: breadcrumb(prefix, current), s, flags=re.S)
        else:
            s = re.sub(r'<p class="breadcrumb">.*?</p>', lambda m: breadcrumb(prefix, current), s, count=1, flags=re.S)

    # Security policy right after <meta charset>, before anything it has to govern
    s = re.sub(r'\s*<meta http-equiv="Content-Security-Policy"[^>]*>', "", s)
    s = re.sub(r'(<meta charset="UTF-8" />)', lambda m: m.group(1) + "\n  " + CSP_META, s, count=1)

    s = ASSET_REF.sub(lambda m: f'{m.group(1)}{m.group(2)}?v={ASSET_VERSION[m.group(2)]}"', s)

    # Footer
    if "<!-- site-footer:start -->" in s:
        s = re.sub(r"<!-- site-footer:start -->.*?<!-- site-footer:end -->", lambda m: footer(prefix), s, flags=re.S)
    else:
        s = re.sub(r'<footer class="site-footer">.*?</footer>', lambda m: footer(prefix), s, count=1, flags=re.S)

    # Every page gets a <main id="main"> landmark wrapping the content before the footer
    if '<main id="main">' not in s:
        s = re.sub(r"\s*<main>", "", s)
        s = re.sub(r"\s*</main>", "", s)
        s = re.sub(r'(<div class="page[^"]*">)', r'\1\n    <main id="main">', s, count=1)
        s = s.replace("    <!-- site-footer:start -->", "    </main>\n\n    <!-- site-footer:start -->", 1)

    path.write_text(s, encoding="utf-8")
    print("updated", rel)
