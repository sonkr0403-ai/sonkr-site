/* 학습 가이드 공통 동작 */
(function () {
  // 1) 휴대폰: 아래쪽 상담 박스가 화면에 보이면 떠 있는 버튼을 숨김
  var bar = document.querySelector('.mbar'), cta = document.getElementById('cta');
  if (bar && cta) {
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (e) { bar.classList.toggle('off', e[0].isIntersecting); }).observe(cta);
    } else bar.classList.remove('off');
  }

  // 2) 표가 화면보다 넓으면 '옆으로 밀어서 보기' 안내 표시
  var tbls = [].slice.call(document.querySelectorAll('.tbl'));
  function hints() {
    tbls.forEach(function (t) {
      var wide = t.scrollWidth > t.clientWidth + 2, h = t.previousElementSibling;
      var has = h && h.classList.contains('tbl-hint');
      if (wide && !has) { h = document.createElement('p'); h.className = 'tbl-hint'; h.textContent = '← 옆으로 밀어서 보기 →'; t.parentNode.insertBefore(h, t); }
      else if (!wide && has) h.remove();
    });
  }
  if (tbls.length) { hints(); window.addEventListener('resize', hints); }

  // 4) 데스크톱: 오른쪽에 따라오는 사이드바 (목차 + 상담 카드)
  //    페이지에 이미 있는 목차·상담 박스·작성자 문구로 만들고, 넓은 화면에서만 보임 (CSS)
  var toc = document.querySelector('main > nav.toc'), main = document.querySelector('main');
  if (toc && cta && main) {
    var col = document.createElement('div'); col.className = 'gcol';
    [].slice.call(main.children).forEach(function (el) { if (el !== bar) col.appendChild(el); });
    main.insertBefore(col, main.firstChild);
    var rail = document.createElement('aside'); rail.className = 'rail'; rail.setAttribute('aria-label', '목차와 상담');
    var rt = toc.cloneNode(true); rt.className = 'rtoc'; rail.appendChild(rt);
    var card = document.createElement('div'); card.className = 'rcta';
    var h = cta.querySelector('h2'), who = document.querySelector('.author p'), k = cta.querySelector('a.btn[href*="open.kakao.com"]');
    if (h) { var t = document.createElement('b'); t.textContent = h.textContent; card.appendChild(t); }
    if (who) { var p = document.createElement('p'); p.textContent = who.textContent; card.appendChild(p); }
    if (k) card.appendChild(k.cloneNode(true));
    rail.appendChild(card);
    main.insertBefore(rail, col.nextSibling);
    document.body.classList.add('has-rail');
    // 지금 읽는 부분을 목차에 표시
    var links = [].slice.call(rt.querySelectorAll('a[href^="#"]')), heads = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
    var tick = false;
    function mark() {
      tick = false; var cur = -1;
      heads.forEach(function (el, i) { if (el && el.getBoundingClientRect().top < 140) cur = i; });
      links.forEach(function (a, i) { if (i === cur) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    }
    window.addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(mark); } }, { passive: true });
    mark();
  }

  // 3) 영상: 썸네일을 누르면 그 자리에서 재생 (스크립트가 없으면 유튜브로 이동)
  [].forEach.call(document.querySelectorAll('.video .yt[data-yt]'), function (a) {
    a.addEventListener('click', function (ev) {
      ev.preventDefault();
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + a.dataset.yt + '?autoplay=1';
      f.title = a.dataset.title || '유튜브 영상';
      f.allow = 'accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture';
      f.allowFullscreen = true;
      a.replaceWith(f);
      f.focus();
    });
  });
})();
