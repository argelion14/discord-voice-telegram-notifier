"use strict";
const one = (selector, root = document) => root.querySelector(selector);
const all = (selector, root = document) => [...root.querySelectorAll(selector)];
const listen = (selector, type, fn) => one(selector)?.addEventListener(type, fn);
const menu = one("#menu");
const trigger = one("#menu-trigger");
const tabs = all('[role="tab"]');
const panels = all('[role="tabpanel"], section.account');
const changes = new Set();
const feeds = new Map();
let active;
let submitting = false;

function clean(except) {
  const others = [...changes].filter(form => form !== except);
  if (!others.length) return true;
  if (!confirm(t("Hay cambios sin guardar. ¿Descartarlos?"))) return false;
  for (const form of others) {
    form.reset();
    const upload = one("#avatar", form);
    if (upload) { upload.setCustomValidity(""); one('[name="avatar"]', form).value = ""; }
    all("textarea", form).forEach(preview);
    changes.delete(form);
  }
  return true;
}

document.addEventListener("input", e => {
  const form = e.target.closest("form[data-watch]");
  if (form && !e.target.matches(".language")) changes.add(form);
});
document.addEventListener("submit", e => {
  if (e.defaultPrevented) return;
  if (!clean(e.target)) return e.preventDefault();
  submitting = true;
});
window.addEventListener("beforeunload", e => {
  if (changes.size && !submitting) {
    e.preventDefault();
    e.returnValue = "";
  }
});
window.addEventListener("pageshow", e => {
  submitting = false;
  if (e.persisted) location.reload();
});

function showMenu(open) {
  if (!menu) return;
  menu.hidden = !open;
  trigger.setAttribute("aria-expanded", String(open));
  if (open) one('[role="menuitem"]', menu).focus();
}
trigger?.addEventListener("click", () => showMenu(menu.hidden));
document.addEventListener("click", e => {
  if (!trigger?.contains(e.target)) showMenu(false);
});
document.addEventListener("focusin", e => {
  if (!e.target.closest(".user")) showMenu(false);
});
document.addEventListener("keydown", e => {
  if (!menu || menu.hidden) return;
  if (e.key === "Escape") {
    showMenu(false);
    trigger.focus();
  } else if (["ArrowUp","ArrowDown","Home","End"].includes(e.key)) {
    e.preventDefault();
    const items = all('[role="menuitem"]', menu);
    const i = items.indexOf(document.activeElement);
    const next = e.key === "Home" ? 0 : e.key === "End" ? -1 : (i + (e.key === "ArrowUp" ? -1 : 1)) % items.length;
    items.at(next).focus();
  }
});

function display() {
  if (!panels.length) return;
  const id = ({ "#config":"connections", "#account":"profile" })[location.hash] || location.hash.slice(1);
  const target = panels.find(p => p.id === id) || panels[0];
  if (active && target !== active && !clean()) {
    history.replaceState(null, "", "#" + active.id);
    return;
  }
  active = target;
  for (const panel of panels) panel.hidden = panel !== active;
  for (const tab of tabs) {
    const selected = tab.hash === "#" + active.id;
    tab.setAttribute("aria-selected", String(selected));
    tab.tabIndex = selected || (active.classList.contains("account") && tab === tabs[0]) ? 0 : -1;
    if (selected) tab.scrollIntoView({block:"nearest", inline:"nearest"});
  }
  const feed = feeds.get(active.id);
  if (feed && !feed.loaded) feed.load(1);
  window.scrollTo(0, 0);
}
for (const tab of tabs) {
  tab.addEventListener("keydown", e => {
    const i = tabs.indexOf(tab);
    const next = {ArrowLeft:i-1, ArrowRight:(i+1)%tabs.length, Home:0, End:-1}[e.key];
    if (typeof next !== "number") return;
    e.preventDefault();
    tabs.at(next).focus();
    tabs.at(next).click();
  });
}
for (const link of all('a[href^="#"]')) {
  link.addEventListener("click", e => {
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    if (location.hash !== link.hash && (active?.id === link.hash.slice(1) || clean())) {
      history.pushState(null, "", link.hash);
      display();
    }
  });
}
window.addEventListener("hashchange", display);

