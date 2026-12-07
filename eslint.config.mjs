import js from "@eslint/js";
import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["node_modules/", "unreal/", "blender/", "dist-builds/"] },
  js.configs.recommended,
  {
    files: ["**/*.mjs", "**/*.js"],
    languageOptions: {
      globals: {
        process: "readonly", console: "readonly", fetch: "readonly", AbortSignal: "readonly",
        setTimeout: "readonly", clearTimeout: "readonly", setInterval: "readonly", Request: "readonly", URL: "readonly",
      },
    },
  },
  {
    files: ["**/*.ts"],
    extends: [...tseslint.configs.recommended],
  },
);
