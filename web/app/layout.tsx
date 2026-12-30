import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Logistics Wrapped | 2025",
  description: "A year of deliveries from a checked DuckDB snapshot.",
};

export default function RootLayout({children}: Readonly<{children: React.ReactNode}>) {
  return <html lang="en"><body className="antialiased">{children}</body></html>;
}
