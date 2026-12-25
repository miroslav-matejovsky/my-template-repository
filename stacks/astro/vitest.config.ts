import { getViteConfig } from "astro/config";

// Applies the Astro configuration to tests, so that they can import .astro files.
export default getViteConfig({});
