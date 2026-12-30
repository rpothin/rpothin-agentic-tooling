# Description examples — good vs bad

Copy the *shape* of the good examples. The description is the ONLY thing the agent sees before deciding to route to your skill.

## Good

```yaml
description: "Extracts text and tables from PDF files, fills forms, and merges documents. Use when working with PDF files or when the user mentions PDFs, forms, or document extraction. Do NOT use for scanned images without embedded text (use ocr-images instead) or for PowerPoint/Word documents."
```

```yaml
description: "Analyzes Excel spreadsheets, creates pivot tables, and generates charts. Use when analyzing Excel files, spreadsheets, tabular data, or .xlsx / .xlsm / .csv files, or when the user references a spreadsheet by filename. Do NOT use when the primary deliverable is a Word document, PDF, or database pipeline."
```

```yaml
description: "Generates descriptive git commit messages by analyzing staged diffs. Use when the user asks for help writing a commit message, reviewing staged changes, or when the user says 'commit this'. Do NOT use for editing existing commits (use git-rewriter) or for opening pull requests."
```

```yaml
description: "Creates and builds React components using Tailwind CSS. Use when the user wants to add, update, or refactor React component styles or UI logic. Do NOT use for Vue, Svelte, Angular, or vanilla CSS projects."
```

## Bad — and why

```yaml
description: "Helps with documents"
# Too vague. What kind of documents? When? Not routable.
```

```yaml
description: "I can help you process Excel files"
# First person + second person. Description is injected into the system prompt;
# inconsistent point-of-view breaks routing.
```

```yaml
description: "React skills."
# Two words. No triggers, no scope, no negatives. Invisible to the router.
```

```yaml
description: "Does stuff with files"
# Generic, no keywords, no triggers.
```

```yaml
description: "Comprehensive utility for working with a variety of data formats including but not limited to CSV, TSV, XLSX, JSON, XML, YAML, Parquet, Avro, and more, offering a rich set of features for reading, writing, transforming, validating, and visualizing data across many different scenarios."
# Long prose with no clear scope. Router can't tell when it applies vs. a
# focused xlsx or csv skill. Break it into focused skills or pick a scope.
```

## Cheatsheet

Good descriptions have this shape:

> `<Third-person verb phrase — what it does>`. Use when `<positive triggers: keywords, file extensions, product names, user phrases>`. Do NOT use for `<negative triggers: adjacent domains it will be confused with>`.
