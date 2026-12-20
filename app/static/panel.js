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

const copyCommand = document.getElementById("copy-command");
copyCommand?.addEventListener("click", async () => {
  const command = document.getElementById("upgrade-command");
  try {
    await navigator.clipboard.writeText(command.textContent);
    copyCommand.textContent = "Copiado";
  } catch {
    window.getSelection()?.selectAllChildren(command);
    copyCommand.textContent = "Usa Ctrl+C";
  }
  setTimeout(() => { copyCommand.textContent = "Copiar"; }, 2500);
});
