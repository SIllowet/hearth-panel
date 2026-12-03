"""Fetching what is missing by itself: Java, and only from a checked download."""
import hashlib
import io
import json
import os
import zipfile

import pytest

import app
import hearth_setup


EXE = 'java.exe' if os.name == 'nt' else 'java'


def java_zip(top='jdk-21.0.5+11-jre', extra=None):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        z.writestr('%s/bin/%s' % (top, EXE), b'not really java')
        z.writestr('%s/release' % top, b'JAVA_VERSION="21.0.5"')
        for name, data in (extra or {}).items():
            z.writestr(name, data)
    return buf.getvalue()


@pytest.fixture
def adoptium(tmp_path, monkeypatch):
    """A fake Adoptium: the API answers with one package, the link serves `blob`.
    Returns a dict the test can change before calling fetch_java."""
    monkeypatch.setattr(hearth_setup, 'RUNTIME_DIR', str(tmp_path / 'runtime'))
    monkeypatch.setattr(hearth_setup, '_platform', lambda: ('windows', 'x64', 'zip'))
    state = {'blob': java_zip(), 'checksum': None, 'asked': []}

    def fake_get(url, timeout=8):
        state['asked'].append(url)
        if url.startswith('https://api.adoptium.net/'):
            blob = state['blob']
            return json.dumps([{'binary': {'image_type': 'jre', 'package': {
                'name': 'OpenJDK21U-jre_x64_windows_hotspot.zip',
                'link': 'https://github.com/adoptium/fake.zip',
                'checksum': state['checksum'] or hashlib.sha256(blob).hexdigest(),
                'size': len(blob)}}}]).encode()
        if url == 'https://github.com/adoptium/fake.zip':
            return state['blob']
        raise AssertionError('unexpected download: ' + url)

    monkeypatch.setattr(hearth_setup, '_get', fake_get)
    return state


def test_old_and_odd_requirements_map_to_a_java_adoptium_still_ships():
    assert hearth_setup.java_to_fetch(8) == 8
    assert hearth_setup.java_to_fetch(16) == 17       # 1.17 runs fine on 17
    assert hearth_setup.java_to_fetch(17) == 17
    assert hearth_setup.java_to_fetch(21) == 21
    assert hearth_setup.java_to_fetch(0) == hearth_setup.JAVA_DEFAULT


def test_java_is_fetched_into_hearths_own_folder_and_then_found(adoptium):
    r = hearth_setup.fetch_java(21)
    assert r['ok'], r
    exe = r['path']
    assert os.path.isfile(exe)
    assert os.path.realpath(exe).startswith(os.path.realpath(hearth_setup.RUNTIME_DIR))
    assert exe in hearth_setup.java_candidates()
    # asking again is free: no second download
    n = len(adoptium['asked'])
    assert hearth_setup.fetch_java(21)['ok']
    assert len(adoptium['asked']) == n


def test_a_download_that_does_not_match_the_published_checksum_is_thrown_away(adoptium):
    adoptium['checksum'] = '0' * 64
    r = hearth_setup.fetch_java(21)
    assert not r['ok']
    assert 'did not match' in r['msg']
    assert not os.path.exists(os.path.join(hearth_setup.RUNTIME_DIR, 'java-21'))


def test_an_archive_that_reaches_outside_its_folder_is_refused(adoptium):
    adoptium['blob'] = java_zip(extra={'../../evil.txt': b'gotcha'})
    r = hearth_setup.fetch_java(21)
    assert not r['ok']
    assert not os.path.exists(os.path.join(os.path.dirname(hearth_setup.RUNTIME_DIR), 'evil.txt'))
    assert not os.path.exists(os.path.join(hearth_setup.RUNTIME_DIR, 'java-21'))


def test_an_archive_with_no_java_inside_is_refused(adoptium):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        z.writestr('readme.txt', b'hello')
    adoptium['blob'] = buf.getvalue()
    assert not hearth_setup.fetch_java(21)['ok']
    assert not os.path.exists(os.path.join(hearth_setup.RUNTIME_DIR, 'java-21'))


