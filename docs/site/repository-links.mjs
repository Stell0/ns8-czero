import {existsSync, statSync} from 'node:fs';
import {dirname, relative, resolve, sep} from 'node:path';
import {fileURLToPath} from 'node:url';

const docs = fileURLToPath(new URL('..', import.meta.url));
const root = resolve(docs, '..');
const repository = 'https://github.com/Stell0/ns8-czero';

function rewrite(node, source) {
  if (['link', 'definition', 'image'].includes(node.type)) {
    const [, pathname, suffix] = node.url.match(/^([^?#]*)(.*)$/);
    if (pathname && !pathname.startsWith('/') && !/^[a-z][a-z\d+.-]*:/i.test(pathname)) {
      const target = resolve(dirname(source), decodeURIComponent(pathname));
      const repoPath = relative(root, target);
      if (repoPath === '..' || repoPath.startsWith(`..${sep}`) || !existsSync(target)) {
        throw new Error(`Invalid repository link ${node.url} in ${relative(root, source)}`);
      }

      if (repoPath.startsWith(`docs${sep}`) && target.endsWith('.md')) {
        // Keep normal doc links in the Docusaurus router, including ../docs/ links.
        node.url = relative(dirname(source), target).split(sep).map(encodeURIComponent).join('/') + suffix;
      } else {
        const path = repoPath.split(sep).map(encodeURIComponent).join('/');
        const view = statSync(target).isDirectory() ? 'tree' : 'blob';
        const base = node.type === 'image' ? 'https://raw.githubusercontent.com/Stell0/ns8-czero' : `${repository}/${view}`;
        node.url = `${base}/main/${path}${suffix}`;
      }
    }
  }
  for (const child of node.children ?? []) {
    rewrite(child, source);
  }
}

export default function repositoryLinks() {
  return (tree, file) => rewrite(tree, file.path);
}
