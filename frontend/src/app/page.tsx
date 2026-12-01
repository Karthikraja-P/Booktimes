"use client";
import { useBooktimes } from "../features/personalization/useBooktimes";
import { Storefront } from "../features/catalog/Storefront";
import { PersonalizationWizard } from "../features/personalization/PersonalizationWizard";
import { MyStories } from "../features/personalization/MyStories";
export default function Home() {
    const state = useBooktimes();
    const { view, setView, busy, error, setError, saved, ready, loadSaved } = state;
    return <>
    <div className="announcement">{"A little imagination. A story that’s all theirs."} <span>✦</span> English & தமிழ்</div>
    <header><button className="logo" onClick={() => setView("home")} aria-label="Booktimes home"><span className="logo-icon">b<span>✦</span></span>booktimes<span className="logo-dot">.</span></button>
      <nav><a href="/#stories" onClick={() => setView("home")}>{"Our stories"}</a><a href="/#how" onClick={() => setView("home")}>{"How it works"}</a></nav>
      <div className="header-actions"><span className="language">Books in English &amp; Tamil</span><button className="saved" disabled={!ready || busy} onClick={loadSaved}>♡ <span>{"My stories"}</span></button></div>
    </header>
    {error && <div className="error" role="alert">{error}<button onClick={() => setError("")} aria-label="Dismiss error">×</button></div>}
    {view === "home" && <Storefront {...state}/>}
    {view === "personalize" && <PersonalizationWizard {...state}/>}
    {view === "saved" && <MyStories {...state}/>}
    <footer><a href="/" className="logo">booktimes<span className="logo-dot">.</span></a><p>Little readers. Big stories. Endless possibilities.</p><div><span>English & தமிழ்</span><a href="/admin">Administration ↗</a></div><small>Development preview · Concept catalogue · Ordering not yet open</small></footer>
  </>;
}
