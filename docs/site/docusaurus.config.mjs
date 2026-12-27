import {fileURLToPath} from 'node:url';
import repositoryLinks from './repository-links.mjs';

const repository = 'https://github.com/Stell0/ns8-czero';
const origin = 'https://stell0.github.io';
const homepage = '/ns8-czero/';

export default {
  title: 'C0 Documentation',
  favicon: origin + homepage + 'ice.svg',
  url: origin,
  baseUrl: `${homepage}docs/`,
  trailingSlash: true,
  onBrokenLinks: 'throw',
  markdown: {
    format: 'md',
    mermaid: true,
    hooks: {onBrokenMarkdownLinks: 'throw', onBrokenMarkdownImages: 'throw'},
  },
  presets: [
    ['classic', {
      docs: {
        path: '..',
        routeBasePath: '/',
        exclude: ['site/**', '**/_*/**', '**/_*.md'],
        sidebarPath: fileURLToPath(new URL('./sidebars.mjs', import.meta.url)),
        editUrl: ({docPath}) => `${repository}/edit/main/docs/${docPath}`,
        beforeDefaultRemarkPlugins: [repositoryLinks],
      },
      blog: false,
      pages: false,
    }],
  ],
  themes: [
    '@docusaurus/theme-mermaid',
    ['@easyops-cn/docusaurus-search-local', {
      hashed: true,
      docsDir: '..',
      indexBlog: false,
      indexPages: false,
      docsRouteBasePath: '/',
    }],
  ],
  themeConfig: {
    navbar: {
      title: 'C0 Documentation',
  favicon: origin + homepage + 'ice.svg',
      items: [
        {href: origin + homepage, label: 'C0 home', position: 'left'},
        {href: repository, label: 'GitHub', position: 'right'},
      ],
    },
    footer: {
      links: [{
        label: 'C0 home',
        href: origin + homepage,
      }, {
        label: 'Report a documentation issue',
        href: `${repository}/issues`,
      }],
    },
  },
};
