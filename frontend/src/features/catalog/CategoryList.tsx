"use client";
import type { Book, Collection } from "../../types";

export const categoryLabel = (category:Collection) => ({alphabet:"Learning",adventure:"Adventure stories",bedtime:"Bedtime stories",habits:"Habits & manners",milestones:"First experiences",family:"Family stories"}[category.id] || category.title);

export function CategoryList({collections,books,filter,onSelect}:{collections:Collection[];books:Book[];filter:string;onSelect:(id:string)=>void}) {
    return <nav className="category-list" aria-label="Browse book categories"><span>Browse by category</span><ul><li><button aria-pressed={filter==="all"} onClick={()=>onSelect("all")}>All books <small>{books.length}</small></button></li>{collections.map(category=><li key={category.id}><button aria-pressed={filter===category.id} onClick={()=>onSelect(category.id)}>{categoryLabel(category)} <small>{books.filter(book=>book.collection===category.id).length}</small></button></li>)}</ul></nav>;
}
