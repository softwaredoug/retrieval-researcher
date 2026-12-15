function matrixRows(table) {
  return [...table.tBodies[0].rows].map(row => [...row.cells]);
}

// Derive full-precision A from the scores already in the slide. The visible
// weights are rounded, but O was computed before rounding.
const scoreMatrix = document.querySelector("[data-attention-scores]");
const queryMatrix = scoreMatrix.closest("[data-matrix-product]").querySelector(".matrix");
const keyWidth = matrixRows(queryMatrix)[0].length;
const fullWeights = matrixRows(scoreMatrix).map(row => {
  const exp = row.map(cell => Math.exp(Number(cell.textContent) / Math.sqrt(keyWidth)));
  const sum = exp.reduce((total, value) => total + value, 0);
  return exp.map(value => value / sum);
});

for (const inspector of document.querySelectorAll("[data-product-inspector]")) {
  const readout = document.createElement("div");
  readout.className = "product-readout";
  const axes = document.createElement("p");
  const rowLabel = document.createElement("span");
  const columnLabel = document.createElement("span");
  rowLabel.className = "product-row-label";
  columnLabel.className = "product-column-label";
  axes.append(rowLabel, " · ", columnLabel);
  const equation = document.createElement("code");
  readout.append(axes, equation);
  inspector.append(readout);

  let hovered, focused, shown;
  const isVisible = entry => entry && getComputedStyle(entry.button).visibility === "visible";

  function update() {
    if (!isVisible(hovered)) hovered = undefined;
    if (!isVisible(focused)) focused = undefined;
    const entry = hovered ?? focused;
    if (entry === shown) return;
    shown?.operands.forEach(cell => cell.removeAttribute("data-product-axis"));
    shown?.cell.removeAttribute("data-product-selected");
    shown = entry;
    inspector.toggleAttribute("data-inspecting", Boolean(entry));
    if (!entry) return;

    entry.row.forEach(cell => cell.dataset.productAxis = "row");
    entry.column.forEach(cell => cell.dataset.productAxis = "column");
    entry.cell.setAttribute("data-product-selected", "");
    rowLabel.textContent = entry.rowLabel;
    columnLabel.textContent = entry.columnLabel;
    equation.textContent = entry.formula;
  }

  for (const product of inspector.querySelectorAll("[data-matrix-product]")) {
    const [left, right, result] = product.querySelectorAll(".matrix");
    const leftRows = matrixRows(left);
    const rightRows = matrixRows(right);
    const name = table => table.caption.querySelector("strong").textContent;
    const usesSoftmax = left.hasAttribute("data-product-softmax");

    matrixRows(result).forEach((row, i) => row.forEach((cell, j) => {
      const rowCells = leftRows[i];
      const column = rightRows.map(row => row[j]);
      const value = cell.textContent.trim();
      const terms = rowCells.map((leftCell, k) => {
        const a = usesSoftmax ? fullWeights[i][k].toFixed(6) : leftCell.textContent.trim();
        return `${a} × ${column[k].textContent.trim()}`;
      });
      const formula = `${terms.join(" + ")} ${usesSoftmax ? "≈" : "="} ${value}`;
      const rowLabel = `${name(left)} row ${i + 1}${usesSoftmax ? " (6 decimals)" : ""}`;
      const columnLabel = `${name(right)} column ${j + 1}`;
      const button = document.createElement("button");
      button.type = "button";
      button.className = "product-cell";
      button.setAttribute("aria-label", `${name(result)}, row ${i + 1}, column ${j + 1}. ${rowLabel} times ${columnLabel}: ${formula}`);
      // The value stays plain, editable HTML in the source slide.
      button.append(...cell.childNodes);
      cell.append(button);
      const entry = { button, cell, row: rowCells, column, operands: [...rowCells, ...column], rowLabel, columnLabel, formula };

      button.addEventListener("pointerenter", event => {
        if (event.pointerType === "touch") return;
        hovered = entry;
        update();
      });
      button.addEventListener("pointerleave", () => {
        if (hovered === entry) hovered = undefined;
        update();
      });
      button.addEventListener("focus", () => {
        hovered = undefined;
        focused = entry;
        update();
      });
      button.addEventListener("blur", () => {
        if (focused === entry) focused = undefined;
        update();
      });
      button.addEventListener("pointerdown", event => {
        if (event.pointerType !== "mouse") return;
        event.preventDefault();
        focused?.button.blur();
      });
      button.addEventListener("click", event => {
        if (event.pointerType !== "mouse") button.focus({ preventScroll: true });
      });
    }));
  }

  // A step can hide the inspected cell or swap in a different projection
  // without a pointer event. Clear the old calculation in either case.
  new MutationObserver(update).observe(inspector, {
    subtree: true, attributes: true, attributeFilter: ["data-unrevealed"],
  });
}
