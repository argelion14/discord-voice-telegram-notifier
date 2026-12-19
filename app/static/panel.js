document.querySelectorAll("[data-toggle]").forEach(button => {
  button.addEventListener("click", () => {
    const field = document.getElementById(button.dataset.toggle);
    const show = field.type === "password";
    field.type = show ? "text" : "password";
    button.textContent = show ? "Ocultar" : "Mostrar";
  });
});

document.querySelectorAll("[data-reset]").forEach(button => {
  button.addEventListener("click", () => {
    document.getElementById(button.dataset.reset).value = button.dataset.default;
  });
});
