"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowUpRight, PackageSearch } from "lucide-react";

interface User { user_id: string; name: string }

export default function Home() {
  const [users, setUsers] = useState<User[] | null>(null);
  const [error, setError] = useState(false);
  const [search, setSearch] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    fetch("http://localhost:8000/users", {signal: controller.signal})
      .then(res => {
        if (!res.ok) throw new Error("Snapshot unavailable");
        return res.json();
      })
      .then(setUsers)
      .catch(() => { if (!controller.signal.aborted) setError(true); });
    return () => controller.abort();
  }, []);
  const matches = users?.filter(user => user.name.toLowerCase().includes(search.toLowerCase().trim()));
  return (
    <main className="min-h-screen bg-[#091725] text-white px-6 py-12">
      <div className="mx-auto max-w-4xl">
        <div className="flex items-center gap-3 text-sm text-teal-300"><PackageSearch/> 2025 delivery report</div>
        <h1 className="mt-5 mb-8 text-5xl font-semibold tracking-tight sm:text-7xl">Logistics Wrapped</h1>
        {error ? <p role="alert">Can’t load the report. Check the local API and published snapshot, then refresh.</p>
          : !users ? <p role="status">Loading customers…</p> :
          <>
            <input type="search" aria-label="Search customers" placeholder="Search customers"
              className="w-full rounded-lg border border-slate-600 bg-slate-900 px-4 py-3 focus:outline-teal-300"
              value={search} onChange={event => setSearch(event.target.value)} />
            <p className="my-5 text-sm text-slate-300" aria-live="polite">{matches?.length} of {users.length} customers · Synthetic data</p>
            <ul className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {matches?.map(user => <li key={user.user_id}>
                <Link href={"/wrapped/" + user.user_id} className="flex items-center justify-between gap-2 rounded-lg bg-[#132a3e] p-4 hover:bg-[#1b3b55] focus:outline-teal-300">
                  {user.name}<ArrowUpRight size={18} className="shrink-0 text-teal-300"/>
                </Link>
              </li>)}
            </ul>
          </>}
      </div>
    </main>
  );
}
