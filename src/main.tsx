import { StrictMode, useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { collections, specimens, type Group, type Specimen } from "./catalog";
import "./style.css";

const groups = Object.keys(collections) as Group[];
const media = (name: string) => "/media/" + name;

const linkTo = (specimen: Specimen) => "/worlds/" + specimen.id;

function Mark() { return <a href="/" className="brand"><img src="/mark.svg" alt="" width="38" height="38" /><span>Cast A Planet<span className="brand-small">A CELESTIAL ASSET COLLECTION</span></span></a>; }
function Header() {
  return <header id="top" className="site-head"><div className="wrap bar"><Mark />
    <nav aria-label="Collections">{groups.map(group => <a key={group} href={"/#" + group}>{collections[group].name}</a>)}</nav>
    <span className="header-tag">CATALOG PREVIEW</span></div></header>;
}
function Footer() {
  return <footer><div className="wrap footer-grid"><Mark /><p>A digital asset catalog for games and film.<br />No assets are currently available to license.</p><a href="#top">Back to top ↑</a></div></footer>;
}
function Status() { return <span className="status"><i aria-hidden="true" />Out of Stock</span>; }

function Hero() {
  const video = useRef<HTMLVideoElement>(null);
  const [playing, setPlaying] = useState(false);
  const [hasVideo, setHasVideo] = useState(false);
  useEffect(() => {
    const reduced = matchMedia("(prefers-reduced-motion: reduce)");
    const player = video.current;
    if (!player) return;
    const change = () => { if (reduced.matches) player.pause(); else void player.play().catch(() => {}); };
    change();
    reduced.addEventListener("change", change);
    return () => reduced.removeEventListener("change", change);
  }, []);
  return <section className="hero">
    <div className="hero-art" aria-hidden="true"><video
      ref={video} muted loop playsInline preload="metadata" poster={media("hero.jpg")}
      src={media("hero.mp4")} onLoadedMetadata={() => setHasVideo(true)} onError={() => { setHasVideo(false); setPlaying(false); }}
      onPlay={() => setPlaying(true)} onPause={() => setPlaying(false)} /></div>
    <div className="wrap hero-frame">
      <div className="hero-content">
        <p className="eyebrow"><span/> COLLECTION 001 <b> / </b> CATALOG PREVIEW</p>
        <h1>Cast A Planet</h1>
        <p className="hero-deck">Worlds for games and film.</p>
        <p className="hero-lede">Distinctive planets, stars and black holes for the worlds you’re building. Licensing coming soon.</p>
        <a className="button" href="#catalog">Explore the collection <span aria-hidden="true">↘</span></a><div className="hero-links" aria-label="Jump to a collection"><a href="#games">Games ↗</a><a href="#film">Film ↗</a><a href="#celestial">Stars &amp; black holes ↗</a></div>
      </div>
      <div className="hero-caption"><span>001 / CELESTIAL COLLECTION</span>{hasVideo && <button type="button" onClick={() => { const player = video.current; if (player) { if (playing) player.pause(); else void player.play().catch(() => {}); } }}>{playing ? "Pause preview" : "Play preview"}</button>}</div>
    </div>
  </section>;
}
function Frame({ specimen, priority=false }: { specimen: Specimen; priority?: boolean }) {
  return <div className={"frame frame-" + specimen.group}><img
    src={media(specimen.image ?? specimen.id + ".jpg")} alt={specimen.name + " artwork"} width="960" height="540"
    loading={priority ? "eager" : "lazy"} decoding="async"
    onError={event => { event.currentTarget.hidden = true; event.currentTarget.parentElement?.setAttribute("data-unavailable", "Preview image unavailable"); }}
  /></div>;
}
function Card({ specimen }: { specimen: Specimen }) {
  return <article className="card"><a href={linkTo(specimen)}>
    <Frame specimen={specimen} />
    <div className="card-body"><div className="card-kicker"><p>{specimen.kind}</p><Status /></div>
      <h3>{specimen.name} <span aria-hidden="true">↗</span></h3><p className="card-caption">{specimen.line}</p>
    </div></a></article>;
}
function Home() {
  return <><Hero /><section className="catalog wrap" id="catalog" aria-labelledby="catalog-title">
    <div className="catalog-intro"><div><p className="eyebrow"><span /> THE CATALOG</p><h2 id="catalog-title">Find your world.</h2></div>
    <p>Browse the catalog by intended use. Most planet assets are planned for lifetime exclusive licensing. Stars and black holes are planned as non-exclusive assets.</p></div>
    {groups.map(group => <section className="collection" id={group} key={group} aria-labelledby={group + "-title"}>
      <div className="collection-head"><span className="section-index">{collections[group].index}</span>
      <h2 id={group + "-title"}>{collections[group].name}</h2><p>{collections[group].note}</p></div>
      <div className="card-grid">{specimens.filter(s => s.group === group).map(s => <Card key={s.id} specimen={s} />)}</div>
    </section>)}
  </section></>;
}
function Detail({ specimen }: { specimen: Specimen }) {
  const peers = specimens.filter(s => s.group === specimen.group && s.id !== specimen.id).slice(0,3);
  const packagePlan: Record<Group, string> = {
    games: "Planned: game-oriented geometry and textures, multiple detail levels where applicable, a manifest and scene guidance. Formats and performance targets are not confirmed.",
    film: "Planned: high-resolution geometry and textures, scene and lighting guidance, reference stills, a preview reel and a printed-style world dossier. Delivery specs are not confirmed.",
    celestial: "Planned: asset geometry or scene data as appropriate, textures, reference views and notes on camera and exposure. Delivery specs are not confirmed.",
  };
  const edition = specimen.group === "celestial" ? "Non-exclusive asset license planned" : "Lifetime exclusive asset license planned";
  return <article className="wrap detail">
    <a className="back" href={"/#" + specimen.group}>← {collections[specimen.group].name}</a>
    <div className="detail-grid"><div><Frame specimen={specimen} priority /><p className="image-caption">CATALOG PREVIEW / {specimen.kind.toUpperCase()}</p></div>
    <div className="detail-intro"><p className="eyebrow"><span /> {specimen.kind}</p><h1>{specimen.name}</h1><p className="detail-line">{specimen.line}</p><Status /><p className="edition">{edition}</p><p className="description">{specimen.description}</p></div></div>
    <section className="specs" aria-labelledby="specs-title"><div><p className="eyebrow">SPECIMEN NOTES</p><h2 id="specs-title">In the frame</h2><p>{specimen.direction}</p></div>
    <dl>{specimen.facts.map(([label, value]) => <div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl></section>
    <section className="package" aria-labelledby="package-title"><p className="eyebrow">COMING SOON</p><h2 id="package-title">Planned package</h2><p>{packagePlan[specimen.group]}</p></section>
    {specimen.gallery && <section className="detail-gallery" aria-labelledby="gallery-title"><h2 id="gallery-title">Other views</h2><div className="card-grid">{specimen.gallery.map(([filename, caption]) => <figure key={filename}><img src={media(filename)} alt={caption} width="960" height="540" loading="lazy"/><figcaption>{caption}</figcaption></figure>)}</div></section>}
    <section className="related" aria-labelledby="related-title"><div className="related-head"><h2 id="related-title">Explore more</h2><a href={"/#" + specimen.group}>Back to collection ↗</a></div><div className="card-grid">{peers.map(s => <Card key={s.id} specimen={s} />)}</div></section>
  </article>;
}
function App() {
  const path = window.location.pathname.replace(/\/+$/, "");
  const specimen = specimens.find(s => linkTo(s) === path);
  useEffect(() => {
    document.title = specimen ? specimen.name + " | Cast A Planet" : "Cast A Planet | Worlds for Games & Film";
    if (location.hash.length > 1) requestAnimationFrame(() => document.getElementById(location.hash.slice(1))?.scrollIntoView());
  }, [specimen]);
  return <><a className="skip" href="#content">Skip to content</a><Header /><main id="content">
    {specimen ? <Detail specimen={specimen} /> : path === "" ? <Home /> : <section className="wrap not-found"><p className="eyebrow">404 / OBJECT NOT FOUND</p><h1>Nothing in this orbit.</h1><a className="button" href="/">Return to the catalog ↗</a></section>}
  </main><Footer /></>;
}
createRoot(document.getElementById("root")!).render(<StrictMode><App /></StrictMode>);
