import type { Book } from "../types";
export function Cover({ book, name = "Your little one", large = false }: {
    book: Book;
    name?: string;
    large?: boolean;
}) {
    if (book.cover_asset_id) return <div className={`cover supplied-cover ${large ? "large" : ""}`}><img src={`/api/catalog/assets/${book.cover_asset_id}`} alt={`${book.title} book cover`}/></div>;
    return <div className={`cover ${book.color} ${large ? "large" : ""}`} aria-label={`${book.title} concept cover`}>
    <span className="cover-brand">a booktimes story</span><span className="spark one">✦</span><span className="spark two">✧</span>
    <strong>{book.title}</strong><span className="cover-symbol">{book.symbol}</span>
    <div className="hills"><i /><i /></div><span className="cover-name">starring {name}</span><small>CONCEPT COVER</small>
  </div>;
}
