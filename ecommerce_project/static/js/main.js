/* ─────────────────────────────────────────
   ShopNest – Main JS
   ───────────────────────────────────────── */

document.addEventListener('DOMContentLoaded', () => {

  // ── Auto-dismiss alerts after 5 s ──
  document.querySelectorAll('.alert.alert-dismissible').forEach(el => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(el);
      bsAlert && bsAlert.close();
    }, 5000);
  });

  // ── AJAX: Add to Cart ──
  document.querySelectorAll('.add-to-cart-form').forEach(form => {
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const btn = form.querySelector('button[type="submit"]');
      const original = btn.innerHTML;
      btn.disabled = true;
      btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>Adding…';

      try {
        const res = await fetch(form.action, {
          method: 'POST',
          body: new FormData(form),
          headers: { 'X-Requested-With': 'XMLHttpRequest' }
        });
        const data = await res.json();

        if (data.success) {
          showToast(data.message, 'success');
          updateCartBadge(data.cart_count);
          btn.innerHTML = '<i class="bi bi-check-lg me-1"></i>Added!';
          setTimeout(() => { btn.innerHTML = original; btn.disabled = false; }, 1500);
        } else {
          showToast(data.message, 'danger');
          btn.innerHTML = original;
          btn.disabled = false;
        }
      } catch {
        btn.innerHTML = original;
        btn.disabled = false;
      }
    });
  });

  // ── AJAX: Wishlist Toggle ──
  document.querySelectorAll('.wishlist-btn').forEach(btn => {
    btn.closest('form').addEventListener('submit', async e => {
      e.preventDefault();
      const form = e.currentTarget;
      const icon = form.querySelector('i');

      try {
        const res = await fetch(form.action, {
          method: 'POST',
          body: new FormData(form),
          headers: { 'X-Requested-With': 'XMLHttpRequest' }
        });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, data.action === 'added' ? 'success' : 'info');
          if (icon) icon.className = data.action === 'added' ? 'bi bi-heart-fill text-danger' : 'bi bi-heart text-danger';
          updateWishlistBadge(data.wishlist_count);
        }
      } catch (err) {
        console.error(err);
      }
    });
  });

  // ── Update Cart Badges ──
  function updateCartBadge(count) {
    document.querySelectorAll('.cart-badge').forEach(el => {
      el.textContent = count;
      el.style.display = count > 0 ? 'inline' : 'none';
    });
  }

  function updateWishlistBadge(count) {
    document.querySelectorAll('.wishlist-badge').forEach(el => {
      el.textContent = count;
      el.style.display = count > 0 ? 'inline' : 'none';
    });
  }

  // ── Toast Notification ──
  function showToast(message, type = 'success') {
    // Create container if absent
    let container = document.getElementById('toast-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'toast-container';
      container.className = 'position-fixed bottom-0 end-0 p-3';
      container.style.zIndex = '11000';
      document.body.appendChild(container);
    }

    const id = 'toast-' + Date.now();
    const iconMap = { success: 'check-circle-fill', danger: 'exclamation-triangle-fill', info: 'info-circle-fill', warning: 'exclamation-circle-fill' };
    const colorMap = { success: 'text-success', danger: 'text-danger', info: 'text-primary', warning: 'text-warning' };

    container.insertAdjacentHTML('beforeend', `
      <div id="${id}" class="toast align-items-center border-0 shadow" role="alert">
        <div class="d-flex">
          <div class="toast-body d-flex align-items-center gap-2">
            <i class="bi bi-${iconMap[type] || 'info-circle-fill'} ${colorMap[type] || ''}"></i>
            ${message}
          </div>
          <button type="button" class="btn-close me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
      </div>
    `);

    const toastEl = document.getElementById(id);
    const toast = new bootstrap.Toast(toastEl, { delay: 3500 });
    toast.show();
    toastEl.addEventListener('hidden.bs.toast', () => toastEl.remove());
  }

  // ── Quantity Spinner (product detail) ──
  window.changeQty = (delta) => {
    const input = document.getElementById('qty');
    if (!input) return;
    const val = Math.max(1, Math.min(parseInt(input.max || 999), parseInt(input.value || 1) + delta));
    input.value = val;
  };

  // ── Image Gallery – main image swap ──
  document.querySelectorAll('.thumbnail-img').forEach(img => {
    img.addEventListener('click', () => {
      const main = document.getElementById('mainImage');
      if (main) {
        main.src = img.src;
        document.querySelectorAll('.thumbnail-img').forEach(t => t.classList.remove('border-primary'));
        img.classList.add('border-primary');
      }
    });
  });

  // ── Cart: Qty update on input change ──
  document.querySelectorAll('.qty-input').forEach(input => {
    input.addEventListener('change', () => {
      input.closest('form').submit();
    });
  });

  // ── Search: auto-submit on clear ──
  const searchInput = document.querySelector('input[type="search"][name="q"]');
  if (searchInput) {
    searchInput.addEventListener('search', () => {
      if (!searchInput.value) searchInput.closest('form').submit();
    });
  }

  // ── Confirm on destructive actions ──
  document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', e => {
      if (!confirm(el.dataset.confirm)) e.preventDefault();
    });
  });

  // ── Back to Top Button ──
  const backToTop = document.createElement('button');
  backToTop.id = 'backToTop';
  backToTop.className = 'btn btn-primary rounded-circle shadow position-fixed';
  backToTop.style.cssText = 'bottom:24px;right:24px;width:44px;height:44px;display:none;z-index:1000;padding:0;';
  backToTop.innerHTML = '<i class="bi bi-arrow-up"></i>';
  backToTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  document.body.appendChild(backToTop);

  window.addEventListener('scroll', () => {
    backToTop.style.display = window.scrollY > 400 ? 'flex' : 'none';
    backToTop.style.alignItems = 'center';
    backToTop.style.justifyContent = 'center';
  });

});
