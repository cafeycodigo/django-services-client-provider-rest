const {themes} = require('prism-react-renderer');

module.exports = {
  title: 'Taller de API REST',
  tagline: 'CRUD de juegos con Django y requests',
  url: process.env.DOCUSAURUS_URL || 'http://localhost:8088',
  baseUrl: `${(process.env.DOCUSAURUS_BASE_PATH || '').replace(/\/+$/, '')}/`,
  onBrokenLinks: 'throw',
  i18n: {defaultLocale: 'es', locales: ['es']},
  presets: [
    ['classic', {
      docs: {routeBasePath: '/', sidebarPath: require.resolve('./sidebars.js')},
      blog: false,
    }],
  ],
  themeConfig: {
    navbar: {title: 'Taller de API REST'},
    prism: {theme: themes.github, darkTheme: themes.dracula, additionalLanguages: ['python', 'powershell']},
  },
};
