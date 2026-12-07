"use client";
import { SupportEmail } from "../components/SupportEmail";
import { AccountMenu } from "../features/account/AccountMenu";
import { useBooktimes } from "../features/personalization/useBooktimes";
import { Storefront } from "../features/catalog/Storefront";
import { PersonalizationWizard } from "../features/personalization/PersonalizationWizard";
import { MyStories } from "../features/personalization/MyStories";
import { CategoryList } from "../features/catalog/CategoryList";
export default function Home() {
    const state = useBooktimes();
    const { view, setView, busy, error, setError, saved, ready, loadSaved } = state;
    function selectCategory(id:string){state.setFilter(id);setView("home");requestAnimationFrame(()=>document.getElementById("stories")?.scrollIntoView({behavior:window.matchMedia("(prefers-reduced-motion: reduce)").matches?"instant":"smooth",block:"start"}));}
    return <>
    <header><button className="logo" onClick={() => setView("home")} aria-label="Booktimes home"><span className="logo-icon">b<span>✦</span></span>booktimes<span className="logo-dot">.</span></button>
      <nav aria-label="Main navigation"><CategoryList collections={state.collections} books={state.books} filter={state.filter} onSelect={selectCategory}/><a href="/#how" onClick={() => setView("home")}>{"How it works"}</a></nav>
      <div className="header-actions"><button className="saved" disabled={!ready || busy} onClick={loadSaved}>♡ <span>{"My stories"}</span></button><AccountMenu/></div>
    </header>
    {error && <div className="error" role="alert">{error}<button onClick={() => setError("")} aria-label="Dismiss error">×</button></div>}
    {view === "home" && <Storefront {...state}/>}
    {view === "personalize" && <PersonalizationWizard {...state}/>}
    {view === "saved" && <MyStories {...state}/>}
    <footer><a href="/" className="logo">booktimes<span className="logo-dot">.</span></a><p>Little readers. Big stories. Endless possibilities.</p><div><SupportEmail/><span>English & தமிழ்</span><a href="/admin">Administration ↗</a></div><small>Development preview · Concept catalogue · Ordering not yet open</small></footer>
  </>;
}
