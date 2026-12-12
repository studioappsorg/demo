// The Demo screen. Everything it shows comes from api/state; everything it does goes through the hub.
(function () {
  'use strict';
  var state = null;
  var $ = function (id) { return document.getElementById(id); };

  function el(tag, attrs, children) {
    var node = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === 'text') node.textContent = attrs[k]; else node.setAttribute(k, attrs[k]);
    });
    (children || []).forEach(function (c) { node.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return node;
  }

  function api(method, path, body) {
    var headers = { Accept: 'application/json' };
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    if (method !== 'GET' && state) headers['X-CSRF-Token'] = state.csrf;
    return fetch('api/' + path, { method: method, headers: headers, credentials: 'same-origin',
      body: body === undefined ? undefined : JSON.stringify(body) })
      .then(function (r) {
        if (r.status === 204) return null;
        return r.json().then(function (data) {
          if (!r.ok) throw new Error((data && (data.title + (data.detail ? ': ' + data.detail : ''))) || ('Error ' + r.status));
          return data;
        });
      });
  }

  function badge(kind, words) { return el('span', { class: 'badge ' + kind, text: words }); }
  function say(words) { $('action-note').textContent = words || ''; }
  function when(iso) { return iso ? new Date(iso).toLocaleString() : ''; }

  function draw() {
    var s = state, hub = s.hub;
    $('business-line').textContent = s.business.name + (hub.demo ? ' is loaded in this account.' : ' is ready to load.');
    var checks = $('checks');
    checks.textContent = '';
    checks.appendChild(el('li', {}, [
      s.sink_ok ? badge('ok', 'OK') : badge('wait', 'Wait'),
      s.sink_ok ? 'Demo\'s mail sink is running. Loading points this account\'s email at it, so nothing is really sent.'
        : 'Demo\'s mail sink is starting. Refresh in a moment.',
    ]));
    var filling = hub.apps.filter(function (a) { return a.format && s.loaders.indexOf(a.slug) >= 0; });
    checks.appendChild(el('li', {}, [
      filling.length ? badge('ok', String(filling.length)) : badge('wait', '0'),
      filling.length ? (filling.length === 1 ? 'app gets' : 'apps get') + ' sample data.' : 'No app here can load sample data yet.',
    ]));

    var actions = $('actions');
    actions.textContent = '';
    if (!hub.demo) {
      var load = el('button', { type: 'button', text: 'Load the sample business' });
      if (!s.sink_ok || !filling.length) load.setAttribute('disabled', '');
      load.addEventListener('click', confirmLoad);
      actions.appendChild(load);
    } else {
      var reset = el('button', { type: 'button', text: 'Reset now' });
      if (!s.sink_ok) reset.setAttribute('disabled', '');
      reset.addEventListener('click', function () { start('reset', undefined); });
      var end = el('button', { type: 'button', class: 'danger', text: 'Stop being a demo' });
      end.addEventListener('click', function () {
        var box = $('confirm-end');
        box.onclose = function () {
          if (box.returnValue === 'ok') api('POST', 'end').then(refresh).catch(function (e) { say(e.message); });
        };
        box.showModal();
      });
      actions.appendChild(reset);
      actions.appendChild(end);
    }

    var rows = $('app-rows');
    rows.textContent = '';
    hub.apps.forEach(function (a) {
      var ready = a.format && s.loaders.indexOf(a.slug) >= 0;
      rows.appendChild(el('tr', {}, [el('td', { text: a.name }),
        el('td', {}, [ready ? badge('ok', 'Yes') : badge('wait', 'Not yet'),
          ready ? '' : (a.format ? ' Demo has no sample data for it yet' : ' Its next version can load it')])]));
    });

    var logins = $('login-rows');
    logins.textContent = '';
    s.logins.forEach(function (l) {
      logins.appendChild(el('tr', {}, [el('td', { text: l.who + ' · ' + l.role }), el('td', {}, [el('code', { text: l.email })]), el('td', { text: l.where })]));
    });
    $('password').textContent = s.password;

    $('nightly-on').checked = s.choices.nightly;
    $('reset-at').value = s.choices.reset_at;
    $('tz').textContent = s.business.time_zone;

    var list = $('run-list');
    list.textContent = '';
    if (!hub.runs.length) list.textContent = 'Nothing loaded yet.';
    hub.runs.forEach(function (r) {
      var title = (r.kind === 'reset' ? 'Reset' : 'Load') + ' · ' + when(r.created_at) + ' · ';
      var words = { queued: 'waiting', running: 'running…', done: 'done', partial: 'done, with problems', failed: 'didn\'t happen' }[r.status] || r.status;
      var block = el('div', { class: 'run' }, [el('strong', { text: title + words })]);
      if (r.error) block.appendChild(el('p', { text: r.error }));
      var apps = (r.result && r.result.apps) || {};
      var items = Object.keys(apps).map(function (slug) {
        var a = apps[slug], counts = a.counts ? Object.keys(a.counts).map(function (k) { return a.counts[k] + ' ' + k; }).join(', ') : '';
        return el('li', { text: slug + ': ' + a.status + (counts ? ' (' + counts + ')' : '') + (a.reason ? ', ' + a.reason : '') });
      });
      ((r.result && r.result.warnings) || []).forEach(function (w) { items.push(el('li', { text: w })); });
      if (items.length) block.appendChild(el('ul', {}, items));
      list.appendChild(block);
    });
  }

  function refresh() {
    return api('GET', 'state').then(function (s) {
      state = s;
      draw();
      var busy = s.hub.runs.some(function (r) { return r.status === 'queued' || r.status === 'running'; });
      if (busy) setTimeout(refresh, 2000);
    }).catch(function (e) { $('business-line').textContent = e.message; });
  }

  function start(kind, body) {
    say(kind === 'reset' ? 'Resetting…' : 'Loading…');
    api('POST', kind, body).then(function () { say(''); return refresh(); }).catch(function (e) { say(e.message); });
  }

  function confirmLoad() {
    var box = $('confirm'), input = $('confirm-input'), ok = $('confirm-ok');
    $('confirm-account').textContent = state.account;
    $('confirm-name').textContent = state.account;
    input.value = '';
    ok.setAttribute('disabled', '');
    input.oninput = function () {
      if (input.value.trim().toLowerCase() === state.account) ok.removeAttribute('disabled'); else ok.setAttribute('disabled', '');
    };
    box.onclose = function () { if (box.returnValue === 'ok') start('load', { confirm: input.value }); };
    box.showModal();
  }

  // ---------------------------------------------------------------- the email the demo sent

  var mailAt = 0, mailTimer = null;

  function loadMail(more) {
    if (!more) mailAt = 0;
    var q = $('mail-search').value.trim();
    api('GET', 'mail?start=' + mailAt + (q ? '&q=' + encodeURIComponent(q) : '')).then(function (found) {
      var list = $('mail-list');
      if (!more) list.textContent = '';
      found.messages.forEach(function (m) {
        var item = el('li', { tabindex: '0' }, [
          el('strong', { text: m.subject }),
          el('span', { class: 'muted', text: 'To ' + (m.to.join(', ') || '(nobody)') + ' · ' + when(m.at) }),
          el('span', { class: 'muted snippet', text: m.snippet }),
        ]);
        item.addEventListener('click', function () { readMail(m.id, item); });
        item.addEventListener('keydown', function (e) { if (e.key === 'Enter') readMail(m.id, item); });
        list.appendChild(item);
      });
      mailAt += found.messages.length;
      if (!list.children.length) list.appendChild(el('li', { class: 'muted', text: q ? 'Nothing matches.' : 'Nothing yet.' }));
      $('mail-more').hidden = mailAt >= found.total;
    }).catch(function (e) { $('mail-list').textContent = e.message; });
  }

  function readMail(id, item) {
    Array.prototype.forEach.call($('mail-list').children, function (li) { li.classList.toggle('chosen', li === item); });
    var view = $('mail-view');
    view.classList.remove('muted');
    view.textContent = 'Opening…';
    api('GET', 'mail/' + encodeURIComponent(id)).then(function (m) {
      view.textContent = '';
      view.appendChild(el('h3', { text: m.subject }));
      view.appendChild(el('p', { class: 'muted', text: 'From ' + m.from + ' · to ' + m.to.join(', ') + ' · ' + when(m.at) }));
      if (m.html) {
        // Shown as it would arrive, but sandboxed: no scripts, no forms, links can't touch this page.
        var frame = el('iframe', { sandbox: '', title: m.subject, class: 'mail-frame' });
        frame.srcdoc = m.html;
        view.appendChild(frame);
      } else {
        view.appendChild(el('pre', { class: 'mail-text', text: m.text }));
      }
    }).catch(function (e) { view.textContent = e.message; });
  }

  $('mail-refresh').addEventListener('click', function () { loadMail(false); });
  $('mail-more').addEventListener('click', function () { loadMail(true); });
  $('mail-search').addEventListener('input', function () {
    clearTimeout(mailTimer);
    mailTimer = setTimeout(function () { loadMail(false); }, 300);
  });
  $('mail-clear').addEventListener('click', function () {
    if (!window.confirm('Delete every email the demo has sent?')) return;
    api('DELETE', 'mail').then(function () {
      $('mail-view').textContent = 'Choose an email to read it.';
      $('mail-view').classList.add('muted');
      loadMail(false);
    }).catch(function (e) { say(e.message); });
  });

  $('save-choices').addEventListener('click', function () {
    api('PUT', 'choices', { nightly: $('nightly-on').checked, reset_at: $('reset-at').value })
      .then(function () { say('Saved.'); return refresh(); }).catch(function (e) { say(e.message); });
  });
  refresh();
  loadMail(false);
})();
