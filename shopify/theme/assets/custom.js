(function () {
  'use strict';

  // ---------------------------------------------------------------------
  // Email capture popup
  // ---------------------------------------------------------------------
  function initEmailPopup() {
    var popup = document.querySelector('[data-email-popup]');
    if (!popup) return;

    var overlay = popup.querySelector('[data-email-popup-overlay]');
    var modal = popup.querySelector('[data-email-popup-modal]');
    var closeButtons = popup.querySelectorAll('[data-email-popup-close]');
    var dismissKey = 'jmm_email_popup_dismissed';
    var delayMs = parseInt(popup.getAttribute('data-delay-ms'), 10) || 4000;

    // A successful signup counts as a permanent dismissal — otherwise the
    // popup reappears on the very next page load for someone who just joined.
    if (popup.querySelector('[data-email-popup-posted]')) {
      localStorage.setItem(dismissKey, '1');
      return;
    }
    if (localStorage.getItem(dismissKey)) return;

    function open() {
      if (overlay) overlay.classList.add('is-open');
      if (modal) modal.classList.add('is-open');
    }

    function close() {
      if (overlay) overlay.classList.remove('is-open');
      if (modal) modal.classList.remove('is-open');
      localStorage.setItem(dismissKey, '1');
    }

    closeButtons.forEach(function (btn) {
      btn.addEventListener('click', close);
    });
    if (overlay) overlay.addEventListener('click', close);
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && modal && modal.classList.contains('is-open')) close();
    });

    window.setTimeout(open, delayMs);
  }

  // ---------------------------------------------------------------------
  // Shipping estimator (fallback mode — live API mode is documented in
  // docs/integration-placeholders.md for whoever wires up a real
  // Shiprocket/DHL/FedEx rate endpoint later)
  // ---------------------------------------------------------------------
  var DOMESTIC_ALIASES = ['india', 'in', 'ind', 'bharat', 'भारत'];

  function isDomestic(country) {
    return DOMESTIC_ALIASES.indexOf(country) !== -1;
  }

  function fallbackMessage(country, domesticWindow, internationalWindow) {
    return isDomestic(country)
      ? 'Estimated delivery: ' + domesticWindow + '.'
      : 'Estimated delivery: ' + internationalWindow + ' (customs/import duties apply — see note below).';
  }

  function initShippingEstimator() {
    var forms = document.querySelectorAll('[data-shipping-estimator-form]');
    if (!forms.length) return;

    forms.forEach(function (form) {
      var resultEl = form.querySelector('[data-shipping-estimator-result]');
      var countryInput = form.querySelector('[name="country"]');
      var domesticWindow = form.getAttribute('data-domestic-window') || '7-10 days across India';
      var internationalWindow = form.getAttribute('data-international-window') || '15-21 days international shipping';
      var mode = form.getAttribute('data-mode') || 'fallback';
      var endpoint = form.getAttribute('data-endpoint') || '';

      form.addEventListener('submit', function (event) {
        event.preventDefault();
        var rawCountry = (countryInput && countryInput.value) || '';
        var country = rawCountry.trim().toLowerCase();

        if (!country) {
          resultEl.textContent = 'Enter a country to see an estimated delivery window.';
          return;
        }

        if (mode !== 'api' || !endpoint) {
          resultEl.textContent = fallbackMessage(country, domesticWindow, internationalWindow);
          return;
        }

        // Live API mode — the endpoint is a Shopify app proxy backed by
        // Shiprocket (India) / DHL / FedEx. Expected JSON response shape:
        //   { "rate": "₹450", "eta": "6-9 days" }
        // Any failure degrades to the fallback delivery windows rather than
        // leaving the customer with no answer.
        resultEl.textContent = 'Checking live rates…';

        var params = new URLSearchParams({
          country: rawCountry.trim(),
          grams: form.getAttribute('data-grams') || '0',
        });
        var variantId = form.getAttribute('data-variant-id');
        if (variantId) params.set('variant_id', variantId);

        fetch(endpoint + '?' + params.toString(), {
          headers: { Accept: 'application/json' },
        })
          .then(function (response) {
            if (!response.ok) throw new Error('Rate lookup failed: ' + response.status);
            return response.json();
          })
          .then(function (data) {
            if (!data || (!data.rate && !data.eta)) throw new Error('Empty rate response');
            var parts = [];
            if (data.rate) parts.push('Shipping from ' + data.rate);
            if (data.eta) parts.push('estimated delivery ' + data.eta);
            var message = parts.join(' — ') + '.';
            if (!isDomestic(country)) {
              message += ' Customs/import duties apply — see note below.';
            }
            resultEl.textContent = message;
          })
          .catch(function () {
            resultEl.textContent = fallbackMessage(country, domesticWindow, internationalWindow);
          });
      });
    });
  }

  // ---------------------------------------------------------------------
  // Wishlist (localStorage) — restores saved state on load, unlike the
  // earlier version which always showed "Add to wishlist" regardless of
  // whether the product was already saved.
  // ---------------------------------------------------------------------
  function initWishlist() {
    var buttons = document.querySelectorAll('[data-wishlist-toggle]');
    if (!buttons.length) return;

    var storageKey = 'jmm_wishlist';

    function getWishlist() {
      try {
        return JSON.parse(localStorage.getItem(storageKey)) || [];
      } catch (e) {
        return [];
      }
    }

    function setWishlist(list) {
      localStorage.setItem(storageKey, JSON.stringify(list));
    }

    function render(button, saved) {
      button.setAttribute('aria-pressed', saved ? 'true' : 'false');
      button.textContent = saved
        ? (button.getAttribute('data-label-saved') || 'Saved to wishlist')
        : (button.getAttribute('data-label-default') || 'Add to wishlist');
    }

    buttons.forEach(function (button) {
      var handle = button.getAttribute('data-product-handle');
      if (!handle) return;

      var wishlist = getWishlist();
      render(button, wishlist.indexOf(handle) !== -1);

      button.addEventListener('click', function () {
        var current = getWishlist();
        var index = current.indexOf(handle);
        var nowSaved;

        if (index === -1) {
          current.push(handle);
          nowSaved = true;
        } else {
          current.splice(index, 1);
          nowSaved = false;
        }

        setWishlist(current);
        render(button, nowSaved);
      });
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    initEmailPopup();
    initShippingEstimator();
    initWishlist();
  });
})();
