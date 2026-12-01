import type { Metadata } from "next";
import "../styles/globals.css";
export const metadata: Metadata = { title: "Booktimes · Little readers. Big stories.", description: "Personalized stories with your little one at the heart. Discover Booktimes in English and Tamil." };
export default function RootLayout({ children }: Readonly<{
    children: React.ReactNode;
}>) {
    return <html lang="en"><body>{children}</body></html>;
}
