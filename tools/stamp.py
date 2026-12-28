#!/usr/bin/env python3
"""Put "Updated ..." times on the learning library, worked out from the content itself.

  python3 -I tools/stamp.py site DIR [--repo CHECKOUT]
      DIR holds index.html plus one folder per lesson. Stamps every lesson page and the
      home page, puts the subject tabs on the home page (tabs.py), and writes updates.json. Run it last, just before "git commit".
      CHECKOUT is the git checkout to compare with (default: DIR itself).
  python3 -I tools/stamp.py claude IN.html OUT.html VERSIONS.json
      Stamps the Claude copy of the home page. VERSIONS.json is {"lesson id": "version id"}
      with each lesson page's current version id, which starts with its publish time.

When a lesson counts as updated: its page (without the side menu and these stamps) or its
video differs from what updates.json recorded. A menu refresh or a rebuild with the same
content keeps the old time, and nobody types a date by hand. The same run names each video after
its content, so a new version of a video always has a new address. If a change was committed
without running this, the next run takes the time from that commit.
"""
import datetime, hashlib, json, os, re, struct, subprocess, sys
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import tabs  # the Tech, Finance, ... tabs on the home page; which subjects go where is in tabs.json

ET = ZoneInfo('America/Toronto')
UTC = datetime.timezone.utc
SITE = 'https://vcatreya-git.github.io/Learning-lessons-/'
BLOCK = re.compile(r'<!--upd-->.*?<!--/upd-->', re.S)
VLEN = re.compile(r'const VLEN=[0-9.]+;\n')
VER = re.compile(r'\.v[0-9a-f]{8}(?=\.mp4)')   # the version part of a video's file name


def show(t):
    t = t.astimezone(ET)
    return '%s %d, %d, %d:%02d %s ET' % (t.strftime('%b'), t.day, t.year, t.hour % 12 or 12, t.minute,
                                         'AM' if t.hour < 12 else 'PM')


