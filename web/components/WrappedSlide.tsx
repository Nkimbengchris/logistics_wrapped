import { motion } from "framer-motion";
import { ReactNode } from "react";

interface WrappedSlideProps {
    bgColor: string;
    icon: ReactNode;
    title: string;
    value: string | number;
    description: string;
    isActive: boolean;
    onClick: () => void;
}

export default function WrappedSlide({
    bgColor,
    icon,
    title,
    value,
    description,
    isActive,
    onClick,
}: WrappedSlideProps) {
    if (!isActive) return null;

    return (
        <motion.div
            className={`fixed inset-0 flex flex-col items-center justify-center p-8 text-white cursor-pointer ${bgColor}`}
            onClick={onClick}
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 1.1 }}
            transition={{ duration: 0.5 }}
        >
            <motion.div
                initial={{ y: 20, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ delay: 0.2 }}
                className="mb-8 scale-150"
            >
                {icon}
            </motion.div>

            <motion.h2
                initial={{ y: 20, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ delay: 0.4 }}
                className="text-2xl font-bold mb-4 text-center opacity-80"
            >
                {title}
            </motion.h2>

            <motion.div
                initial={{ scale: 0.5, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ delay: 0.6, type: "spring" }}
                className="text-6xl font-black mb-6 text-center"
            >
                {value}
            </motion.div>

            <motion.p
                initial={{ y: 20, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                transition={{ delay: 0.8 }}
                className="text-xl text-center max-w-md"
            >
                {description}
            </motion.p>

            <div className="absolute bottom-8 text-sm opacity-50 animate-bounce">
                Tap to continue
            </div>
        </motion.div>
    );
}
