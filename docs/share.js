"use strict";
(() => {
  const panel = document.querySelector(".share");
  const address = panel.querySelector("#page-url");
  const button = panel.querySelector("button");
  const result = panel.querySelector('[role="status"]');
  const initial = result.textContent;

  address.addEventListener("click", () => address.select());
  panel.addEventListener("toggle", () => {
    if (!panel.open) result.textContent = initial;
  });
  if (!navigator.clipboard?.writeText) return;
  button.hidden = false;
  button.addEventListener("click", async () => {
    try {
      // Share only the published lesson. Never include a student's local answer.
      await navigator.clipboard.writeText(address.value);
      result.textContent = "Link copied. Paste it into your class notes.";
    } catch {
      address.focus();
      address.select();
      result.textContent =
        "Select Copy from your browser menu to copy the link.";
    }
  });
})();
