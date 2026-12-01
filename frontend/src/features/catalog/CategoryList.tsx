"use client";
import type { Book, Collection } from "../../types";
import { useEffect, useRef } from "react";

export const categoryLabel = (category:Collection) => ({alphabet:"Learning",adventure:"Adventure stories",bedtime:"Bedtime stories",habits:"Habits & manners",milestones:"First experiences",family:"Family stories"}[category.id] || category.title);

export function CategoryList({collections,books,filter,onSelect}:{collections:Collection[];books:Book[];filter:string;onSelect:(id:string)=>void}) {
    const dropdown=useRef<HTMLDetailsElement>(null);
    useEffect(()=>{function close(event:PointerEvent){if(dropdown.current && !dropdown.current.contains(event.target as Node))dropdown.current.open=false;}document.addEventListener("pointerdown",close);return()=>document.removeEventListener("pointerdown",close);},[]);
    function select(id:string){if(dropdown.current)dropdown.current.open=false;onSelect(id);}
    return <details ref={dropdown} className="stories-dropdown" onKeyDown={event=>{if(event.key==="Escape"&&dropdown.current){dropdown.current.open=false;dropdown.current.querySelector("summary")?.focus();}}} onBlur={event=>{if(!event.currentTarget.contains(event.relatedTarget as Node)&&dropdown.current)dropdown.current.open=false;}}><summary>Our stories <span aria-hidden="true">⌄</span></summary><ul aria-label="Book categories"><li><button aria-pressed={filter==="all"} onClick={()=>select("all")}>All books <small>{books.length}</small></button></li>{collections.map(category=><li key={category.id}><button aria-pressed={filter===category.id} onClick={()=>select(category.id)}>{categoryLabel(category)} <small>{books.filter(book=>book.collection===category.id).length}</small></button></li>)}</ul></details>;
}
