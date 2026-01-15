'use client';

import Link from 'next/link';
import { cn } from '@/lib/utils';
import { Activity, Calendar, Clock, Repeat, TrendingUp, AlertTriangle, BookOpen } from 'lucide-react';

interface MetricCardProps {
    title: string;
    value: number | null;
    maxValue?: number;
    unit: string;
    description: string;
    icon: React.ReactNode;
    suppressed?: boolean;
    warning?: string;
    className?: string;
}

export function MetricCard({
    title,
    value,
    maxValue,
    unit,
    description,
    icon,
    suppressed,
    warning,
    className,
}: MetricCardProps) {
    const percentage = maxValue && value !== null ? (value / maxValue) * 100 : null;

    return (
        <div
            className={cn(
                'relative overflow-hidden rounded-2xl border border-white/10',
                'bg-gradient-to-br from-white/10 to-white/5',
                'backdrop-blur-xl shadow-2xl',
                'p-6 transition-all duration-300 hover:scale-[1.02] hover:shadow-3xl',
                'group',
                className
            )}
        >
            {/* Glow effect */}
            <div
                className={cn(
                    'absolute -inset-px rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300',
                    'bg-gradient-to-r from-cyan-500/20 via-purple-500/20 to-pink-500/20',
                    'blur-xl'
                )}
            />

            <div className="relative z-10">
                {/* Header */}
                <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center gap-3">
                        <div className="p-2 rounded-xl bg-gradient-to-br from-cyan-500/20 to-purple-500/20">
                            {icon}
                        </div>
                        <h3 className="font-semibold text-lg text-white/90">{title}</h3>
                    </div>
                    {warning && (
                        <div className="text-amber-400" title={warning}>
                            <AlertTriangle className="w-5 h-5" />
                        </div>
                    )}
                </div>

                {/* Value */}
                <div className="mb-4">
                    {suppressed ? (
                        <div className="text-white/40 text-2xl font-mono">
                            Insufficient Data
                        </div>
                    ) : (
                        <div className="flex items-baseline gap-2">
                            <span className="text-4xl font-bold bg-gradient-to-r from-cyan-400 via-purple-400 to-pink-400 bg-clip-text text-transparent font-mono">
                                {value?.toFixed(3)}
                            </span>
                            <span className="text-white/60 text-lg">{unit}</span>
                        </div>
                    )}
                </div>

                {/* Progress bar */}
                {percentage !== null && !suppressed && (
                    <div className="mb-4">
                        <div className="h-2 bg-white/10 rounded-full overflow-hidden">
                            <div
                                className="h-full bg-gradient-to-r from-cyan-500 via-purple-500 to-pink-500 rounded-full transition-all duration-1000 ease-out"
                                style={{ width: `${Math.min(percentage, 100)}%` }}
                            />
                        </div>
                        <div className="flex justify-between text-xs text-white/40 mt-1">
                            <span>0</span>
                            <span>{maxValue?.toFixed(2)} max</span>
                        </div>
                    </div>
                )}

                {/* Description */}
                <p className="text-sm text-white/50 leading-relaxed">
                    {description}
                </p>
            </div>
        </div>
    );
}

interface EntropyMetrics {
    hour_entropy: {
        value: number | null;
        suppressed: boolean;
        warning?: string;
    };
    day_entropy: {
        value: number | null;
        suppressed: boolean;
        warning?: string;
    };
    interval_variance: {
        value: number | null;
        suppressed: boolean;
        warning?: string;
    };
    repetition_density: {
        value: number | null;
        suppressed: boolean;
        warning?: string;
    };
}

interface EntropyDashboardProps {
    metrics: EntropyMetrics;
    metadata: {
        platform: string;
        post_count: number;
        date_range?: {
            start: string;
            end: string;
        };
    };
    className?: string;
}

export function EntropyDashboard({ metrics, metadata, className }: EntropyDashboardProps) {
    return (
        <div className={cn('space-y-8', className)}>
            {/* Header */}
            <div className="text-center space-y-2">
                <h1 className="text-4xl md:text-5xl font-bold bg-gradient-to-r from-cyan-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">
                    Cadence Entropy Analyzer
                </h1>
                <p className="text-white/60 text-lg">
                    Descriptive analysis of temporal posting patterns
                </p>

                {/* Metadata pills */}
                <div className="flex items-center justify-center gap-3 flex-wrap mt-4">
                    <div className="px-4 py-1.5 rounded-full bg-white/10 backdrop-blur-sm border border-white/10 text-sm text-white/80">
                        📱 {metadata.platform}
                    </div>
                    <div className="px-4 py-1.5 rounded-full bg-white/10 backdrop-blur-sm border border-white/10 text-sm text-white/80">
                        📊 {metadata.post_count} posts
                    </div>
                    {metadata.date_range && (
                        <div className="px-4 py-1.5 rounded-full bg-white/10 backdrop-blur-sm border border-white/10 text-sm text-white/80">
                            📅 {metadata.date_range.start.slice(0, 10)} → {metadata.date_range.end.slice(0, 10)}
                        </div>
                    )}
                </div>
            </div>

            {/* Metrics Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 max-w-5xl mx-auto">
                <MetricCard
                    title="Hour Entropy"
                    value={metrics.hour_entropy.value}
                    maxValue={4.585}
                    unit="bits"
                    description="Measures spread of posts across hours. Higher = more varied timing, Lower = concentrated in fewer hours."
                    icon={<Clock className="w-5 h-5 text-cyan-400" />}
                    suppressed={metrics.hour_entropy.suppressed}
                    warning={metrics.hour_entropy.warning}
                />

                <MetricCard
                    title="Day Entropy"
                    value={metrics.day_entropy.value}
                    maxValue={2.807}
                    unit="bits"
                    description="Measures spread of posts across weekdays. Higher = posts on more days, Lower = concentrated on fewer days."
                    icon={<Calendar className="w-5 h-5 text-purple-400" />}
                    suppressed={metrics.day_entropy.suppressed}
                    warning={metrics.day_entropy.warning}
                />

                <MetricCard
                    title="Interval Variance"
                    value={metrics.interval_variance.value}
                    unit="hours²"
                    description="Measures consistency of time gaps between posts. Lower = consistent cadence, Higher = irregular timing."
                    icon={<TrendingUp className="w-5 h-5 text-pink-400" />}
                    suppressed={metrics.interval_variance.suppressed}
                    warning={metrics.interval_variance.warning}
                />

                <MetricCard
                    title="Repetition Density"
                    value={metrics.repetition_density.value}
                    maxValue={1}
                    unit="ratio"
                    description="Proportion of posts at repeated time slots. Higher = more scheduling repetition, Lower = unique times."
                    icon={<Repeat className="w-5 h-5 text-amber-400" />}
                    suppressed={metrics.repetition_density.suppressed}
                    warning={metrics.repetition_density.warning}
                />
            </div>

            {/* Notice with Docs Link */}
            <div className="max-w-2xl mx-auto text-center text-sm text-white/40 border border-white/10 rounded-xl p-4 bg-white/5 backdrop-blur-sm">
                <Activity className="w-4 h-4 inline-block mr-2 opacity-60" />
                This analysis is <strong className="text-white/60">descriptive only</strong>.
                No recommendations or judgments are made.
                <Link
                    href="/docs"
                    className="inline-flex items-center gap-1 ml-3 text-cyan-400 hover:text-cyan-300 transition"
                >
                    <BookOpen className="w-4 h-4" />
                    View Metrics Documentation
                </Link>
            </div>
        </div>
    );
}
