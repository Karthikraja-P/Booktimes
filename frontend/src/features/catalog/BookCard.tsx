import { Cover } from "../../components/BookCover";
import type { Book } from "../../types";

export function BookCard({book,ready,onChoose}:{book:Book;ready:boolean;onChoose:(book:Book)=>void}) {
    const sampleUrl = book.id === "abc-adventure"
        ? process.env.NEXT_PUBLIC_ALPHABET_SAMPLE_URL
        : undefined;
    const prices=Object.values(book.prices||{});
    return <article className="book-card"><div className={`book-stage ${book.color}`}><span className="book-badge">{book.available?"Try personalization":"In the story studio"}</span><Cover book={book}/></div><div className="book-meta"><span>Ages {book.age}</span><span>{(book.languages||["en","ta"]).map(language=>language==="ta"?"Tamil":"English").join(" · ")}</span></div><h3>{book.title}</h3><p>{book.description}</p>{prices.length>0&&<p className="collection-price">From {new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2}).format(Math.min(...prices)/100)}</p>}<button className={book.available?"book-action":"book-action muted"} disabled={!book.available||!ready} onClick={()=>onChoose(book)}>{book.available?"Make it theirs":"Coming soon"} <span aria-hidden="true">↗</span></button>{sampleUrl && <p><a href={sampleUrl} target="_blank" rel="noopener noreferrer">Preview personalized sample (PDF)</a></p>}</article>;
}
