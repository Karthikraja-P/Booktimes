import Link from "next/link";

export function AccountScreen({ mode }: { mode: "sign-in" | "sign-up" }) {
    const signingUp = mode === "sign-up";
    return <>
        <header><Link href="/" className="logo">booktimes<span className="logo-dot">.</span></Link><Link href="/">Back to stories</Link></header>
        <main className="account-shell">
            <section className="account-card" aria-labelledby="account-title">
                <span className="eyebrow">YOUR BOOKTIMES ACCOUNT</span>
                <h1 id="account-title">{signingUp ? "A new chapter starts here." : "Welcome back."}</h1>
                <p>{signingUp ? "Create an account for your little reader's stories." : "Sign in to your little reader's story world."}</p>
                <p className="account-notice" role="status">Customer accounts are coming soon. You can currently access My stories in the browser where you created them.</p>
                <form aria-label={signingUp ? "Sign up" : "Sign in"}>
                    <fieldset disabled className="account-fields">
                        {signingUp && <label>Your name<input type="text" name="name" autoComplete="name" placeholder="Your name" /></label>}
                        <label>Email address<input type="email" name="email" autoComplete="email" placeholder="you@example.com" /></label>
                        <label>Password<input type="password" name="password" autoComplete={signingUp ? "new-password" : "current-password"} placeholder={signingUp ? "Create a password" : "Your password"} /></label>
                        <button className="primary" type="button">{signingUp ? "Create account" : "Sign in"}</button>
                    </fieldset>
                </form>
                <p className="account-switch">{signingUp ? "Already have an account? " : "New to Booktimes? "}<Link href={signingUp ? "/sign-in" : "/sign-up"}>{signingUp ? "Sign in" : "Sign up"}</Link></p>
                <Link className="text-button" href="/">Continue exploring stories →</Link>
            </section>
        </main>
    </>;
}
