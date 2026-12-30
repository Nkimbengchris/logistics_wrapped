"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { Package, Truck, Scale, Leaf, Clock, Award } from "lucide-react";
import WrappedSlide from "@/components/WrappedSlide";

interface UserStats {
    user_id: string;
    name: string;
    total_orders: number;
    total_distance_km: number;
    total_weight_kg: number;
    total_carbon_saved_g: number;
    avg_delivery_time: number | null;
    favorite_carrier: string | null;
}

export default function WrappedPage() {
    const params = useParams();
    const [stats, setStats] = useState<UserStats | null>(null);
    const [currentSlide, setCurrentSlide] = useState(0);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            try {
                const res = await fetch(`http://localhost:8000/wrapped/${params.userId}`);
                if (!res.ok) throw new Error("Failed to fetch");
                const data = await res.json();
                setStats(data);
            } catch (err) {
                console.error(err);
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, [params.userId]);

    if (loading) return <div className="flex h-screen items-center justify-center bg-black text-white">Loading your year...</div>;
    if (!stats) return <div className="flex h-screen items-center justify-center bg-black text-white">Report unavailable. Check the customer and local API.</div>;

    const slides = [
        {
            bgColor: "bg-blue-600",
            icon: <Package size={64} />,
            title: "Delivered orders",
            value: stats.total_orders,
            description: "Completed deliveries with a valid weight in 2025.",
        },
        {
            bgColor: "bg-purple-600",
            icon: <Truck size={64} />,
            title: "Distance Traveled",
            value: `${stats.total_distance_km.toLocaleString()} km`,
            description: "Total shipment distance for delivered orders.",
        },
        {
            bgColor: "bg-green-600",
            icon: <Leaf size={64} />,
            title: "Carbon Offset",
            value: `${stats.total_carbon_saved_g} g`,
            description: "Reported offsets only. Missing values contribute zero.",
        },
        {
            bgColor: "bg-orange-600",
            icon: <Scale size={64} />,
            title: "Heavy Lifting",
            value: `${stats.total_weight_kg.toFixed(1)} kg`,
            description: "That's the total weight of all your items.",
        },
        {
            bgColor: "bg-red-600",
            icon: <Clock size={64} />,
            title: "Estimated transit",
            value: stats.avg_delivery_time === null ? "No deliveries" : `${stats.avg_delivery_time} days`,
            description: "Estimated at 500 km per day. Actual arrival times are unavailable.",
        },
        {
            bgColor: "bg-indigo-600",
            icon: <Award size={64} />,
            title: "Most used carrier",
            value: stats.favorite_carrier ?? "No deliveries",
            description: "Based on delivered orders. Ties are resolved alphabetically.",
        },
    ];

    const nextSlide = () => {
        if (currentSlide < slides.length - 1) {
            setCurrentSlide(currentSlide + 1);
        } else {
            // Loop back or end
            setCurrentSlide(0);
        }
    };

    return (
        <div className="h-screen w-screen overflow-hidden bg-black">
            <Link href="/" className="fixed left-5 top-5 z-10 rounded-full bg-black/50 px-4 py-2">← Customers</Link>
            <p className="pointer-events-none fixed inset-x-0 bottom-6 z-10 text-center text-white">{stats.name} · {currentSlide + 1} / {slides.length} · Tap to advance</p>
            {slides.map((slide, index) => (
                <WrappedSlide
                    key={index}
                    {...slide}
                    isActive={index === currentSlide}
                    onClick={nextSlide}
                />
            ))}
        </div>
    );
}
