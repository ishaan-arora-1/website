(function () {
  var faqTriggers = document.querySelectorAll("[data-faq-trigger]");
  faqTriggers.forEach(function (trigger) {
    trigger.addEventListener("click", function () {
      var wrapper = trigger.closest(".faq-item");
      if (wrapper) wrapper.classList.toggle("open");
    });
  });

  var popup = document.querySelector("[data-email-popup]");
  var closePopup = document.querySelector("[data-email-popup-close]");
  if (popup && !localStorage.getItem("brand_email_popup_closed")) {
    setTimeout(function () {
      popup.classList.add("show");
    }, 1800);
  }
  if (closePopup) {
    closePopup.addEventListener("click", function () {
      popup.classList.remove("show");
      localStorage.setItem("brand_email_popup_closed", "1");
    });
  }

  document.querySelectorAll("[data-wishlist-toggle]").forEach(function (button) {
    button.addEventListener("click", function () {
      var handle = button.getAttribute("data-product-handle");
      if (!handle) return;
      var wishlist = JSON.parse(localStorage.getItem("brand_wishlist") || "[]");
      if (wishlist.indexOf(handle) >= 0) {
        wishlist = wishlist.filter(function (h) {
          return h !== handle;
        });
        button.textContent = "Add to wishlist";
      } else {
        wishlist.push(handle);
        button.textContent = "Wishlisted";
      }
      localStorage.setItem("brand_wishlist", JSON.stringify(wishlist));
    });
  });

  document.querySelectorAll("[data-shipping-estimator]").forEach(function (form) {
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      var output = form.querySelector("[data-shipping-output]");
      var country = form.querySelector("[name='country']").value;
      var postal = form.querySelector("[name='postal_code']").value;
      if (!output) return;

      if (window.BrandSiteConfig && window.BrandSiteConfig.shippingEstimatorMode === "api") {
        try {
          var response = await fetch("/apps/shipping-estimator", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ country: country, postal_code: postal })
          });
          var payload = await response.json();
          output.textContent = payload.message || "Live rates received.";
          return;
        } catch (error) {
          output.textContent = "Live carrier rates unavailable. Showing fallback estimate.";
        }
      }

      var domestic = country.toLowerCase() === "india";
      output.textContent = domestic
        ? "Estimated shipping: INR 450 to INR 1,200. Delivery in " + window.BrandSiteConfig.domesticDelivery + "."
        : "Estimated shipping: USD 45 to USD 180. Delivery in " + window.BrandSiteConfig.internationalDelivery + ".";
    });
  });
})();