def tag(t):
    return '<time datetime="%s">%s</time>' % (t.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ'), show(t))


def norm(raw):
    """The lesson itself: no side menu, no stamps, no player code, no layout whitespace."""
    s = raw.decode('utf-8')
    s = re.sub(r'/\*sp:js\*/.*?/\*/sp:js\*/', '', s, flags=re.S)
    s = VLEN.sub('', s)
    s = re.sub(r'<!--libnav:(css|html|js)-->.*?<!--/libnav:\1-->', '', s, flags=re.S)
    # links between lessons are written two ways, full or relative, depending on which build ran
    s = s.replace(SITE, '../').replace('<code class="url">../networking/</code>', '<code class="url">Networking pack in this library</code>')
    s = re.sub(r'videos/[^"\'\s<>]+\.mp4', lambda m: VER.sub('', m.group(0)), s)
    return re.sub(r'\s+', ' ', BLOCK.sub('', s)).encode('utf-8')


def digest(page, blobs):
    h = hashlib.sha256(norm(page))
    for name, blob in sorted((VER.sub('', n), b) for n, b in blobs):
        h.update(('\n%s %s' % (name, blob)).encode())
    return h.hexdigest()


def git(repo, *a):
    r = subprocess.run(['git', '-C', repo] + list(a), capture_output=True)
    return r.stdout if r.returncode == 0 else None


def blob_id(path):
    """Same id git gives a file, so a file on disk compares with a committed one."""
    h = hashlib.sha1(b'blob %d\0' % os.path.getsize(path))
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def disk_digest(d):
    v = os.path.join(d, 'videos')
    blobs = [('videos/' + n, blob_id(os.path.join(v, n))) for n in os.listdir(v)] if os.path.isdir(v) else []
    return digest(open(os.path.join(d, 'index.html'), 'rb').read(), blobs)


def seconds(path):
    """A video's length, from the mp4's own header."""
    size = os.path.getsize(path)
    with open(path, 'rb') as f:
        def boxes(a, b):
            while a + 8 <= b:
                f.seek(a)
                n, kind = struct.unpack('>I4s', f.read(8))
                head = 8
                if n == 1:
                    n, head = struct.unpack('>Q', f.read(8))[0], 16
                elif n == 0:
                    n = b - a
                assert n >= head, 'damaged video: ' + path
                yield kind, a + head, a + n
                a += n
        moov = next((a, b) for k, a, b in boxes(0, size) if k == b'moov')
        a = next(a for k, a, b in boxes(*moov) if k == b'mvhd')
        f.seek(a)
        if f.read(4)[0]:
            f.seek(a + 20)
            scale, dur = struct.unpack('>IQ', f.read(12))
        else:
            f.seek(a + 12)
            scale, dur = struct.unpack('>II', f.read(8))
    return dur / scale


def name_videos(d):
    """Give every video a file name that changes with its content (sre.mp4 becomes sre.v1a2b3c4d.mp4) and point
    the page at it, so a browser can never play an older copy against a newer page. Safe to rerun."""
    v = os.path.join(d, 'videos')
    if not os.path.isdir(v):
        return
    f = os.path.join(d, 'index.html')
    page, groups = read(f), {}
    for n in sorted(os.listdir(v)):
        if n.endswith('.mp4'):
            groups.setdefault(VER.sub('', n), []).append(n)
    for base, names in groups.items():
        # a file without a version was just put there and is the new one; otherwise keep the one the page plays
        used = [n for n in names if 'videos/' + n in page]
        keep = base if base in names else (used or names)[0]
        new = '%s.v%s.mp4' % (base[:-4], blob_id(os.path.join(v, keep))[:8])
        if keep != new:
            os.replace(os.path.join(v, keep), os.path.join(v, new))
        for n in names:
            if n not in (keep, new):
                os.remove(os.path.join(v, n))
        page, n = re.subn(r'videos/' + re.escape(base[:-4]) + r'(?:\.v[0-9a-f]{8})?\.mp4', 'videos/' + new, page)
        assert n, 'the page of %s does not mention %s' % (d, base)
        # the page also knows how long its video is, so its player can refuse any other
        page = VLEN.sub('', page)
        if len(groups) == 1:
            page = re.sub(r'(const BEATS=\[.*?\];\n)', lambda m: m.group(1) + 'const VLEN=%.2f;\n' % seconds(os.path.join(v, new)), page, count=1, flags=re.S)
    write(f, page)


def commit_digest(repo, commit, pid):
    page = git(repo, 'show', '%s:%s/index.html' % (commit, pid))
    if page is None:
        return None
    ls = (git(repo, 'ls-tree', '-r', commit, '--', pid + '/videos/') or b'').decode().splitlines()
    return digest(page, [(l.split('\t', 1)[1][len(pid) + 1:], l.split()[2]) for l in ls])


def commit_time(repo, pid, want):
    """When the content now in HEAD first appeared, or None if HEAD holds other content."""
    if commit_digest(repo, 'HEAD', pid) != want:
        return None
    found = None
    for line in (git(repo, 'log', '--format=%H %cI', '--', pid) or b'').decode().splitlines():
        c, when = line.split()
        if commit_digest(repo, c, pid) != want:
            break
        found = datetime.datetime.fromisoformat(when)
    return found


def put_home(page, times):
    """times: lesson id -> datetime. Every lesson row and the page header get a stamp."""
    page = BLOCK.sub('', page)
    last = max(times.values())
    page, n = re.subn(r'(<header class="hm-hd">.*?)(</header>)', lambda m: m.group(1) +
                      '<!--upd--><p class="hm-m" id="updated" style="margin-top:8px"><b>Library last updated ' + tag(last)
                      + '</b></p><!--/upd-->' + m.group(2), page, count=1, flags=re.S)
    assert n == 1, 'home page header not found'
    rows = re.findall(r'<li class="pk" id="p-([\w-]+)"', page)
    for pid in rows:
        assert pid in times, 'no update time for lesson ' + pid
        page, n = re.subn(r'(<li class="pk" id="p-%s".*?<span class="mt">[^<]*</span>)' % re.escape(pid), lambda m: m.group(1) +
                          '<!--upd--><span class="ud" style="color:var(--ok);font-size:13px;font-weight:600">Updated ' + tag(times[pid])
                          + '</span><!--/upd-->', page, count=1, flags=re.S)
        assert n == 1, 'no place for the stamp on ' + pid
        # the reading path at the top is where all lessons fit on one screen
        page = re.sub(r'(<li class="s-\w+">(?:(?!</li>).)*?<a class="nm" href="%s">.*?<span class="wy">[^<]*)(</span>)' % re.escape(
            re.search(r'id="p-%s".*?<a class="pt" href="([^"]+)"' % re.escape(pid), page, re.S).group(1)), lambda m: m.group(1) +
            '<!--upd--><span class="ud" style="display:block;color:var(--ok);font-size:13px;font-weight:600">Updated ' + tag(times[pid])
            + '</span><!--/upd-->' + m.group(2), page, count=1, flags=re.S)
    assert rows, 'no lessons on the home page'
    return page


def put_lesson(page, t):
    page = BLOCK.sub('', page)
    page, n = re.subn(r'(<div class="hero"[^>]*>.*?</h1>)', lambda m: m.group(1) +
                      '<!--upd--><p id="updated" style="margin:-4px 0 14px;color:#4BCD3E;font-weight:600;font-size:15px">Updated '
                      + tag(t) + '</p><!--/upd-->', page, count=1, flags=re.S)
    assert n == 1, 'lesson title not found'
    return page


def read(p):
    return open(p, encoding='utf-8', newline='').read()


def write(p, s):
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)


