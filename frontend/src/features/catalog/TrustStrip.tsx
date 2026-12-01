"use client";
import { useState } from "react";

const messages = ["✧ Personalized with care", "♡ You approve their character", "✦ Stories in English & Tamil"];

export function TrustStrip() {
    const [paused, setPaused] = useState(false);
    return <div className={`trust-strip moving-strip${paused ? " is-paused" : ""}`}>
        <div className="trust-viewport">
            <div className="trust-track">
                {[false, true].map(duplicate => <div className="trust-group" key={String(duplicate)} aria-hidden={duplicate || undefined}>
                    {messages.map(message => <span key={message}>{message}</span>)}
                </div>)}
            </div>
        </div>
        <button type="button" className="trust-pause" aria-label={paused ? "Resume scrolling messages" : "Pause scrolling messages"} title={paused ? "Resume scrolling" : "Pause scrolling"} aria-pressed={paused} onClick={() => setPaused(!paused)}>{paused ? "▶" : "Ⅱ"}</button>
    </div>;
}
