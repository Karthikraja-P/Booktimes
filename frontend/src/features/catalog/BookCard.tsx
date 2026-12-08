"use client";
import { useState } from "react";
import { customizedStoryPreviewSlug } from "./customizedStories";
import { BookReader } from "./BookReader";
import { Cover } from "../../components/BookCover";
import { actionBook, bodyBook, sensesBook } from "./actionBook";
import type { Book } from "../../types";

export function BookCard({book,ready,onChoose}:{book:Book;ready:boolean;onChoose:(book:Book)=>void}) {
    const illustratedBooks = {
        [actionBook.id]: { slug: "look-what-i-can-do" },
        [sensesBook.id]: { slug: "my-five-senses" },
        [bodyBook.id]: { slug: "my-amazing-body" },
    };
    const coverSlug = illustratedBooks[book.id]?.slug ?? customizedStoryPreviewSlug(book.id);
    const [previewOpen, setPreviewOpen] = useState(false);
    const previewSlug = coverSlug ?? (book.id === "abc-adventure" ? "my-alphabet-adventure" : undefined);
    const previewUrl = previewSlug ? `/books/${previewSlug}.pdf` : undefined;
    const prices=Object.values(book.prices||{});
    return <article className="book-card">{previewUrl ? <button type="button" className="book-cover-button" aria-label={`Preview ${book.title}`} onClick={() => setPreviewOpen(true)}><div className={`book-stage ${book.color}`}><span className="book-badge">{book.available?"Try personalization":coverSlug?"Illustrated book":"In the story studio"}</span>{coverSlug ? <div className="cover supplied-cover"><img src={`/books/${coverSlug}.jpg`} alt={`${book.title} cover`} /></div> : <Cover book={book}/>}</div></button> : <div className={`book-stage ${book.color}`}><span className="book-badge">{book.available?"Try personalization":coverSlug?"Illustrated book":"In the story studio"}</span>{coverSlug ? <div className="cover supplied-cover"><img src={`/books/${coverSlug}.jpg`} alt={`${book.title} cover`} /></div> : <Cover book={book}/>}</div>}<div className="book-meta"><span>Ages {book.age}</span><span>{(book.languages||["en","ta"]).map(language=>language==="ta"?"Tamil":"English").join(" · ")}</span></div><h3>{book.title}</h3><p>{book.description}</p>{prices.length>0&&<p className="collection-price">From {new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2}).format(Math.min(...prices)/100)}</p>}{previewUrl && <button type="button" className="secondary" onClick={() => setPreviewOpen(true)}>View inside pages</button>}{(!coverSlug || book.available) && <button className={book.available?"book-action":"book-action muted"} disabled={!book.available||!ready} onClick={()=>onChoose(book)}>{book.available?"Make it theirs":"Coming soon"} <span aria-hidden="true">↗</span></button>}{previewOpen && previewUrl && <BookReader title={book.title} url={previewUrl} onClose={() => setPreviewOpen(false)} />}</article>;
}