def site(d, repo):
    try:
        old = json.load(open(os.path.join(repo, 'updates.json'), encoding='utf-8'))
    except FileNotFoundError:
        old = {}
    now = datetime.datetime.now(UTC).replace(microsecond=0)
    new, times = {}, {}
    for pid in sorted(os.listdir(d)):
        if not os.path.isfile(os.path.join(d, pid, 'index.html')):
            continue
        name_videos(os.path.join(d, pid))
        h = disk_digest(os.path.join(d, pid))
        was = old.get(pid, {})
        if was.get('content') == h:
            t, why = datetime.datetime.fromisoformat(was['updated']), 'unchanged'
        else:
            t = commit_time(repo, pid, h)
            t, why = (t, 'from its commit') if t else (now, 'changed now')
        times[pid] = t
        new[pid] = {'updated': t.astimezone(UTC).isoformat(), 'content': h}
        f = os.path.join(d, pid, 'index.html')
        write(f, put_lesson(read(f), t))
        print('%-20s %-28s %s' % (pid, show(t), why))
    home = os.path.join(d, 'index.html')
    write(home, tabs.put(put_home(read(home), times)))
    write(os.path.join(d, 'updates.json'), json.dumps(new, indent=1) + '\n')
    print('library last updated', show(max(times.values())))


def claude(src, dst, versions):
    times = {}
    for pid, v in json.load(open(versions, encoding='utf-8')).items():
        m = re.match(r'(\d{10})-', v)
        assert m, 'version id of %s does not start with a time: %s' % (pid, v)
        times[pid] = datetime.datetime.fromtimestamp(int(m.group(1)), UTC)
    write(dst, put_home(read(src), times))
    for pid, t in times.items():
        print('%-20s %s' % (pid, show(t)))


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'site':
        site(a[1], a[1])
    elif len(a) == 4 and a[0] == 'site' and a[2] == '--repo':
        site(a[1], a[3])
    elif len(a) == 4 and a[0] == 'claude':
        claude(*a[1:])
    else:
        sys.exit(__doc__)
