"use client";
import type { BooktimesState } from "../personalization/useBooktimes";
import { Cover } from "../../components/BookCover";
import { TrustStrip } from "./TrustStrip";
import { CategoryList, categoryLabel } from "./CategoryList";
export function Storefront(state: BooktimesState) {
    const { books, collections, filter, setFilter, name, photo, error, ready, choose, approve } = state;
    const visibleBooks = books.filter(book => filter === "all" || book.collection === filter);
    const category = collections.find(item => item.id === filter);
    function selectCategory(id:string) {
        setFilter(id);
        requestAnimationFrame(()=>document.getElementById("stories")?.scrollIntoView({behavior:window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth",block:"start"}));
    }
    return <main>
      <CategoryList collections={collections} books={books} filter={filter} onSelect={selectCategory}/>
      <section className="hero"><div className="hero-copy"><span className="eyebrow"><i /> {"FOR THE LITTLE ONE WHO MEANS THE WORLD"}</span><h1>Your little one.<br />Their very own<br /><em>big story.</em><span className="drawn-star">✳</span></h1><p>{"Turn their name, face, and wonderful little personality into a book they’ll want to read again. And again."}</p><a className="primary" href="#stories">{"Find their story"} <span>↗</span></a></div>
        <div className="hero-art"><div className="orbit"/><span className="art-spark">✧</span><div className="hero-back-book">a little<br />wonder<br /><span>☾</span></div>{books[0] ? <div className="hero-front-book"><Cover book={books[0]} name="Aarav" large/></div> : <div className="cover peach large"><strong>My ABC Adventure</strong><span className="cover-symbol">Aa</span></div>}<span className="art-flower">✿</span></div>
      </section>
      <TrustStrip/>
      <section id="stories" className="section stories"><div className="section-heading"><div><span className="eyebrow">THEIR NEXT FAVOURITE BOOK</span><h2>{"Little books. Lasting memories."}</h2></div><button className="text-button" onClick={() => selectCategory("all")}>Explore all stories ↗</button></div><p className="category-results" role="status">{category ? categoryLabel(category) : "All books"} · {visibleBooks.length} {visibleBooks.length === 1 ? "book" : "books"}</p>
        <div className="book-grid">{visibleBooks.map(book => <article className="book-card" key={book.id}><div className={`book-stage ${book.color}`}><span className="book-badge">{book.available ? "Try personalization" : "In the story studio"}</span><Cover book={book}/></div><div className="book-meta"><span>Ages {book.age}</span><span>English · தமிழ்</span></div><h3>{book.title}</h3><p>{book.description}</p><button className={book.available ? "book-action" : "book-action muted"} disabled={!book.available || !ready} onClick={() => choose(book)}>{book.available ? "Make it theirs" : "Coming soon"} <span>↗</span></button></article>)}</div>
        {books.length > 0 && !visibleBooks.length && <p>No books in this category yet. <button className="text-button" onClick={()=>selectCategory("all")}>View all books</button></p>}
        {!books.length && !error && <p role="status">Opening the story shelf…</p>}
      </section>
      <section id="how" className="how section"><span className="eyebrow">A LITTLE INPUT. A LOT OF MAGIC.</span><h2>From “once upon a time”<br />to “that’s me!”</h2><div className="how-grid">{[["01", "Find a story", "Pick a world that feels just right for your little reader."], ["02", "Make it personal", "Add their name, a clear photo, and a note from the heart."], ["03", "Meet their character", "Our studio creates a preview for you to review and approve."], ["04", "Bring the book to life", "Once approved, we prepare the story. Ordering opens after launch."]].map(([n, title, copy]) => <div key={n}><span>{n}</span><h3>{title}</h3><p>{copy}</p></div>)}</div><div className="keepsake-callout"><div><h3>They grow up. Their stories stay.</h3><p>A little keepsake of who they are, right now.</p></div><a href="#stories" className="primary">Discover their story <span aria-hidden="true">↗</span></a></div></section>

    </main>;
}
