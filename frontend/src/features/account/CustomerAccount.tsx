"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "../../lib/api";
import type { Customer } from "./AccountMenu";

export function CustomerAccount() {
    const [user,setUser]=useState<Customer|null>(null), [loading,setLoading]=useState(true), [busy,setBusy]=useState(false), [error,setError]=useState("");
    useEffect(()=>{api<{user:Customer|null}>("/auth/me").then(value=>setUser(value.user)).catch(e=>setError(e.message)).finally(()=>setLoading(false));},[]);
    async function signOut(){setBusy(true);setError("");try{await api("/auth/logout",{method:"POST"});window.location.assign("/");}catch(e){setError((e as Error).message);setBusy(false);}}
    return <><header><Link href="/" className="logo">booktimes<span className="logo-dot">.</span></Link><Link href="/">Back to stories</Link></header><main className="account-shell"><section className="account-card"><span className="eyebrow">YOUR BOOKTIMES ACCOUNT</span><h1>{loading ? "Opening your account…" : user ? `Hello, ${user.name}.` : "Sign in to continue."}</h1>{error&&<p className="account-notice" role="alert">{error}</p>}{user ? <><p>{user.email}</p><p>Your stories and orders are saved to your account. Sign in with this email when using another browser.</p><div className="account-actions"><Link className="primary" href="/?view=saved">My stories</Link><Link className="secondary" href="/orders">My book orders</Link><button className="text-button" disabled={busy} onClick={signOut}>{busy?"Signing out…":"Sign out"}</button></div></> : !loading && <><Link className="primary" href="/sign-in">Sign in</Link><p className="account-switch">New to Booktimes? <Link href="/sign-up">Sign up</Link></p></>}</section></main></>;
}
