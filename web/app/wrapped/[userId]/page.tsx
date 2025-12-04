"use client";

import { useEffect, useState } from "react";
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
    avg_delivery_time: number;
    favorite_carrier: string;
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
    if (!stats) return <div className="flex h-screen items-center justify-center bg-black text-white">User not found</div>;

    const slides = [
        {
            bgColor: "bg-blue-600",
            icon: <Package size={64} />,
            title: "Total Deliveries",
            value: stats.total_orders,
            description: "That's a lot of boxes on your doorstep!",
        },
        {
            bgColor: "bg-purple-600",
            icon: <Truck size={64} />,
            title: "Distance Traveled",
            value: `${stats.total_distance_km.toLocaleString()} km`,
            description: "Your packages traveled around the world!",
        },
        {
            bgColor: "bg-green-600",
            icon: <Leaf size={64} />,
            title: "Carbon Offset",
            value: `${stats.total_carbon_saved_g} g`,
            description: "Thanks for choosing eco-friendly shipping options.",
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
            title: "Speedy Delivery",
            value: `${stats.avg_delivery_time} days`,
            description: "Average time from order to doorstep.",
        },
        {
            bgColor: "bg-indigo-600",
            icon: <Award size={64} />,
            title: "Favorite Carrier",
            value: stats.favorite_carrier,
            description: "You seem to prefer this carrier the most.",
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
