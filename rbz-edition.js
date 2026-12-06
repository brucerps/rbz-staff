/* RBZ Mercury EV Tech edition.
   Runs on top of the shared portal code: keeps attendance, trips with selfies, km tracking,
   collections, tasks, HR and payroll, and removes the agency-only parts (sales pipeline, leads,
   calling queue, quotations, website enquiries, Maya). */
(function () {
  "use strict";
  var HIDE = ["spipe", "scall", "sver", "sleads", "sfup", "squote", "senq", "steam", "haccess"];
  var LOGO = "<span class=rbz-logo><img src='logo-rbz.svg' width=34 height=34 alt=''>RBZ Mercury</span>";

  /* roles that make sense at an EV company; the keys match the database role names */
  try {
    ROLES = [["field_sales", "Field sales"], ["collections", "Field collections"], ["department_head", "Department head"],
      ["account_manager", "Dealer / account manager"], ["finance", "Finance"], ["hr", "HR"], ["admin", "Admin (owner)"]];
  } catch (e) {}

  function clean() {
    document.querySelectorAll("#nav a[data-s]").forEach(function (a) { if (HIDE.indexOf(a.dataset.s) >= 0) a.remove(); });
    document.querySelectorAll(".subtabs button[data-s]").forEach(function (b) { if (HIDE.indexOf(b.dataset.s) >= 0) b.remove(); });
    document.querySelectorAll(".logo").forEach(function (l) { if (!l.querySelector(".rbz-logo")) l.innerHTML = LOGO; });
    var f = document.getElementById("mayaFab"); if (f) f.hidden = true;
    var b = document.getElementById("mayaBox"); if (b) b.hidden = true;
  }

  function wrapNav() {
    if (typeof window.nav !== "function" || window.nav.rbz) return;
    var orig = window.nav;
    window.nav = function () { var r = orig.apply(this, arguments); clean(); return r; };
    window.nav.rbz = 1;
  }

  /* agency sections never open, even from an old link */
  function wrapShow() {
    if (typeof window.show !== "function" || window.show.rbz) return;
    var orig = window.show;
    window.show = function (s) { if (HIDE.indexOf(s) >= 0) s = "dash"; return orig.apply(this, arguments.length ? [s].concat([].slice.call(arguments, 1)) : arguments); };
    window.show.rbz = 1;
  }

  function boot() { wrapNav(); wrapShow(); clean(); }
  boot();
  document.addEventListener("DOMContentLoaded", boot);
  new MutationObserver(function () { clean(); }).observe(document.documentElement, { childList: true, subtree: true });
})();
