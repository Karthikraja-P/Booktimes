"use client";
import { useState } from "react";

export function PasswordField({name,label,placeholder,minLength,autoComplete}:{name:string;label:string;placeholder:string;minLength:number;autoComplete:string}) {
    const [visible,setVisible]=useState(false);
    return <div className="password-field"><label htmlFor={name}>{label}</label><div className="password-input"><input id={name} name={name} required minLength={minLength} maxLength={128} type={visible ? "text" : "password"} autoComplete={autoComplete} placeholder={placeholder}/><button type="button" className="password-eye" aria-label={`${visible ? "Hide" : "Show"} ${label.toLowerCase()}`} aria-pressed={visible} onClick={()=>setVisible(!visible)}><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>{visible&&<path d="m3 3 18 18"/>}</svg></button></div></div>;
}
