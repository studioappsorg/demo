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
      s.sink_ok ? badge('ok', 'OK') : badge('bad', 'Fix'),
      s.sink_ok ? 'Email goes to the mail sink (' + s.sink_host + '), so nothing is really sent.'
        : 'Email must go to the mail sink first. In StudioHub, Settings > Email, choose Mail server and enter '
          + s.sink_host + (hub.sending.host ? ' (now: ' + hub.sending.host + ').' : '.'),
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

  $('save-choices').addEventListener('click', function () {
    api('PUT', 'choices', { nightly: $('nightly-on').checked, reset_at: $('reset-at').value })
      .then(function () { say('Saved.'); return refresh(); }).catch(function (e) { say(e.message); });
  });
  refresh();
})();