def test_auto_setup_skips_what_is_already_here(monkeypatch, tmp_path):
    monkeypatch.setattr(hearth_setup, 'SETUP_MARK', str(tmp_path / 'mark.json'))
    monkeypatch.setattr(hearth_setup, 'have_java', lambda need: True)
    monkeypatch.setattr(hearth_setup, 'java_candidates', lambda: ['java'])
    monkeypatch.setattr(hearth_setup, 'have_pillow', lambda: True)
    called = []
    monkeypatch.setattr(hearth_setup, 'fetch_java', lambda m: called.append(m) or {'ok': True})
    monkeypatch.setattr(hearth_setup, 'make_shortcut', lambda: called.append('lnk') or {'ok': True})
    monkeypatch.setattr(hearth_setup, 'shortcut_path', lambda: str(tmp_path / 'Hearth.lnk'))
    st = hearth_setup.auto_setup([21, 17], shortcut=(os.name == 'nt'))
    assert 21 not in called and 17 not in called
    assert st['failed'] == []
    assert not st['running']


def test_auto_setup_fetches_the_java_each_world_needs(monkeypatch, tmp_path):
    monkeypatch.setattr(hearth_setup, 'SETUP_MARK', str(tmp_path / 'mark.json'))
    monkeypatch.setattr(hearth_setup, 'have_java', lambda need: need <= 17)
    monkeypatch.setattr(hearth_setup, 'java_candidates', lambda: ['j17'])
    monkeypatch.setattr(hearth_setup, 'have_pillow', lambda: True)
    got = []
    monkeypatch.setattr(hearth_setup, 'fetch_java',
                        lambda m: got.append(m) or {'ok': True, 'msg': 'Java %d is ready.' % m})
    st = hearth_setup.auto_setup([21, 17, 16], shortcut=False)
    assert got == [21]
    assert st['done'] == ['Java 21 is ready.']


def test_a_world_with_no_good_java_fetches_one_and_then_starts(tmp_path, monkeypatch):
    path = tmp_path / 'Fresh'
    path.mkdir()
    (path / 'server.jar').write_bytes(b'')
    (path / 'server.properties').write_text('server-port=25613\n')
    app.CONFIG['servers'] = [{'name': 'Fresh', 'path': str(path), 'type': 'vanilla',
                              'version': '1.21.4'}]
    monkeypatch.delenv('HEARTH_NO_AUTOSETUP', raising=False)
    monkeypatch.setattr(app, 'java_need', lambda v: 21)
    monkeypatch.setattr(hearth_setup, 'java_candidates', lambda: [])
    monkeypatch.setattr(app, 'java_major', lambda exe=None: 0)
    fetched, started = [], []

    def fake_fetch(major):
        fetched.append(major)
        return {'ok': True, 'msg': 'Java %d is ready.' % major}
    monkeypatch.setattr(hearth_setup, 'fetch_java', fake_fetch)

    class Inline:
        def __init__(self, target=None, args=(), daemon=None):
            self.t, self.a = target, args
        def start(self):
            self.t(*self.a)
    monkeypatch.setattr(app.threading, 'Thread', Inline)
    real_start = app.start_server
    monkeypatch.setattr(app, 'start_server',
                        lambda name, auto=False, fetched=False:
                        started.append((name, fetched)) or (True, 'ok')
                        if fetched else real_start(name, auto, fetched))

    ok, msg = app.start_server('Fresh')
    assert ok
    assert 'Downloading Java 21' in msg
    assert fetched == [21]
    assert started == [('Fresh', True)]


def test_turning_auto_setup_off_keeps_the_old_refusal(monkeypatch):
    monkeypatch.setenv('HEARTH_NO_AUTOSETUP', '1')
    assert not app.autosetup_on()
    monkeypatch.delenv('HEARTH_NO_AUTOSETUP')
    monkeypatch.setitem(app.CONFIG, 'autoSetup', False)
    assert not app.autosetup_on()
    monkeypatch.setitem(app.CONFIG, 'autoSetup', True)
    assert app.autosetup_on()
