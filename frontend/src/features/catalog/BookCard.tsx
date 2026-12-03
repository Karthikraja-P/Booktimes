import { Cover } from "../../components/BookCover";
import { actionBook, sensesBook } from "./actionBook";
import type { Book } from "../../types";

export function BookCard({book,ready,onChoose}:{book:Book;ready:boolean;onChoose:(book:Book)=>void}) {
    const illustratedBooks = {
        [actionBook.id]: { slug: "look-what-i-can-do", label: "View action words book (PDF)" },
        [sensesBook.id]: { slug: "my-five-senses", label: "View five senses book (PDF)" },
    };
    const illustratedBook = illustratedBooks[book.id];
    const prices=Object.values(book.prices||{});
    return <article className="book-card"><div className={`book-stage ${book.color}`}><span className="book-badge">{book.available?"Try personalization":illustratedBook?"Illustrated book":"In the story studio"}</span>{illustratedBook ? <div className="cover supplied-cover"><img src={`/books/${illustratedBook.slug}.jpg`} alt={`${book.title} cover`} /></div> : <Cover book={book}/>}</div><div className="book-meta"><span>Ages {book.age}</span><span>{(book.languages||["en","ta"]).map(language=>language==="ta"?"Tamil":"English").join(" · ")}</span></div><h3>{book.title}</h3><p>{book.description}</p>{prices.length>0&&<p className="collection-price">From {new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2}).format(Math.min(...prices)/100)}</p>}{illustratedBook && <p><a href={`/books/${illustratedBook.slug}.pdf`} target="_blank" rel="noopener noreferrer">{illustratedBook.label}</a></p>}{(!illustratedBook || book.available) && <button className={book.available?"book-action":"book-action muted"} disabled={!book.available||!ready} onClick={()=>onChoose(book)}>{book.available?"Make it theirs":"Coming soon"} <span aria-hidden="true">↗</span></button>}{book.id === "abc-adventure" && <p><a href="/books/my-alphabet-adventure.pdf" target="_blank" rel="noopener noreferrer">View original alphabet book (PDF)</a></p>}</article>;
}
