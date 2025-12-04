"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight } from "lucide-react";

interface User {
  user_id: string;
  name: string;
}

export default function Home() {
  const [users, setUsers] = useState<User[]>([]);

  useEffect(() => {
    fetch("http://localhost:8000/users")
      .then((res) => res.json())
      .then((data) => setUsers(data))
      .catch((err) => console.error(err));
  }, []);

  return (
    <main className="min-h-screen bg-gray-900 text-white p-8">
      <h1 className="text-4xl font-bold mb-8 text-center bg-gradient-to-r from-blue-400 to-purple-500 text-transparent bg-clip-text">
        Logistics Wrapped 2025
      </h1>
      <p className="text-center text-gray-400 mb-12">Select a user to see their year in delivery.</p>

      <div className="max-w-2xl mx-auto grid gap-4">
        {users.map((user) => (
          <Link
            key={user.user_id}
            href={`/wrapped/${user.user_id}`}
            className="block p-6 bg-gray-800 rounded-xl hover:bg-gray-700 transition-colors border border-gray-700 flex justify-between items-center group"
          >
            <div>
              <h2 className="text-xl font-semibold">{user.name}</h2>
              <p className="text-sm text-gray-500 font-mono">{user.user_id}</p>
            </div>
            <ArrowRight className="text-gray-500 group-hover:text-white transition-colors" />
          </Link>
        ))}
      </div>
    </main>
  );
}
