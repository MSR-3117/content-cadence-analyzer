'use client';

import { cn } from '@/lib/utils';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

interface TrendPoint {
    window_start: string;
    window_end: string;
    value: number;
    sample_size: number;
}

interface TrendVisualizationProps {
    hourEntropyTrend: TrendPoint[];
    varianceTrend: TrendPoint[];
    className?: string;
}

export function TrendVisualization({
    hourEntropyTrend,
    varianceTrend,
    className
}: TrendVisualizationProps) {
    if (hourEntropyTrend.length === 0 && varianceTrend.length === 0) {
        return (
            <div className={cn(
                'rounded-2xl border border-white/10 bg-gradient-to-br from-white/10 to-white/5',
                'backdrop-blur-xl p-6 text-center text-white/40',
                className
            )}>
                <p>Not enough data for trend analysis</p>
                <p className="text-sm mt-2">Requires at least 30 posts for rolling window analysis</p>
            </div>
        );
    }

    return (
        <div className={cn(
            'rounded-2xl border border-white/10 bg-gradient-to-br from-white/10 to-white/5',
            'backdrop-blur-xl p-6 space-y-6',
            className
        )}>
            <h2 className="text-xl font-semibold text-white/90">Trend Analysis</h2>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Hour Entropy Trend */}
                {hourEntropyTrend.length > 0 && (
                    <TrendChart
                        title="Hour Entropy Trend"
                        data={hourEntropyTrend}
                        color="cyan"
                        maxValue={4.585}
                    />
                )}

                {/* Variance Trend */}
                {varianceTrend.length > 0 && (
                    <TrendChart
                        title="Interval Variance Trend"
                        data={varianceTrend}
                        color="pink"
                    />
                )}
            </div>
        </div>
    );
}

interface TrendChartProps {
    title: string;
    data: TrendPoint[];
    color: 'cyan' | 'purple' | 'pink';
    maxValue?: number;
}

function TrendChart({ title, data, color, maxValue }: TrendChartProps) {
    if (data.length === 0) return null;

    const values = data.map(d => d.value);
    const min = Math.min(...values);
    const max = maxValue || Math.max(...values);
    const range = max - min || 1;

    // Calculate trend direction
    const first = values[0];
    const last = values[values.length - 1];
    const change = ((last - first) / first) * 100;

    const colorClasses = {
        cyan: {
            gradient: 'from-cyan-500 to-cyan-400',
            text: 'text-cyan-400',
            bg: 'bg-cyan-500/20',
            stroke: '#22d3ee',
            fill: 'rgba(34, 211, 238, 0.1)',
        },
        purple: {
            gradient: 'from-purple-500 to-purple-400',
            text: 'text-purple-400',
            bg: 'bg-purple-500/20',
            stroke: '#a855f7',
            fill: 'rgba(168, 85, 247, 0.1)',
        },
        pink: {
            gradient: 'from-pink-500 to-pink-400',
            text: 'text-pink-400',
            bg: 'bg-pink-500/20',
            stroke: '#ec4899',
            fill: 'rgba(236, 72, 153, 0.1)',
        },
    };

    const colors = colorClasses[color];

    // Create SVG path
    const width = 100;
    const height = 50;
    const points = data.map((d, i) => {
        const x = (i / (data.length - 1)) * width;
        const y = height - ((d.value - min) / range) * height;
        return `${x},${y}`;
    });

    const linePath = `M ${points.join(' L ')}`;
    const areaPath = `${linePath} L ${width},${height} L 0,${height} Z`;

    return (
        <div className="space-y-3">
            <div className="flex items-center justify-between">
                <h3 className={cn('font-medium', colors.text)}>{title}</h3>
                <div className={cn(
                    'flex items-center gap-1 text-sm px-2 py-1 rounded-lg',
                    colors.bg
                )}>
                    {change > 5 ? (
                        <TrendingUp className="w-4 h-4" />
                    ) : change < -5 ? (
                        <TrendingDown className="w-4 h-4" />
                    ) : (
                        <Minus className="w-4 h-4" />
                    )}
                    <span>{change > 0 ? '+' : ''}{change.toFixed(1)}%</span>
                </div>
            </div>

            {/* Mini chart */}
            <div className="h-16 relative">
                <svg
                    viewBox={`0 0 ${width} ${height}`}
                    preserveAspectRatio="none"
                    className="w-full h-full"
                >
                    {/* Area fill */}
                    <path
                        d={areaPath}
                        fill={colors.fill}
                    />
                    {/* Line */}
                    <path
                        d={linePath}
                        fill="none"
                        stroke={colors.stroke}
                        strokeWidth="2"
                        vectorEffect="non-scaling-stroke"
                    />
                </svg>
            </div>

            {/* Stats */}
            <div className="flex justify-between text-xs text-white/40">
                <span>{data.length} windows</span>
                <span>
                    {first.toFixed(2)} → {last.toFixed(2)}
                </span>
            </div>
        </div>
    );
}
