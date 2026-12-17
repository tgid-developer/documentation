import React from "react";
import { createRoot } from "react-dom/client";
import { Provider as MosaicProvider } from "@stoplight/mosaic";
import { MarkdownViewer } from "@stoplight/markdown-viewer";

const roots = new WeakMap();

// Renderiza markdown com o mesmo componente que o Stoplight usava.
export function renderMarkdown(container, markdown) {
  let root = roots.get(container);
  if (!root) {
    root = createRoot(container);
    roots.set(container, root);
  }
  root.render(
    React.createElement(MosaicProvider, null, React.createElement(MarkdownViewer, { markdown }))
  );
}
