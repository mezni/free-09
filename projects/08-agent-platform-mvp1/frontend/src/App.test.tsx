import { describe, expect, it } from "vitest";
import { renderToStaticMarkup } from "react-dom/server";

import App from "./App";

describe("App", () => {
  it("renders the Agent Platform foundation page", () => {
    const html = renderToStaticMarkup(<App />);

    expect(html).toContain("Agent Platform");
    expect(html).toContain("Platform foundation");
    expect(html).toContain("Backend connectivity");
  });
});
