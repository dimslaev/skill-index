#!/usr/bin/env node
/** @license MIT */
/// <reference types="node" />
import React from "react";

const url = "http://example.com/*not*/";
const re = /\/\/ not a comment|\/* nor this/g;
const tpl = `// in a template ${url} /* still text */`;

/** Root component. */
export function App() {
  // eslint-disable-next-line no-console
  console.log(re, tpl);
  return (
    <div>
      // jsx text, not a comment
      {/* Rendered by the router. */}
      <a href="https://example.com">/* text */</a>
    </div>
  );
}

// @ts-expect-error kept
const n: number = "x";
// TODO: kept
export default n;
