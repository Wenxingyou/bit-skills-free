/* BIT Living Slides 默认运行时（由 assemble_deck.py 内联；暴露 window.show / window.applyTheme / window.makeChart） */
(function(){
  'use strict';
  var S = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  var curPage = 0;
  var chartRegistry = [];

  function $(id){ return document.getElementById(id); }
  function cssVar(name){ return getComputedStyle(document.documentElement).getPropertyValue(name).trim(); }
  window.cssVar = cssVar;
  window.palette = function(){
    return {accent: cssVar('--accent'), accent2: cssVar('--accent2'), ink: cssVar('--ink'),
            muted: cssVar('--muted'), card: cssVar('--card-bg'), line: cssVar('--card-border')};
  };

  function fit(){
    var s = Math.min(window.innerWidth / 1280, window.innerHeight / 720);
    var st = $('stage');
    if (st) st.style.transform = 'translate(-50%,-50%) scale(' + s + ')';
  }
  window.fitDeck = fit;
  window.addEventListener('resize', fit);
  fit();

  function buildOne(item){
    if (typeof window.echarts === 'undefined' || !item.el) return;
    if (!item.el.isConnected) return;
    var inst = window.echarts.getInstanceByDom(item.el);
    if (!inst) inst = window.echarts.init(item.el, null, {renderer: 'svg'});
    var opt = item.fn();
    if (opt) inst.setOption(opt, true);
  }

  function ensureCharts(idx){
    var sl = S[idx];
    if (!sl) return;
    for (var i = 0; i < chartRegistry.length; i++){
      var it = chartRegistry[i];
      if (sl === it.el || sl.contains(it.el)){
        buildOne(it);
        var inst = (window.echarts && window.echarts.getInstanceByDom(it.el)) || null;
        if (inst) inst.resize();
      }
    }
  }


  // ===== 官方下钻辅助：bindDeckChartClick(chartId, detailElId, formatter) =====
  // chartId: 图表容器 id；detailElId: 详情框元素 id；formatter(params, instance) 返回 HTML 字符串。
  // 只做事件绑定封装——formatter 必须返回图上与同页卡片没有的增量信息（见 SKILL.md 交互增量原则）。
  window.bindDeckChartClick = function(chartId, detailElId, formatter){
    var tryBind = function(tries){
      var el = $(chartId);
      if (!el) { if (tries > 0) setTimeout(function(){ tryBind(tries-1); }, 300); return; }
      var doBind = function(){
        if (typeof window.echarts === 'undefined') { if (tries > 0) setTimeout(function(){ doBind(); }, 300); return; }
        var inst = window.echarts.getInstanceByDom(el);
        if (!inst) { if (tries > 0) setTimeout(function(){ doBind(); }, 300); return; }
        inst.on('click', function(params){
          var box = $(detailElId);
          if (!box) return;
          var html = formatter ? formatter(params, inst) : '';
          box.innerHTML = html || ('<b>' + (params.name || '') + '</b>');
        });
      };
      doBind();
    };
    tryBind(20);
  };

  // ===== 页码 dock 紧凑模式：页数 >10 时加 .compact，隐藏非邻近页码 =====
  window.refreshDock = function(){
    var dock = $('dock');
    if (!dock) return;
    var btns = dock.querySelectorAll('.pnum');
    if (btns.length <= 10) { dock.classList.remove('compact'); return; }
    dock.classList.add('compact');
    var cur = curPage;
    btns.forEach(function(b, i){
      b.classList.toggle('first', i === 0);
      b.classList.toggle('last', i === btns.length - 1);
      b.classList.toggle('cur', i === cur);
      b.setAttribute('data-near', Math.abs(i - cur) <= 1 ? '1' : '0');
    });
  };

  window.makeChart = function(target, optionOrFactory){
    var el = (typeof target === 'string') ? $(target) : target;
    if (!el) return null;
    var fn = (typeof optionOrFactory === 'function') ? optionOrFactory : function(){ return optionOrFactory; };
    var item = {el: el, fn: fn};
    chartRegistry.push(item);
    var owner = el.closest ? el.closest('.slide') : null;
    if (owner && owner.classList.contains('active')) buildOne(item);
    return {
      update: function(){ buildOne(item); },
      instance: function(){ return window.echarts ? window.echarts.getInstanceByDom(el) : null; }
    };
  };

  window.deckRefreshCharts = function(){
    for (var i = 0; i < S.length; i++){
      if (S[i].classList.contains('active')) ensureCharts(i);
    }
  };

  window.show = function(i){
    if (!S.length) return;
    curPage = Math.max(0, Math.min(S.length - 1, i));
    S.forEach(function(el, k){ el.classList.toggle('active', k === curPage); });
    var pg = $('pg'); if (pg) pg.textContent = String(curPage + 1).padStart(2, '0') + ' / ' + String(S.length).padStart(2, '0');
    var bar = $('bar'); if (bar) bar.style.width = (((curPage + 1) / S.length) * 100) + '%';
    ['prevBtn', 'sidePrev'].forEach(function(id){ var b = $(id); if (b) b.disabled = (curPage === 0); });
    ['nextBtn', 'sideNext'].forEach(function(id){ var b = $(id); if (b) b.disabled = (curPage === S.length - 1); });
    var pnums = $('pnums');
    if (pnums) {
      if (pnums.children.length !== S.length) {
        pnums.innerHTML = '';
        S.forEach(function(_, k){
          var b = document.createElement('button');
          b.className = 'pnum'; b.type = 'button'; b.textContent = String(k + 1);
          b.setAttribute('data-page', String(k + 1));
          b.onclick = function(){ window.show(k); };
          pnums.appendChild(b);
        });
      }
      Array.prototype.forEach.call(pnums.children, function(b, k){ b.classList.toggle('on', k === curPage); });
    }
    fit();
    ensureCharts(curPage);
    if (window.refreshDock) window.refreshDock();
  };

  function hashIndex(){
    var m = (location.hash || '').match(/^#s(\d+)$/i);
    if (!m) return null;
    return Math.max(0, Math.min(S.length - 1, parseInt(m[1], 10) - 1));
  }
  window.addEventListener('hashchange', function(){
    var h = hashIndex();
    if (h !== null && h !== curPage) window.show(h);
  });

  window.applyTheme = function(t){
    document.documentElement.setAttribute('data-theme', t);
    Array.prototype.forEach.call(document.querySelectorAll('.sw[data-t]'), function(sw){
      sw.classList.toggle('on', sw.getAttribute('data-t') === t);
    });
    for (var i = 0; i < chartRegistry.length; i++){
      var it = chartRegistry[i];
      if (window.echarts && window.echarts.getInstanceByDom(it.el)) buildOne(it);
    }
    window.deckRefreshCharts();
  };

  /* ---- 弹层：视频 / 原声 / 原页大图 ---- */
  var frameModal = $('frameModal'), vidModal = $('vidModal'), audioModal = $('audioModal');
  var modalVideo = $('deckModalVideo'), modalAudio = $('deckModalAudio'), modalImg = $('frameModalImg');

  function anyModalOpen(){
    return [frameModal, vidModal, audioModal].some(function(m){ return m && m.classList.contains('open'); });
  }

  function stopVideo(){
    if (!modalVideo) return;
    try { modalVideo.pause(); } catch(e){}
    modalVideo.removeAttribute('src');
    try { modalVideo.load(); } catch(e){}
  }
  function stopAllAudio(){
    Array.prototype.forEach.call(document.querySelectorAll('audio'), function(a){
      try { a.pause(); } catch(e){}
    });
  }
  function closeModals(){
    [frameModal, vidModal, audioModal].forEach(function(m){ if (m) m.classList.remove('open'); });
    stopVideo();
    stopAllAudio();
    return false;
  }
  window.closeDeckModals = closeModals;

  function mediaSrc(key){
    var m = window.MEDIA || {};
    return m[key] || '';
  }

  document.addEventListener('click', function(e){
    var t = e.target;
    if (!t || !t.closest) return;
    var closeBtn = t.closest('[data-close-modal]');
    if (closeBtn) { e.preventDefault(); closeModals(); return; }
    if (t.classList && t.classList.contains('modal')) { closeModals(); return; }

    var vb = t.closest('[data-vid]');
    if (vb) {
      var vs = mediaSrc(vb.getAttribute('data-vid'));
      if (vs && vidModal && modalVideo) {
        stopAllAudio();
        closeModals();
        vidModal.classList.add('open');
        modalVideo.setAttribute('src', vs);
        var p = modalVideo.play();
        if (p && p.catch) p.catch(function(){});
      }
      return;
    }
    var ab = t.closest('[data-clip], [data-audio]');
    if (ab) {
      var key = ab.getAttribute('data-clip') || ab.getAttribute('data-audio');
      var as = mediaSrc(key);
      if (as && audioModal && modalAudio) {
        closeModals();
        audioModal.classList.add('open');
        modalAudio.setAttribute('src', as);
        modalAudio.currentTime = 0;
        var ap = modalAudio.play();
        if (ap && ap.catch) ap.catch(function(){});
      }
      return;
    }
    var ob = t.closest('[data-open-frame]');
    if (ob) {
      var is = mediaSrc(ob.getAttribute('data-open-frame'));
      if (is && frameModal && modalImg) {
        closeModals();
        frameModal.classList.add('open');
        modalImg.setAttribute('src', is);
      }
      return;
    }
    var sw = t.closest('.sw[data-t]');
    if (sw) { window.applyTheme(sw.getAttribute('data-t')); return; }

    if (t.closest('button, [data-eact], a')) {
      setTimeout(function(){
        var a = document.activeElement;
        if (a && a !== document.body && a.blur) { try { a.blur(); } catch(e){} }
      }, 0);
    }
  });

  // 弹层打开时的键盘拦截放在捕获阶段，避免方向键/Esc 穿透去翻背景页
  document.addEventListener('keydown', function(e){
    if (!anyModalOpen()) return;
    if (e.key === 'Escape' || e.key === 'Esc') {
      e.preventDefault(); e.stopPropagation(); closeModals(); return;
    }
    if (['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','PageUp','PageDown','Home','End'].indexOf(e.key) >= 0) {
      e.stopPropagation();
    }
  }, true);

  function isTypingTarget(el){
    if (!el || !el.tagName) return false;
    var tag = el.tagName, type = (el.type || '').toLowerCase();
    return tag === 'TEXTAREA' || tag === 'SELECT' || tag === 'AUDIO' || tag === 'VIDEO' ||
      (tag === 'INPUT' && ['text','number','search','password','email','url','tel'].indexOf(type) >= 0);
  }

  window.addEventListener('keydown', function(e){
    if (anyModalOpen() || e.ctrlKey || e.metaKey || e.altKey) return;
    if (isTypingTarget(e.target)) return;
    if (e.target && e.target.tagName === 'INPUT' && e.target.type === 'range' &&
        ['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].indexOf(e.key) >= 0) return;
    if (['ArrowRight','ArrowDown',' ','PageDown'].indexOf(e.key) >= 0) { e.preventDefault(); window.show(curPage + 1); }
    else if (['ArrowLeft','ArrowUp','PageUp'].indexOf(e.key) >= 0) { e.preventDefault(); window.show(curPage - 1); }
    else if (e.key === 'Home') { e.preventDefault(); window.show(0); }
    else if (e.key === 'End') { e.preventDefault(); window.show(S.length - 1); }
  });

  var wAcc = 0, wTimer = null, wheelLock = false;
  window.addEventListener('wheel', function(e){
    if (anyModalOpen() || e.ctrlKey) return;
    if (e.target && e.target.closest && e.target.closest('#dock,input,select,audio,video')) return;
    var d = e.deltaY;
    if (e.deltaMode === 1) d *= 16; else if (e.deltaMode === 2) d *= 400;
    if (wheelLock || d === 0 || Math.abs(d) < Math.abs(e.deltaX)) return;
    if (wAcc !== 0 && ((wAcc > 0 && d < 0) || (wAcc < 0 && d > 0))) wAcc = 0;
    wAcc += d;
    clearTimeout(wTimer); wTimer = setTimeout(function(){ wAcc = 0; }, 380);
    if (Math.abs(wAcc) >= 48) {
      var dir = wAcc > 0 ? 1 : -1;
      wAcc = 0;
      if ((dir > 0 && curPage === S.length - 1) || (dir < 0 && curPage === 0)) return;
      wheelLock = true; setTimeout(function(){ wheelLock = false; }, 560);
      window.show(curPage + dir);
    }
  }, {passive: true});

  ['prevBtn', 'sidePrev'].forEach(function(id){ var b = $(id); if (b) b.onclick = function(){ window.show(curPage - 1); }; });
  ['nextBtn', 'sideNext'].forEach(function(id){ var b = $(id); if (b) b.onclick = function(){ window.show(curPage + 1); }; });

  // data-mkey 图片单份 base64 驻留：DOM 内只存 key，统一从 window.MEDIA 赋 src
  Array.prototype.forEach.call(document.querySelectorAll('img[data-mkey]'), function(im){
    var src = mediaSrc(im.getAttribute('data-mkey'));
    if (src) im.setAttribute('src', src);
  });

  var initIdx = hashIndex();
  window.applyTheme(document.documentElement.getAttribute('data-theme') || 't1');
  window.show(initIdx !== null ? initIdx : 0);
})();
