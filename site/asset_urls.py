"""Fingerprint public assets while keeping normal paths in the offline ZIP."""
from hashlib import sha256
import re


def revision(path):
    return sha256(path.read_bytes()).hexdigest()[:12]


def art_revision(folder):
    # An atlas, its frame table and its scene must come from one build. One
    # short key avoids shipping a manifest of hundreds of per-image hashes.
    digest = sha256()
    for path in sorted((folder/'media').rglob('*')):
        if path.is_file():
            digest.update(path.relative_to(folder).as_posix().encode())
            digest.update(sha256(path.read_bytes()).digest())
    return digest.hexdigest()[:12]


def stamp(folder):
    """Run once, after pages() and any optional offline export."""
    media = art_revision(folder)

    def versioned(match):
        path = match[1]
        key = media if path.startswith('media/') else revision(folder/path)
        return path+'?v='+key

    # Fingerprint dependencies before computing the fingerprint for app.js.
    app = folder/'app.js'
    script = app.read_text('utf-8')
    script = re.sub(r"(?<=from '\./)([\w/.-]+\.js)(?=')", versioned, script)
    app.write_text(script, encoding='utf-8', newline='\n')
    for path in (folder/'index.html', folder/'studio.html', *folder.glob('guide-*.html')):
        html = path.read_text('utf-8')
        html = html.replace('<html ', f'<html data-media="{media}" ', 1)
        assets = r'([\w./-]+\.(?:css|js|webp|jpg|mp4))(?=")'
        html = re.sub(r'(?<==")'+assets, versioned, html)
        path.write_text(html, encoding='utf-8', newline='\n')
