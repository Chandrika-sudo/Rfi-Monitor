import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Linter } from 'eslint';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const skipped = new Set(['node_modules', 'dist', 'test-results', 'playwright-report', '.git', '.playwright']);
const files = [];
function collect(directory) {
  for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
    if (skipped.has(entry.name)) continue;
    const target = path.join(directory, entry.name);
    if (entry.isDirectory()) collect(target);
    else if (/\.(js|jsx|css|html|json|conf)$/.test(entry.name) || entry.name.startsWith('Dockerfile')) files.push(target);
  }
}
collect(root);
const linter = new Linter();
const issues = [];
for (const file of files) {
  if (file.endsWith('package-lock.json')) continue;
  const source = fs.readFileSync(file, 'utf8');
  const lines = source.trimEnd().split(/\r?\n/).length;
  if (lines >= 100) issues.push(`${path.relative(root, file)}: ${lines} lines`);
  if (/\.(js|jsx)$/.test(file)) {
    issues.push(...linter.verify(source, [{ files: ['**/*.{js,jsx}'], languageOptions: { parserOptions: { ecmaFeatures: { jsx: true } } },
      plugins: { source: { rules: { comments: { create(context) {
        return { Program() { for (const comment of context.sourceCode.getAllComments()) context.report({ loc: comment.loc, message: 'Source comments are not allowed.' }); } };
      } } } } }, rules: { 'source/comments': 'error' } }], { filename: path.basename(file) })
      .map((issue) => `${path.relative(root, file)}:${issue.line} ${issue.message}`));
  } else if (/\/\*|<!--|^\s*#/m.test(source)) issues.push(`${path.relative(root, file)}: source comment`);
}
if (issues.length) {
  process.stderr.write(issues.join('\n') + '\n');
  process.exit(1);
}
process.stdout.write(`Checked ${files.length - 1} frontend files: fewer than 100 lines and no comments.\n`);
