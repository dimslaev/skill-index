#!/usr/bin/env node
/** @license MIT */
/// <reference types="node" />
import React from "react";

// narration that should be listed
const url = "http://example.com/*not*/"; // trailing comment listed
const re = /\/\/ not a comment|\/* nor this/g;
const tpl = `// in a template ${url /* inside an expression, listed */} /* still text */`;

/**
 * Doc comment, listed for review.
 */
export function App() {
  // eslint-disable-next-line no-console
  console.log(re, tpl);
  return (
    <div>
      // jsx text, not a comment
      {/* jsx comment listed */}
      <a href="https://example.com">/* text */</a>
    </div>
  );
}

// @ts-expect-error kept
const n: number = "x";
// TODO: kept
/* block
   over lines */
export default n;
