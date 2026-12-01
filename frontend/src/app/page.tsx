"use client";
import { useBooktimes } from "../features/personalization/useBooktimes";
import { Storefront } from "../features/catalog/Storefront";
import { PersonalizationWizard } from "../features/personalization/PersonalizationWizard";
import { MyStories } from "../features/personalization/MyStories";
export default function Home() {
    const state = useBooktimes();
    const { lang, setLang, view, setView, busy, error, setError, saved, ready, t, loadSaved } = state;
    return <>
    <div className="announcement">{t("A little imagination. A story that’s all theirs.", "ஒரு சிறிய கற்பனை. அவர்களுக்கே உரிய கதை.")} <span>✦</span> English & தமிழ்</div>
    <header><button className="logo" onClick={() => setView("home")} aria-label="Booktimes home"><span className="logo-icon">b<span>✦</span></span>booktimes<span className="logo-dot">.</span></button>
      <nav><a href="/#stories" onClick={() => setView("home")}>{t("Our stories", "எங்கள் கதைகள்")}</a><a href="/#how" onClick={() => setView("home")}>{t("How it works", "செயல்முறை")}</a></nav>
      <div className="header-actions"><button className="language" onClick={() => setLang(lang === "en" ? "ta" : "en")}>{lang === "en" ? "தமிழ்" : "English"}</button><button className="saved" disabled={!ready || busy} onClick={loadSaved}>♡ <span>{t("My stories", "என் கதைகள்")}</span></button></div>
    </header>
    {error && <div className="error" role="alert">{error}<button onClick={() => setError("")} aria-label="Dismiss error">×</button></div>}
    {view === "home" && <Storefront {...state}/>}
    {view === "personalize" && <PersonalizationWizard {...state}/>}
    {view === "saved" && <MyStories {...state}/>}
    <footer><a href="/" className="logo">booktimes<span className="logo-dot">.</span></a><p>Little readers. Big stories. Endless possibilities.</p><div><span>English & தமிழ்</span><a href="/studio">Story studio ↗</a></div><small>Development preview · Concept catalogue · Ordering not yet open</small></footer>
  </>;
}
