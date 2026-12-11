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
