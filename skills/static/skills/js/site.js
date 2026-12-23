/* تبادل مهارت دانشجویان — اسکریپت مشترک سایت */
(function () {
  'use strict';

  /* ---------- منوی موبایل ---------- */
  var toggle = document.querySelector('.nav-toggle');
  var panel = document.getElementById('header-panel');
  if (toggle && panel) {
    toggle.addEventListener('click', function () {
      var open = panel.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  /* ---------- بستن پیام‌ها (و محو شدن خودکار) ---------- */
  function dismiss(alertEl) {
    alertEl.style.transition = 'opacity .25s ease, transform .25s ease';
    alertEl.style.opacity = '0';
    alertEl.style.transform = 'translateY(-4px)';
    setTimeout(function () { alertEl.remove(); }, 260);
  }
  document.querySelectorAll('.messages .alert').forEach(function (el) {
    var btn = el.querySelector('.alert-close');
    if (btn) btn.addEventListener('click', function () { dismiss(el); });
    setTimeout(function () { if (document.body.contains(el)) dismiss(el); }, 6000);
  });

  /* ---------- نمایش/مخفی کردن رمز عبور ---------- */
  document.querySelectorAll('.pw-toggle').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var input = btn.parentElement.querySelector('input');
      if (!input) return;
      var show = input.type === 'password';
      input.type = show ? 'text' : 'password';
      btn.setAttribute('aria-label', show ? 'مخفی کردن رمز عبور' : 'نمایش رمز عبور');
      btn.querySelector('.eye').style.display = show ? 'none' : '';
      btn.querySelector('.eye-off').style.display = show ? '' : 'none';
    });
  });

  /* ---------- پیش‌نمایش عکس پروفایل قبل از ذخیره ---------- */
  var fileInput = document.querySelector('[data-file-preview] input[type=file]');
  if (fileInput) {
    var holder = document.querySelector('[data-file-preview]');
    var nameEl = holder.querySelector('.file-name');
    var submit = document.querySelector('[data-file-submit]');
    var avatar = document.getElementById('profile-avatar');
    fileInput.addEventListener('change', function () {
      var file = fileInput.files && fileInput.files[0];
      if (nameEl) nameEl.textContent = file ? file.name : '';
      if (submit) submit.disabled = !file;
      if (file && avatar && window.FileReader) {
        var reader = new FileReader();
        reader.onload = function (e) {
          avatar.outerHTML = '<img id="profile-avatar" class="avatar avatar--xl" src="' + e.target.result + '" alt="">';
          avatar = document.getElementById('profile-avatar');
        };
        reader.readAsDataURL(file);
      }
    });
  }

  /* ---------- جستجوی زنده مهارت‌ها ---------- */
  var searchBox = document.querySelector('.live-search[data-search-url]');
  if (searchBox) {
    var searchInput = searchBox.querySelector('.live-search__input');
    var clearButton = searchBox.querySelector('.live-search__clear');
    var resultsBox = document.getElementById('skill-search-results');
    var resultsCount = document.getElementById('skill-results-count');
    var searchStatus = document.getElementById('skill-search-status');
    var searchTimer = null;
    var activeSearch = null;

    function runSkillSearch() {
      var query = searchInput.value.trim();
      var url = searchBox.dataset.searchUrl + '?q=' + encodeURIComponent(query);

      if (activeSearch) activeSearch.abort();
      var controller = new AbortController();
      activeSearch = controller;
      searchBox.classList.add('is-loading');
      searchStatus.textContent = 'در حال جستجو...';

      fetch(url, {
        method: 'GET',
        headers: { 'X-Requested-With': 'XMLHttpRequest', 'Accept': 'application/json' },
        credentials: 'same-origin',
        signal: controller.signal
      })
        .then(function (response) {
          if (!response.ok) throw new Error('HTTP ' + response.status);
          return response.json();
        })
        .then(function (data) {
          resultsBox.innerHTML = data.html;
          resultsCount.textContent = data.count + ' مورد';
          searchStatus.textContent = query
            ? (data.count ? data.count + ' نتیجه پیدا شد.' : 'نتیجه‌ای پیدا نشد.')
            : data.count + ' مهارت نمایش داده می‌شود.';
        })
        .catch(function (error) {
          if (error.name !== 'AbortError') {
            searchStatus.textContent = 'جستجو انجام نشد. اتصال سرور را بررسی کنید.';
          }
        })
        .finally(function () {
          if (activeSearch === controller) {
            searchBox.classList.remove('is-loading');
          }
        });
    }

    searchInput.addEventListener('input', function () {
      clearButton.hidden = !searchInput.value;
      clearTimeout(searchTimer);
      searchTimer = setTimeout(runSkillSearch, 300);
    });

    clearButton.addEventListener('click', function () {
      searchInput.value = '';
      clearButton.hidden = true;
      clearTimeout(searchTimer);
      runSkillSearch();
      searchInput.focus();
    });
  }

  /* ---------- لایک با AJAX ---------- */
  var csrfMeta = document.querySelector('meta[name="csrf-token"]');
  var csrfToken = csrfMeta ? csrfMeta.getAttribute('content') : '';
  var HEART = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg>';
  var toast = null, toastTimer = null;

  function showLoginToast() {
    if (!toast) {
      toast = document.createElement('div');
      toast.className = 'like-toast';
      toast.setAttribute('role', 'status');
      toast.innerHTML = HEART + '<span>وارد حساب شوید</span>';
      document.body.appendChild(toast);
    }
    void toast.offsetWidth;
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('show'); }, 2500);
  }

  document.addEventListener('click', function (event) {
    var btn = event.target.closest('.like-btn');
    if (!btn || btn.dataset.busy === '1') return;

    btn.dataset.busy = '1';
    btn.classList.add('busy');

    fetch(btn.dataset.url, {
      method: 'POST',
      headers: {
        'X-CSRFToken': csrfToken,
        'X-Requested-With': 'XMLHttpRequest',
        'Accept': 'application/json'
      },
      credentials: 'same-origin'
    })
      .then(function (response) {
        if (response.status === 403) { showLoginToast(); return null; }
        if (!response.ok) throw new Error('HTTP ' + response.status);
        return response.json();
      })
      .then(function (data) {
        if (!data) return;
        btn.classList.toggle('liked', data.liked);
        btn.setAttribute('aria-pressed', data.liked ? 'true' : 'false');
        btn.querySelector('.like-count').textContent = data.like_count;
      })
      .catch(function () { /* خطای شبکه: بدون تغییر */ })
      .finally(function () {
        btn.dataset.busy = '0';
        btn.classList.remove('busy');
      });
  });
})();
