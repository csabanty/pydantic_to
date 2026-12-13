// CommonJS on purpose: pre-commit installs eslint plugins via NODE_PATH, and Node ESM import ignores NODE_PATH.
const yml = require("eslint-plugin-yml");
const yamlParser = require("yaml-eslint-parser");

module.exports = [
    {
        files: ["**/*.yml", "**/*.yaml"],
        languageOptions: { parser: yamlParser },
        plugins: { yml },
        rules: {
            "yml/sort-keys": [
                "error",
                "asc",
                {
                    allowLineSeparatedGroups: false,
                    caseSensitive: false,
                    minKeys: 2,
                    natural: true,
                },
            ],
        },
    },
    {
        // GitHub Actions treats key order and the on mapping as workflow structure, so alphabetical sorting breaks valid workflows.
        files: ["**/.github/workflows/*.{yml,yaml}"],
        rules: {
            "yml/sort-keys": "off",
        },
    },
];
