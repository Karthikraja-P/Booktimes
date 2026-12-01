"use client";
import { useEffect, useState } from "react";
type Task = {
    id: string;
    state: string;
    output_id: string | null;
    prompt: string;
    draft: {
        name: string;
        style: string;
        language: string;
        photo_id: string;
        state: string;
    };
};
export default function StudioWorkspace({initialToken = "", embedded = false, onLock}: {initialToken?: string; embedded?: boolean; onLock?: () => void} = {}) {
    const [token, setToken] = useState(initialToken);
    const [tasks, setTasks] = useState<Task[]>([]), [active, setActive] = useState(false), [busy, setBusy] = useState(false), [error, setError] = useState("");
    async function call(path: string, init: RequestInit = {}) {
        const response = await fetch(`/api/studio${path}`, { ...init, headers: { ...init.headers, Authorization: `Bearer ${token}` } });
        if (!response.ok) {
            const value = await response.json();
            throw new Error(value.message || "Studio request failed.");
        }
        return response;
    }
    async function load() { setBusy(true); setError(""); try {
        setTasks(await (await call("/jobs")).json());
        setActive(true);
    }
    catch (e) {
        setError((e as Error).message);
    }
    finally {
        setBusy(false);
    } }
    useEffect(() => { if (initialToken) void load(); }, [initialToken]);
    async function download(assetId: string) { setError(""); try {
        const data = await (await call(`/assets/${assetId}`)).blob();
        const url = URL.createObjectURL(data);
        const a = document.createElement("a");
        a.href = url;
        a.download = "booktimes-authorized-reference.png";
        a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
    catch (e) {
        setError((e as Error).message);
    } }
    async function start(id: string) { setBusy(true); setError(""); try {
        await call(`/jobs/${id}/start`, { method: "POST" });
        await load();
    }
    catch (e) {
        setError((e as Error).message);
    }
    finally {
        setBusy(false);
    } }
    async function result(id: string, file: File) { setBusy(true); setError(""); try {
        const form = new FormData();
        form.append("file", file);
        await call(`/jobs/${id}/result`, { method: "POST", body: form });
        await load();
    }
    catch (e) {
        setError((e as Error).message);
    }
    finally {
        setBusy(false);
    } }
    return <>{!embedded && <header><a href="/" className="logo">booktimes<span className="logo-dot">.</span></a><span>Story studio</span></header>}<main className={embedded ? "admin-studio studio" : "section studio"}><span className="eyebrow">MANUAL PERSONALIZATION WORKSPACE</span><h1>A little magic, made with care.</h1><p>Download an authorized reference, process it manually in your ChatGPT conversation, and upload the finished character preview. No automatic API calls are made.</p>{error && <div role="alert" className="studio-error">{error}</div>}
    {!active ? <form className="studio-login" onSubmit={e => { e.preventDefault(); load(); }}><label>Studio access token<input type="password" value={token} onChange={e => setToken(e.target.value)} required minLength={32} autoComplete="off"/></label><p className="small-note">Set ADMIN_TOKEN on the backend to a random value of at least 32 characters. This token stays only in memory and is cleared when you leave or refresh.</p><button className="primary" disabled={busy}>Open studio →</button></form> : <><div className="studio-top"><p>{tasks.length} story task{tasks.length === 1 ? "" : "s"}</p><div><button className="text-button" disabled={busy} onClick={load}>Refresh</button><button className="secondary" onClick={() => { onLock?.(); setToken(""); setTasks([]); setActive(false); }}>Lock studio</button></div></div>{!tasks.length && <div className="empty"><h3>No stories in the queue yet.</h3><p>Customer preview requests will appear here.</p></div>}{tasks.map(task => <article className="studio-task" key={task.id}><span className="status-pill">{task.state} · {task.draft.state === "identity_approved" ? "customer approved" : "awaiting character approval"}</span><h3>{task.draft.name}’s character reference</h3><p>{task.draft.style} · {task.draft.language} · Task {task.id.slice(-8)}</p><div className="option-row"><button className="secondary" disabled={busy} onClick={() => download(task.draft.photo_id)}>Download reference photo</button><button className="secondary" onClick={async () => { try {
        await navigator.clipboard.writeText(task.prompt);
    }
    catch {
        setError("Clipboard unavailable. Select and copy the prompt below.");
    } }}>Copy ChatGPT instructions</button>{task.state === "queued" && <button className="primary" disabled={busy} onClick={() => start(task.id)}>Start this task →</button>}</div><details><summary>Character instructions</summary><pre>{task.prompt}</pre></details>{task.state === "processing" && <label>Upload the reviewed character reference (JPEG / PNG)<input type="file" accept="image/jpeg,image/png" disabled={busy} onChange={e => { const file = e.target.files?.[0]; if (file)
        result(task.id, file); e.target.value = ""; }}/></label>}{task.state === "completed" && task.output_id && <button className="text-button" onClick={() => download(task.output_id!)}>Download uploaded preview</button>}<p className="small-note">Review recognizability, skin tone, age and hairstyle before uploading. This result becomes the customer’s approval revision. Book production, PDFs and order tracking are available in the administration workspace after this character is approved.</p></article>)}</>}
  </main></>;
}
