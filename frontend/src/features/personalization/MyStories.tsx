"use client";
import type { BooktimesState } from "../personalization/useBooktimes";
import { Cover } from "../../components/BookCover";
import { api } from "../../lib/api";
export function MyStories(state: BooktimesState) {
    const { setView, name, setPhoto, busy, setBusy, setError, setDraft, setJob, saved, setSaved, titleRef, resume } = state;
    return <main className="section saved-page"><span className="eyebrow">YOUR LITTLE KEEPSAKES</span><h2 ref={titleRef} tabIndex={-1}>My stories</h2><a className="secondary" href="/orders">My book orders</a><p>Sign in to access your saved stories across browsers. Create an account in this browser to keep your current guest stories.</p>{saved.length ? saved.map(item => <div className="saved-item" key={item.id}><span>✦</span><div><h3>{item.name}’s story</h3><p>{item.state === "identity_approved" ? "Character approved" : "Character preview"}</p></div>{item.state === "identity_approved" && <a className="secondary" href={`/orders?draft=${item.id}`}>Prepare my book</a>}<button className="secondary" onClick={() => resume(item)}>Open story →</button></div>) : <div className="empty"><span>♡</span><h3>The first page is waiting.</h3><p>Find a story and make it theirs.</p><button className="primary" onClick={() => setView("home")}>Explore stories ↗</button></div>}<details className="delete-data"><summary>Manage my uploaded photos and drafts</summary><p>Delete all photos, character previews, drafts and unpaid book orders associated with your current account or guest session. Your account login will remain available. This cannot be undone.</p><button className="danger" onClick={async () => { if (!window.confirm("Permanently delete all your Booktimes photos, previews and drafts?"))
        return; setBusy(true); try {
        await api("/my-data", { method: "DELETE" });
        setSaved([]);
        setDraft(null);
        setJob(null);
        setPhoto(null);
        await api("/session", { method: "POST" });
    }
    catch (e) {
        setError((e as Error).message);
    }
    finally {
        setBusy(false);
    } }} disabled={busy}>Delete my photos and drafts</button></details></main>;
}
