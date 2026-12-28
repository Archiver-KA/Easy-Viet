import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';

export const repoRoot = fileURLToPath(new URL('../../', import.meta.url));
export const sourcesDir = resolve(repoRoot, 'content/sources');
export const nodesDir = resolve(repoRoot, 'content/lessons/nodes');
export const reviewsDir = resolve(repoRoot, 'content/lessons/reviews');
export const specsDir = resolve(repoRoot, 'docs/specs');
export const curriculumToolsDir = resolve(repoRoot, 'tools/curriculum');
