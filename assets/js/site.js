// Shared behaviour for all Sagsmaa pages: language switch, footer year, active TOC link.
// The initial language is chosen by an inline script in <head> so the page never flashes.
(function () {
  var root = document.documentElement;

  var year = document.getElementById("year");
  if (year) year.textContent = new Date().getFullYear();

  var buttons = document.querySelectorAll("[data-set-lang]");
  function apply(lang) {
    root.lang = lang;
    var title = root.getAttribute("data-title-" + lang);
    if (title) document.title = title;
    buttons.forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.setLang === lang));
    });
    try { localStorage.setItem("sagsmaa-lang", lang); } catch (e) {}
  }
  buttons.forEach(function (b) {
    b.addEventListener("click", function () {
      apply(b.dataset.setLang);
      var url = new URL(location.href);
      url.searchParams.set("lang", b.dataset.setLang);
      url.hash = "";
      history.replaceState(null, "", url);
    });
  });
  apply(root.lang === "en" ? "en" : "mn");

  // Carry the chosen language across links between our own pages.
  document.querySelectorAll("a[data-keep-lang]").forEach(function (a) {
    a.addEventListener("click", function () {
      var url = new URL(a.href, location.href);
      url.searchParams.set("lang", root.lang);
      a.href = url.toString();
    });
  });

  // Highlight the current section in the table of contents.
  if (!("IntersectionObserver" in window)) return;
  var links = document.querySelectorAll(".toc a");
  var byId = {};
  links.forEach(function (a) { byId[a.getAttribute("href").slice(1)] = a; });
  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      links.forEach(function (a) { a.classList.remove("active"); });
      var link = byId[entry.target.id];
      if (link) link.classList.add("active");
    });
  }, { rootMargin: "0px 0px -70% 0px" });
  document.querySelectorAll("main section[id]").forEach(function (s) { observer.observe(s); });
})();
