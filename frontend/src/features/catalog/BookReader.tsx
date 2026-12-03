"use client";

import { useEffect, useRef, useState } from "react";
import type { PDFDocumentProxy } from "pdfjs-dist";

export function BookReader({ title, url, onClose }: {
    title: string;
    url: string;
    onClose: () => void;
}) {
    const dialog = useRef<HTMLDialogElement>(null);
    const canvas = useRef<HTMLCanvasElement>(null);
    const [pdf, setPdf] = useState<PDFDocumentProxy>();
    const [page, setPage] = useState(1);
    const [error, setError] = useState(false);
    const [renderedPage, setRenderedPage] = useState(0);

    useEffect(() => { dialog.current?.showModal(); }, []);

    useEffect(() => {
        let active = true;
        let destroy: (() => Promise<void>) | undefined;
        async function load() {
            const pdfjs = await import("pdfjs-dist");
            if (!active) return;
            pdfjs.GlobalWorkerOptions.workerSrc = new URL(
                "pdfjs-dist/build/pdf.worker.min.mjs", import.meta.url,
            ).toString();
            const task = pdfjs.getDocument({ url });
            destroy = () => task.destroy();
            const document = await task.promise;
            if (active) setPdf(document);
        }
        load().catch(() => { if (active) setError(true); });
        return () => {
            active = false;
            void destroy?.().catch(() => {});
        };
    }, [url]);

    useEffect(() => {
        if (!pdf || !canvas.current) return;
        let active = true;
        let cancel: (() => void) | undefined;
        const element = canvas.current;
        async function render() {
            const pdfPage = await pdf!.getPage(page);
            if (!active) return;
            const base = pdfPage.getViewport({ scale: 1 });
            const viewport = pdfPage.getViewport({ scale: 1500 / Math.max(base.width, base.height) });
            element.width = Math.ceil(viewport.width);
            element.height = Math.ceil(viewport.height);
            const task = pdfPage.render({ canvas: element, viewport });
            cancel = () => task.cancel();
            await task.promise;
            if (active) setRenderedPage(page);
        }
        render().catch(() => { if (active) setError(true); });
        return () => { active = false; cancel?.(); };
    }, [pdf, page]);

    return <dialog ref={dialog} className="book-reader" aria-label={`${title} preview`} onClose={onClose}>
        <header className="book-reader-header">
            <h2>{title}</h2>
            <button type="button" className="secondary" onClick={() => dialog.current?.close()}>Close</button>
        </header>
        <nav className="book-reader-controls" aria-label="Book pages">
            <button type="button" className="secondary" disabled={page <= 1 || error} onClick={() => setPage(page - 1)}>Previous</button>
            <span aria-live="polite">{pdf ? `Page ${page} of ${pdf.numPages}` : error ? "Preview unavailable" : "Opening book…"}</span>
            <button type="button" className="secondary" disabled={!pdf || page >= pdf.numPages || error} onClick={() => setPage(page + 1)}>Next</button>
        </nav>
        <div className="book-reader-page" aria-busy={!error && renderedPage !== page}>
            {error && <p>The preview couldn’t load. You can still open the PDF.</p>}
            <canvas ref={canvas} hidden={error || renderedPage !== page} role="img" aria-label={`${title}, page ${page}`} />
        </div>
        <a href={url} target="_blank" rel="noopener noreferrer">Open printable PDF</a>
    </dialog>;
}
