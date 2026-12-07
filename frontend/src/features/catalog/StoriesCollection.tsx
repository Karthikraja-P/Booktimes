"use client";
import { SupportEmail } from "../../components/SupportEmail";
import Link from "next/link";
import { useEffect, useState } from "react";
import { useBooktimes } from "../personalization/useBooktimes";
import { PersonalizationWizard } from "../personalization/PersonalizationWizard";
import { MyStories } from "../personalization/MyStories";
import { AccountMenu } from "../account/AccountMenu";
import { BookCard } from "./BookCard";
import { bookMatchesCategory, categoryLabel } from "./categories";
import type { Book } from "../../types";

type Filters={categories:string[];languages:string[];styles:string[];age:string;available:boolean;query:string;budget:string;sort:string};
const defaults:Filters={categories:[],languages:[],styles:[],age:"",available:false,query:"",budget:"",sort:"recommended"};
const ageRange=(book:Book)=>{const digits=book.age.match(/\d+/g)?.map(Number)||[];return [digits[0]??0,digits[1]??digits[0]??99];};
const price=(book:Book)=>{const values=Object.values(book.prices||{});return values.length?Math.min(...values):Infinity;};

export default function StoriesCollection(){
    const state=useBooktimes();
    const [filters,setFilters]=useState<Filters>(defaults),[urlReady,setUrlReady]=useState(false),[filtersOpen,setFiltersOpen]=useState(false);
    useEffect(()=>{function restore(){const p=new URLSearchParams(window.location.search);setFilters({categories:p.getAll("category"),languages:p.getAll("language"),styles:p.getAll("style"),age:p.get("age")||"",available:p.get("available")==="1",query:p.get("q")||"",budget:p.get("budget")||"",sort:p.get("sort")||"recommended"});setUrlReady(true);}restore();window.addEventListener("popstate",restore);return()=>window.removeEventListener("popstate",restore);},[]);
    useEffect(()=>{if(!urlReady)return;const p=new URLSearchParams();filters.categories.forEach(v=>p.append("category",v));filters.languages.forEach(v=>p.append("language",v));filters.styles.forEach(v=>p.append("style",v));if(filters.age)p.set("age",filters.age);if(filters.available)p.set("available","1");if(filters.query)p.set("q",filters.query);if(filters.budget)p.set("budget",filters.budget);if(filters.sort!=="recommended")p.set("sort",filters.sort);window.history.replaceState(null,"",`${window.location.pathname}${p.size?"?"+p.toString():""}`);},[filters,urlReady]);
    function toggle(key:"categories"|"languages"|"styles",value:string){setFilters(current=>({...current,[key]:current[key].includes(value)?current[key].filter(v=>v!==value):[...current[key],value]}));}
    const hasPrices=state.books.some(book=>Number.isFinite(price(book)));
    const active=filters.categories.length+filters.languages.length+filters.styles.length+Number(!!filters.age)+Number(filters.available)+Number(!!filters.budget)+Number(!!filters.query);
    const books=state.books.filter(book=>{
        if(filters.categories.length&&!filters.categories.some(category => bookMatchesCategory(book,category)))return false;
        if(filters.languages.length&&!filters.languages.some(language=>(book.languages||["en","ta"]).includes(language as "en"|"ta")))return false;
        if(filters.styles.length&&!filters.styles.some(style=>book.styles?.includes(style)))return false;
        if(filters.available&&!book.available)return false;
        if(filters.age){const target=Number(filters.age),[min,max]=ageRange(book);if(target<min||target>max)return false;}
        if(filters.budget&&(price(book)>Number(filters.budget)*100))return false;
        const query=filters.query.trim().toLocaleLowerCase();
        return !query||`${book.title} ${book.ta} ${book.description} ${state.collections.find(c=>c.id===book.collection)?.title||""}`.toLocaleLowerCase().includes(query);
    }).sort((a,b)=>{
        if(filters.sort==="title-asc")return a.title.localeCompare(b.title);
        if(filters.sort==="title-desc")return b.title.localeCompare(a.title);
        if(filters.sort==="age")return ageRange(a)[0]-ageRange(b)[0];
        if(filters.sort.startsWith("price-")){const pa=price(a),pb=price(b);if(!Number.isFinite(pa))return Number.isFinite(pb)?1:0;if(!Number.isFinite(pb))return -1;return filters.sort==="price-asc"?pa-pb:pb-pa;}
        return 0;
    });
    return <><header><Link className="logo" href="/">booktimes<span className="logo-dot">.</span></Link><nav aria-label="Main navigation"><Link href="/">Home</Link><Link href="/#how">How it works</Link></nav><AccountMenu/></header>
        {state.error&&<div className="error" role="alert">{state.error}<button onClick={()=>state.setError("")} aria-label="Dismiss error">×</button></div>}
        {state.view==="personalize"?<PersonalizationWizard {...state}/>:state.view==="saved"?<MyStories {...state}/>:<main className="stories-collection">
            <p className="collection-breadcrumb"><Link href="/">Home</Link><span aria-hidden="true"> / </span>Our stories</p>
            <div className="collection-intro"><span className="eyebrow">A BOOKSHELF OF POSSIBILITIES</span><h1>Find their next adventure.</h1><p>Explore every story, then find the one that feels like them.</p></div>
            <div className="collection-toolbar"><label className="collection-search"><span className="sr-only">Search stories</span><input type="search" placeholder="Search stories…" value={filters.query} onChange={event=>setFilters({...filters,query:event.target.value})}/></label><button className="secondary collection-filter-toggle" aria-expanded={filtersOpen} aria-controls="story-filters" onClick={()=>setFiltersOpen(!filtersOpen)}>Filters {active?`(${active})`:""}</button><label className="collection-sort">Sort by<select value={filters.sort} onChange={event=>setFilters({...filters,sort:event.target.value})}><option value="recommended">Recommended</option><option value="title-asc">Title: A–Z</option><option value="title-desc">Title: Z–A</option><option value="age">Age: youngest first</option>{hasPrices&&<><option value="price-asc">Price: low to high</option><option value="price-desc">Price: high to low</option></>}</select></label></div>
            <div className="collection-layout"><aside id="story-filters" className={`collection-sidebar${filtersOpen?" filters-open":""}`} aria-label="Story filters"><div className="collection-filter-heading"><h2>Filters</h2><button className="text-button" onClick={()=>setFilters(defaults)} disabled={!active&&filters.sort==="recommended"}>Reset all</button></div>
                <fieldset><legend>Category</legend>{state.collections.map(category=><label key={category.id}><input type="checkbox" checked={filters.categories.includes(category.id)} onChange={()=>toggle("categories",category.id)}/><span>{categoryLabel(category)}</span><small>{state.books.filter(book=>bookMatchesCategory(book,category.id)).length}</small></label>)}</fieldset>
                <label className="collection-age">Child’s age<select value={filters.age} onChange={event=>setFilters({...filters,age:event.target.value})}><option value="">All ages</option>{Array.from({length:13},(_,age)=><option value={age} key={age}>{age===0?"Under 1":`${age} ${age===1?"year":"years"}`}</option>)}</select></label>
                <fieldset><legend>Book language</legend>{[["en","English"],["ta","Tamil"]].map(([value,label])=><label key={value}><input type="checkbox" checked={filters.languages.includes(value)} onChange={()=>toggle("languages",value)}/><span>{label}</span></label>)}</fieldset>
                <fieldset><legend>Character style</legend>{[["semi-realistic","Storybook"],["photorealistic","True to life"]].map(([value,label])=><label key={value}><input type="checkbox" checked={filters.styles.includes(value)} onChange={()=>toggle("styles",value)}/><span>{label}</span></label>)}</fieldset>
                <fieldset><legend>Availability</legend><label><input type="checkbox" checked={filters.available} onChange={event=>setFilters({...filters,available:event.target.checked})}/><span>Ready to personalize</span></label></fieldset>
                {hasPrices&&<label className="collection-age">Maximum price (₹)<input type="number" min="0" step="1" placeholder="Any price" value={filters.budget} onChange={event=>setFilters({...filters,budget:event.target.value})}/></label>}
            </aside><section className="collection-results" aria-label="Story results"><div className="collection-result-summary" role="status">{!state.ready&&!state.error?"Opening the bookshelf…":`${books.length} ${books.length===1?"story":"stories"} found`}{active>0&&<button className="text-button" onClick={()=>setFilters(defaults)}>Clear filters</button>}</div>
                {(state.ready||state.error)&&books.length===0?<div className="collection-empty"><span aria-hidden="true">✦</span><h2>No books here yet.</h2><p>Try another category or clear your filters to see the full bookshelf.</p><button className="primary" onClick={()=>setFilters(defaults)}>Show all stories</button></div>:<div className="book-grid">{books.map(book=><BookCard key={book.id} book={book} ready={state.ready} onChoose={state.choose}/>)}</div>}
            </section></div>
        </main>}
        <footer><Link className="logo" href="/">booktimes<span className="logo-dot">.</span></Link><p>Little readers. Big stories. Endless possibilities.</p><div><SupportEmail/></div></footer>
    </>;
}
