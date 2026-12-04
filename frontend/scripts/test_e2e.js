import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const args = ['compose', '-p', 'infratrack-e2e', '-f', 'docker-compose.yml', '-f', 'docker-compose.test.yml'];
for (const service of ['e2e-setup', 'frontend-tests']) {
  execFileSync('docker', [...args, 'run', '--build', '--rm', service], { cwd: repo, stdio: 'inherit' });
}
