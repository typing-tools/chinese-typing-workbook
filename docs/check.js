"use strict";
const model = document.getElementById("model");
const entry = document.getElementById("entry");
const statusLine = document.getElementById("feedback");
const message = statusLine.textContent;
const expected = Array.from(model.textContent.normalize("NFC"));
function label(c) {
  return c === " " ? "a space" : "“" + c + "”";
}
function compare() {
  const actual = Array.from(entry.value.normalize("NFC"));
  const pos = expected.findIndex((ch, i) => actual[i] !== ch);
  if (!actual.length) {
    statusLine.textContent =
      "Try the first character, " + label(expected[0]) + ".";
  } else if (pos < 0) {
    statusLine.textContent =
      actual.length === expected.length
        ? "Exact match. Try the question below."
        : "There is extra text after the last character.";
  } else if (actual[pos] === undefined) {
    statusLine.textContent =
      "So far so good. Next comes " + label(expected[pos]) + ".";
  } else {
    statusLine.textContent =
      "At position " +
      (pos + 1) +
      ", the model has " +
      label(expected[pos]) +
      ". Your line has " +
      label(actual[pos]) +
      ".";
  }
}
document.getElementById("compare").addEventListener("click", compare);
document.getElementById("clear").addEventListener("click", () => {
  entry.value = "";
  statusLine.textContent = message;
  entry.focus();
});
entry.addEventListener("input", () => {
  if (statusLine.textContent !== message) statusLine.textContent = message;
});
document.getElementById("check").hidden = false;
