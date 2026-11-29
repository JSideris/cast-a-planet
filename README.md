# Cast A Planet

A private catalog preview for game and film assets. Static React + TypeScript; no API, analytics, forms, checkout or credentials.

## Run locally

Use Node 22. Use npm to install the exact dependencies and build:

```sh
npm ci
npm run build
npm run preview -- --host 127.0.0.1
```

## Host when ready

The demo is published to GitHub Pages at https://castaplanet.com. Pushes to `main` run `npm run build` and deploy the `dist` directory. No environment variables are needed. The build materializes directory-index HTML entry points for all specimen URLs so that direct navigation does not rely on a catch-all redirect; GitHub Pages also serves a `404.html` copy of the app for unmatched URLs.

Images, poster and the optional-to-play movie live in `public/media`. The preview works without video playback, pauses when requested, and does not autoplay for people using reduced motion. The specimen data lives in `src/catalog.ts`. Intended packages and licenses are described as plans, not currently available products. Do not publish the original art sources, source engine, working files, or QA captures with the website.
