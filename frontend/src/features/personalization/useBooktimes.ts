"use client";
import { useEffect, useRef, useState } from "react";
import { api } from "../../lib/api";
import { actionBook, bodyBook, sensesBook } from "../catalog/actionBook";
import type { Book, Collection, Draft, Job } from "../../types";
const printableBooks: Book[] = [
    {
        id: "abc-adventure",
        title: "My ABC Adventure",
        ta: "",
        collection: "alphabet",
        age: "1–4",
        color: "peach",
        symbol: "Aa",
        description: "Explore the alphabet with 26 illustrated letters.",
        languages: ["en"],
        available: false,
    },
    actionBook,
    sensesBook,
    bodyBook,
];
const printableCollection: Collection = {
    id: "alphabet",
    title: "Little learners",
    ta: "",
    symbol: "Aa",
    color: "peach",
};

export function useBooktimes() {
    const [bookLanguage, setBookLanguage] = useState<"en" | "ta">("en");
    const [books, setBooks] = useState<Book[]>(printableBooks), [collections, setCollections] = useState<Collection[]>([printableCollection]);
    const [filter, setFilter] = useState("all"), [selected, setSelected] = useState<Book | null>(null);
    const [view, setView] = useState<"home" | "personalize" | "saved">("home");
    const [step, setStep] = useState(0), [name, setName] = useState(""), [pronouns, setPronouns] = useState("they");
    const [style, setStyle] = useState("semi-realistic"), [dedication, setDedication] = useState("");
    const [photo, setPhoto] = useState<File | null>(null), [photoUrl, setPhotoUrl] = useState("");
    const [consent, setConsent] = useState(false), [busy, setBusy] = useState(false), [error, setError] = useState("");
    const [draft, setDraft] = useState<Draft | null>(null), [job, setJob] = useState<Job | null>(null), [saved, setSaved] = useState<Draft[]>([]);
    const [ready, setReady] = useState(false);
    const titleRef = useRef<HTMLHeadingElement>(null);
    useEffect(() => {
        let active = true;
        Promise.all([api<{
                books: Book[];
                collections: Collection[];
            }>("/catalog"), api("/session", { method: "POST" })])
            .then(([catalog]) => { if (active) {
            const displayedBooks = printableBooks.map(entry => {
                const book = catalog.books.find(item => item.id === entry.id);
                return book ? { ...book, collection: entry.collection } : entry;
            });
            setBooks(displayedBooks);
            const learningCollection = catalog.collections.find(
                collection => collection.id === printableCollection.id,
            );
            setCollections([learningCollection ?? printableCollection]);
            setReady(true);
            if (new URLSearchParams(window.location.search).get("view") === "saved") {
                api<Draft[]>("/personalizations").then(items => {if(active){setSaved(items);setView("saved");}}).catch(e=>{if(active)setError(e.message);});
            }
        } })
            .catch(e => { if (active)
            setError(e.message); });
        return () => { active = false; };
    }, []);
    useEffect(() => {
        if (!photo) {
            setPhotoUrl("");
            return;
        }
        const url = URL.createObjectURL(photo);
        setPhotoUrl(url);
        return () => URL.revokeObjectURL(url);
    }, [photo]);
    useEffect(() => {
        if (!job || !["queued", "processing"].includes(job.state))
            return;
        let active = true;
        const timer = setInterval(() => api<Job>(`/generation/jobs/${job.id}`).then(j => { if (active)
            setJob(j); }).catch(e => { if (active)
            setError(e.message); }), 5000);
        return () => { active = false; clearInterval(timer); };
    }, [job?.id, job?.state]);
    useEffect(() => { titleRef.current?.focus(); }, [view, step]);
    function choose(book: Book) {
        setSelected(book);
        if (book.languages?.length && !book.languages.includes(bookLanguage)) setBookLanguage(book.languages[0]);
        if (book.styles?.length && !book.styles.includes(style)) setStyle(book.styles[0]);
        setDraft(null);
        setJob(null);
        setStep(0);
        setView("personalize");
        setError("");
        window.scrollTo({ top: 0 });
    }
    async function submit() {
        if (!selected || !photo || busy)
            return;
        setBusy(true);
        setError("");
        try {
            let current = draft;
            if (!current) {
                const data = new FormData();
                data.append("file", photo);
                const asset = await api<{
                    id: string;
                }>("/assets", { method: "POST", body: data });
                current = await api<Draft>("/personalizations", { method: "POST", body: JSON.stringify({ book_id: selected.id, name: name.trim(), pronouns, language: bookLanguage, style, dedication, photo_id: asset.id, consent }) });
                setDraft(current);
            }
            const task = await api<Job>("/generation/preview", { method: "POST", body: JSON.stringify({ draft_id: current.id }) });
            setJob(task);
            setStep(3);
        }
        catch (e) {
            setError((e as Error).message);
        }
        finally {
            setBusy(false);
        }
    }
    async function loadSaved() {
        setBusy(true);
        setError("");
        try {
            setSaved(await api<Draft[]>("/personalizations"));
            setView("saved");
        }
        catch (e) {
            setError((e as Error).message);
        }
        finally {
            setBusy(false);
        }
    }
    async function resume(item: Draft) {
        setError("");
        try {
            const task = await api<Job>("/generation/preview", { method: "POST", body: JSON.stringify({ draft_id: item.id }) }).catch(async (e) => {
                if (item.state === "identity_approved")
                    return api<Job>(`/generation/jobs/identity_${item.id}`);
                throw e;
            });
            setSelected(books.find(b => b.id === item.book_id) || null);
            setName(item.name);
            setBookLanguage(item.language);
            setDraft(item);
            setJob(task);
            setStep(3);
            setView("personalize");
        }
        catch (e) {
            setError((e as Error).message);
        }
    }
    async function approve() {
        if (!draft || !job?.output_id)
            return;
        setBusy(true);
        setError("");
        try {
            setDraft(await api<Draft>(`/personalizations/${draft.id}/approve`, { method: "POST", body: JSON.stringify({ asset_id: job.output_id }) }));
        }
        catch (e) {
            setError((e as Error).message);
        }
        finally {
            setBusy(false);
        }
    }
    return { bookLanguage, setBookLanguage, books, collections, filter, setFilter, selected, view, setView, step, setStep, name, setName, pronouns, setPronouns, style, setStyle, dedication, setDedication, photo, setPhoto, photoUrl, consent, setConsent, busy, setBusy, error, setError, draft, setDraft, job, setJob, saved, setSaved, ready, titleRef, choose, submit, loadSaved, resume, approve };
}
export type BooktimesState = ReturnType<typeof useBooktimes>;
