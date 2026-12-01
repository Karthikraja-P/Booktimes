"use client";
import Link from "next/link";
import { useState, type FormEvent } from "react";
import { api } from "../../lib/api";
import { PasswordField } from "./PasswordField";
import { AccountArtwork } from "./AccountArtwork";

export function AccountScreen({ mode }: { mode: "sign-in" | "sign-up" }) {
    const signingUp = mode === "sign-up";
    const [busy, setBusy] = useState(false), [error, setError] = useState("");
    async function submit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        const form = new FormData(event.currentTarget);
        const password = String(form.get("password") || "");
        if (signingUp && password !== form.get("confirm")) { setError("Passwords do not match."); return; }
        setBusy(true); setError("");
        try {
            await api(`/auth/${signingUp ? "register" : "login"}`, {method:"POST", body:JSON.stringify({email:form.get("email"), password, ...(signingUp ? {name:form.get("name"),mobile:form.get("mobile")} : {})})});
            window.location.assign("/account");
        } catch (e) { setError((e as Error).message); setBusy(false); }
    }
    return <>
        <header><Link href="/" className="logo">booktimes<span className="logo-dot">.</span></Link><Link href="/">Back to stories</Link></header>
        <main className="account-shell auth-shell"><div className="auth-frame"><AccountArtwork/><section className="account-card" aria-labelledby="account-title">
            <span className="eyebrow">YOUR BOOKTIMES ACCOUNT</span>
            <h1 id="account-title">{signingUp ? "A new chapter starts here." : "Welcome back."}</h1>
            {!signingUp && <p>Sign in to return to your stories and book orders.</p>}
            {error && <p className="account-notice" role="alert">{error}</p>}
            <form aria-label={signingUp ? "Sign up" : "Sign in"} aria-busy={busy} onSubmit={submit} onChange={()=>{if(error)setError("");}}>
                <fieldset disabled={busy} className="account-fields">
                    {signingUp && <label>Your name<input required maxLength={100} type="text" name="name" autoComplete="name" placeholder="Your name" /></label>}
                    <label>Email address<input required maxLength={254} type="email" name="email" autoComplete="email" placeholder="you@example.com" /></label>
                    {signingUp && <label>Mobile number<input required minLength={8} maxLength={25} type="tel" name="mobile" autoComplete="tel" placeholder="10-digit mobile or +country code"/><small className="mobile-hint">For international numbers, include the +country code.</small></label>}
                    <PasswordField name="password" label="Password" minLength={signingUp ? 12 : 1} autoComplete={signingUp ? "new-password" : "current-password"} placeholder={signingUp ? "At least 12 characters" : "Your password"}/>
                    {signingUp && <PasswordField name="confirm" label="Confirm password" minLength={12} autoComplete="new-password" placeholder="Enter your password again"/>}
                    <button className="primary account-submit" type="submit">{busy ? <><span className="account-spinner" aria-hidden="true"/> Please wait…</> : <>{signingUp ? "Create account" : "Sign in"}<span aria-hidden="true">↗</span></>}</button>
                </fieldset>
            </form>
            <p className="account-switch">{signingUp ? "Already have an account? " : "New to Booktimes? "}<Link href={signingUp ? "/sign-in" : "/sign-up"}>{signingUp ? "Sign in" : "Sign up"}</Link></p>
        </section></div></main>
    </>;
}
