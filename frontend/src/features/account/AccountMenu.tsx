"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "../../lib/api";

export type Customer = {name:string;email:string;email_verified:boolean};

export function AccountMenu() {
    const [user, setUser] = useState<Customer|null>(null);
    useEffect(() => { let active=true; api<{user:Customer|null}>("/auth/me").then(value=>{if(active)setUser(value.user);}).catch(()=>{}); return()=>{active=false;}; }, []);
    return <Link href={user ? "/account" : "/sign-in"} className="sign-in-button">{user ? "My account" : "Sign in"}</Link>;
}
