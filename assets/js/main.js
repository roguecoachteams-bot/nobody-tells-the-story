/* Nobody Tells the Story — minimal, dependency-free interactions. */
(function () {
  "use strict";

  // --- Header: solid on scroll, transparent over hero ---
  var header = document.getElementById("siteHeader");
  var overHero = header && header.classList.contains("is-over-hero");
  function onScroll() {
    if (!header) return;
    var y = window.scrollY || window.pageYOffset;
    if (y > 24) {
      header.classList.add("scrolled");
      header.classList.remove("is-over-hero");
    } else {
      header.classList.remove("scrolled");
      if (overHero) header.classList.add("is-over-hero");
    }
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // --- Mobile menu toggle ---
  var toggle = document.getElementById("navToggle");
  var nav = document.getElementById("primaryNav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    nav.addEventListener("click", function (e) {
      if (e.target.tagName === "A") {
        nav.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  // --- Scroll reveals (fade + rise), respecting reduced motion ---
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var items = document.querySelectorAll(".reveal");
  if (reduce || !("IntersectionObserver" in window)) {
    items.forEach(function (el) { el.classList.add("in"); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("in");
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -8% 0px" });
    items.forEach(function (el) { io.observe(el); });
  }
})();