for (const root of all("[data-feed]")) {
  const name = root.dataset.feed;
  const form = one("form", root);
  const status = one('[role="status"]', root);
  const [prev,next] = all(".pager button", root);
  const body = one("tbody", root);
  const query = () => new URLSearchParams(new FormData(form));
  let page = 1;
  let request = 0;
  const feed = {loaded:false, async load(number) {
    const current = ++request;
    feed.loaded = true;
    prev.disabled = next.disabled = true;
    status.textContent = t("Cargando…");
    const params = query();
    params.set("page", number);
    try {
      const response = await fetch("/api/" + name + "?" + params);
      if (response.status === 401) return location.reload();
      if (!response.ok) throw Error();
      const data = await response.json();
      if (request !== current) return;
      page = data.page;
      body.replaceChildren();
      for (const row of data.rows) {
        const tr = body.insertRow();
        row.forEach(value => tr.insertCell().textContent = value);
      }
      prev.disabled = page <= 1;
      next.disabled = page * 20 >= data.total;
      status.textContent = data.total ? page + " / " + Math.ceil(data.total/20) + " · " + data.total : t("Sin resultados");
    } catch {
      if (request === current) {
        feed.loaded = false;
        status.textContent = t("No se pudo cargar. Vuelve a intentarlo.");
      }
    }
  }};
  feeds.set(name, feed);
  form.addEventListener("submit", e => {e.preventDefault(); feed.load(1);});
  form.addEventListener("change", () => feed.load(1));
  one("a", form)?.addEventListener("click", e => {
    e.currentTarget.href = "/api/history?export=true&" + query();
  });
  prev.onclick = () => feed.load(page-1);
  next.onclick = () => feed.load(page+1);
}
display();

function preview(input) {
  const sample = {user:"Alex", channel:"General", from_channel:"General", to_channel:"Gaming", guild:"Voz", time:"18:45"};
  input.nextElementSibling.textContent = input.value.replace(/\{(\w+)\}/g, (match, key) => Object.hasOwn(sample, key) ? sample[key] : match);
}
for (const field of all("textarea")) {
  preview(field);
  field.addEventListener("input", () => preview(field));
}
for (const b of all("[data-reset]")) b.onclick = () => {
  const field = document.getElementById(b.dataset.reset);
  field.value = b.dataset.default;
  field.dispatchEvent(new Event("input", {bubbles:true}));
};
for (const b of all("[data-toggle]")) b.onclick = () => {
  const input = document.getElementById(b.dataset.toggle);
  input.type = input.type === "password" ? "text" : "password";
  b.textContent = t(input.type === "text" ? "Ocultar" : "Mostrar");
};
for (const b of all("[data-copy]")) b.onclick = async () => {
  const node = document.getElementById(b.dataset.copy);
  try {
    await navigator.clipboard.writeText(node.textContent);
    b.textContent = t("Copiado");
  } catch {
    window.getSelection()?.selectAllChildren(node);
    b.textContent = t("Usa Ctrl+C");
  }
  setTimeout(() => b.textContent = t("Copiar"), 2500);
};
listen("#download", "click", () => {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([one("#codes").textContent], {type:"text/plain"}));
  link.download = "voz-recovery.txt";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 5000);
});
listen("#recovery", "click", e => {
  const code = one("#code");
  const recovery = code.inputMode === "numeric";
  code.inputMode = recovery ? "text" : "numeric";
  code.value = "";
  one("#method").textContent = t(recovery ? "Código de recuperación" : "Código de seis dígitos");
  e.target.textContent = t(recovery ? "Usar TOTP" : "Usar un código de recuperación");
  code.focus();
});
listen("#avatar", "change", e => {
  const input = e.target;
  const form = input.form;
  const file = input.files[0];
  one('[name="avatar"]', form).value = "";
  input.setCustomValidity("");
  if (!file) return;
  if (file.size > 1048576 || !["image/png","image/jpeg","image/webp"].includes(file.type)) {
    input.setCustomValidity(t("Selecciona PNG, JPG o WebP de hasta 1 MB."));
    return input.reportValidity();
  }
  const reader = new FileReader();
  input.setCustomValidity(t("Cargando…"));
  reader.onload = () => {
    if (input.files[0] !== file) return;
    one('[name="avatar"]', form).value = reader.result.split(",")[1];
    input.setCustomValidity("");
  };
  reader.onerror = () => input.setCustomValidity(t("No se pudo cargar. Vuelve a intentarlo."));
  reader.readAsDataURL(file);
});
listen("#theme", "click", () => {
  const theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  localStorage.setItem("voz-theme", theme);
  document.documentElement.dataset.theme = theme;
});
for (const select of all(".language")) {
  select.value = lang;
  select.onchange = () => {
    if (!clean()) {select.value = lang; return;}
    localStorage.setItem("voz-language", select.value);
    if (one("#codes, #secret")) translate(select.value);
    else location.reload();
  };
}
translate(lang);
