import yml from "eslint-plugin-yml";
import yamlParser from "yaml-eslint-parser";

export default [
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
