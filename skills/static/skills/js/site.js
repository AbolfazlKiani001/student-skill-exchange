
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

  /* ---------- بستن پیام‌ها ---------- */
  function dismiss(alertEl) {
    alertEl.style.transition = 'opacity .25s ease, transform .25s ease';
    alertEl.style.opacity = '0';
    alertEl.style.transform = 'translateY(-4px)';
    setTimeout(function () {
      alertEl.remove();
    }, 260);
  }

  document.querySelectorAll('.messages .alert').forEach(function (el) {
    var btn = el.querySelector('.alert-close');

    if (btn) {
      btn.addEventListener('click', function () {
        dismiss(el);
      });
    }

    setTimeout(function () {
      if (document.body.contains(el)) dismiss(el);
    }, 6000);
  });

  /* ---------- نمایش رمز عبور ---------- */
  document.querySelectorAll('.pw-toggle').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var input = btn.parentElement.querySelector('input');
      if (!input) return;

      var show = input.type === 'password';
      input.type = show ? 'text' : 'password';

      btn.setAttribute(
        'aria-label',
        show ? 'مخفی کردن رمز عبور' : 'نمایش رمز عبور'
      );

      var eye = btn.querySelector('.eye');
      var eyeOff = btn.querySelector('.eye-off');

      if (eye) eye.style.display = show ? 'none' : '';
      if (eyeOff) eyeOff.style.display = show ? '' : 'none';
    });
  });

  /* ---------- پیش‌نمایش عکس پروفایل ---------- */
  var fileInput = document.querySelector(
    '[data-file-preview] input[type=file]'
  );

  if (fileInput) {
    var holder = document.querySelector('[data-file-preview]');
    var nameEl = holder.querySelector('.file-name');
    var submit = holder.querySelector('[data-file-submit]');
    var avatar = document.getElementById('profile-avatar');

    fileInput.addEventListener('change', function () {
      var file = fileInput.files && fileInput.files[0];

      if (nameEl) nameEl.textContent = file ? file.name : '';
      if (submit) submit.disabled = !file;

      if (file && avatar && window.FileReader) {
        var reader = new FileReader();

        reader.onload = function (e) {
          var newAvatar = document.createElement('img');
          newAvatar.id = 'profile-avatar';
          newAvatar.className = 'avatar avatar--xl';
          newAvatar.src = e.target.result;
          newAvatar.alt = '';

          avatar.replaceWith(newAvatar);
          avatar = newAvatar;
        };

        reader.readAsDataURL(file);
      }
    });
  }

  /* ---------- پیش‌نمایش زنده تنظیمات پروفایل ---------- */
  var profileForm = document.querySelector('.profile-settings-form');

  if (profileForm) {
    var themeInput = profileForm.querySelector('[name="theme"]');
    var fontInput = profileForm.querySelector('[name="font_size"]');
    var colorInput = profileForm.querySelector('[name="primary_color"]');

    var html = document.documentElement;

    function previewTheme() {
      if (!themeInput) return;

      html.classList.remove(
        'mdui-theme-dark',
        'mdui-theme-light',
        'mdui-theme-auto'
      );

      var theme = themeInput.value;

      if (theme === 'dark') {
        html.classList.add('mdui-theme-dark');
      } else if (theme === 'light') {
        html.classList.add('mdui-theme-light');
      } else {
        html.classList.add('mdui-theme-auto');
      }
    }

    function previewFont() {
      if (!fontInput) return;

      var size = fontInput.value;

      if (['small', 'normal', 'large'].indexOf(size) === -1) {
        size = 'normal';
      }

      html.setAttribute('data-font-size', size);
    }

    function previewColor() {
      if (!colorInput) return;

      var color = colorInput.value;

      if (!/^#[0-9a-fA-F]{6}$/.test(color)) return;

      if (
        window.mdui &&
        typeof window.mdui.setColorScheme === 'function'
      ) {
        window.mdui.setColorScheme(color);
      }
    }

    if (themeInput) {
      themeInput.addEventListener('change', previewTheme);
    }

    if (fontInput) {
      fontInput.addEventListener('change', previewFont);
    }

    if (colorInput) {
      colorInput.addEventListener('input', previewColor);
      colorInput.addEventListener('change', previewColor);
    }
  }

  /* ---------- جستجوی زنده مهارت‌ها ---------- */
  var searchBox = document.querySelector(
    '.live-search[data-search-url]'
  );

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
      var url = searchBox.dataset.searchUrl +
        '?q=' + encodeURIComponent(query);

      if (activeSearch) activeSearch.abort();

      var controller = new AbortController();
      activeSearch = controller;

      searchBox.classList.add('is-loading');

      if (searchStatus) {
        searchStatus.textContent = 'در حال جستجو...';
      }

      fetch(url, {
        method: 'GET',
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'Accept': 'application/json'
        },
        credentials: 'same-origin',
        signal: controller.signal
      })
        .then(function (response) {
          if (!response.ok) {
            throw new Error('HTTP ' + response.status);
          }

          return response.json();
        })
        .then(function (data) {
          if (resultsBox) resultsBox.innerHTML = data.html;

          if (resultsCount) {
            resultsCount.textContent = data.count + ' مورد';
          }

          if (searchStatus) {
            searchStatus.textContent = query
              ? (
                  data.count
                    ? data.count + ' نتیجه پیدا شد.'
                    : 'نتیجه‌ای پیدا نشد.'
                )
              : data.count + ' مهارت نمایش داده می‌شود.';
          }
        })
        .catch(function (error) {
          if (error.name !== 'AbortError' && searchStatus) {
            searchStatus.textContent =
              'جستجو انجام نشد. اتصال سرور را بررسی کنید.';
          }
        })
        .finally(function () {
          if (activeSearch === controller) {
            searchBox.classList.remove('is-loading');
          }
        });
    }

    if (searchInput) {
      searchInput.addEventListener('input', function () {
        if (clearButton) {
          clearButton.hidden = !searchInput.value;
        }

        clearTimeout(searchTimer);
        searchTimer = setTimeout(runSkillSearch, 300);
      });
    }

    if (clearButton) {
      clearButton.addEventListener('click', function () {
        searchInput.value = '';
        clearButton.hidden = true;

        clearTimeout(searchTimer);
        runSkillSearch();
        searchInput.focus();
      });
    }
  }

  /* ---------- لایک با AJAX ---------- */
  var csrfMeta = document.querySelector('meta[name="csrf-token"]');
  var csrfToken = csrfMeta
    ? csrfMeta.getAttribute('content')
    : '';

  var HEART =
    '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">' +
    '<path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 ' +
    '2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09 ' +
    '1.09-1.28 2.76-2.09 4.5-2.09 ' +
    '3.08 0 5.5 2.42 5.5 5.5 ' +
    '0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/>' +
    '</svg>';

  var toast = null;
  var toastTimer = null;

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

    toastTimer = setTimeout(function () {
      toast.classList.remove('show');
    }, 2500);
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
        if (response.status === 403) {
          showLoginToast();
          return null;
        }

        if (!response.ok) {
          throw new Error('HTTP ' + response.status);
        }

        return response.json();
      })
      .then(function (data) {
        if (!data) return;

        btn.classList.toggle('liked', data.liked);

        btn.setAttribute(
          'aria-pressed',
          data.liked ? 'true' : 'false'
        );

        var count = btn.querySelector('.like-count');

        if (count) {
          count.textContent = data.like_count;
        }
      })
      .catch(function () {
        /* خطای شبکه: بدون تغییر */
      })
      .finally(function () {
        btn.dataset.busy = '0';
        btn.classList.remove('busy');
      });
  });

})();
